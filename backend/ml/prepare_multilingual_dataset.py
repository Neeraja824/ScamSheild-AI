"""Prepare a separate, validated multilingual message dataset."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import tempfile
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable, Mapping

from ml.validate_telugu_collection import privacy_warning_codes

BACKEND_DIR = Path(__file__).resolve().parents[1]
UCI_DATASET_PATH = BACKEND_DIR / "datasets" / "sms_spam_collection.csv"
MULTILINGUAL_DIR = BACKEND_DIR / "datasets" / "multilingual"
RAW_DIR = MULTILINGUAL_DIR / "raw"
SYNTHETIC_DATASET_PATH = RAW_DIR / "indian_scam_sms_synthetic_audited.csv"
PREPARED_DATASET_PATH = MULTILINGUAL_DIR / "multilingual_messages.csv"
VALIDATION_SUMMARY_PATH = MULTILINGUAL_DIR / "validation_summary.json"
MANUAL_TEMPLATE_PATH = MULTILINGUAL_DIR / "manual_telugu_messages_template.csv"

UCI_SOURCE = "https://archive.ics.uci.edu/dataset/228/sms+spam+collection"
SYNTHETIC_SOURCE = (
    "https://huggingface.co/datasets/"
    "bhavya2910/indian-scam-sms-synthetic-audited"
)
SYNTHETIC_REVISION = "6854beba23dc02635e035e2160c35ad76fca430f"
SYNTHETIC_FILE_URL = (
    "https://huggingface.co/datasets/"
    "bhavya2910/indian-scam-sms-synthetic-audited/resolve/"
    f"{SYNTHETIC_REVISION}/data/synthetic_audited.csv?download=true"
)
MAX_SOURCE_BYTES = 10 * 1024 * 1024

SCHEMA = (
    "message",
    "label",
    "source_label",
    "source_original_label",
    "source_audit_action",
    "source_scam_type",
    "source_generator",
    "source_topic",
    "language",
    "source_language",
    "script_mode",
    "source",
    "source_record_id",
    "is_synthetic",
    "source_group_id",
    "split_group",
    "review_status",
    "split",
)
MANUAL_TEMPLATE_SCHEMA = (
    "message",
    "label",
    "language",
    "source",
    "is_synthetic",
    "split_group",
    "review_status",
)
VALID_LABELS = {"legitimate", "spam", "scam"}
VALID_LANGUAGES = {
    "english",
    "te",
    "romanized_te",
    "te_en",
}
TRAINABLE_REVIEW_STATUSES = {"source_labeled", "reviewed"}
UCI_LABEL_MAP = {"ham": "legitimate", "spam": "spam"}
SYNTHETIC_LANGUAGE_MAP = {
    "en": "english",
    "te_en": "te_en",
}
SUPPORTED_SYNTHETIC_SCAM_TYPES = {
    "courier_customs",
    "electricity_bill",
    "fake_bank_otp",
    "fake_kyc",
    "job_offer",
    "loan_offer",
    "lottery",
}
SOURCE_GROUP_FIELDS = (
    "split_group",
    "lineage_id",
    "conversation_id",
    "campaign_id",
    "thread_id",
    "group_id",
)
KNOWN_SYNTHETIC_LANGUAGES = {
    "en",
    "hi",
    "hinglish",
    "ta_en",
    "te_en",
    "bn_en",
    "mr_en",
}
WHITESPACE_PATTERN = re.compile(r"\s+")
TELUGU_RANGE_START = "\u0c00"
TELUGU_RANGE_END = "\u0c7f"


def normalize_whitespace(message: str) -> str:
    """Collapse whitespace without altering script, case, or spelling."""
    return WHITESPACE_PATTERN.sub(" ", message).strip()


def contains_telugu_script(message: str) -> bool:
    return any(TELUGU_RANGE_START <= character <= TELUGU_RANGE_END for character in message)


def _contains_latin_letter(message: str) -> bool:
    return any(("A" <= character <= "Z") or ("a" <= character <= "z") for character in message)


def _language_mismatch(message: str, language: str) -> str | None:
    has_telugu = contains_telugu_script(message)
    has_latin = _contains_latin_letter(message)

    if language == "english" and has_telugu:
        return "Telugu script appears in a record labeled English."
    if language == "te" and not has_telugu:
        return "A Telugu-script record contains no Telugu Unicode characters."
    if language == "romanized_te" and (has_telugu or not has_latin):
        return "A Romanized Telugu record must use Latin letters, not Telugu script."
    if language == "te_en" and not has_latin:
        return "A Telugu-English mixed record contains no Latin letters."
    return None


def _script_mode(message: str) -> str:
    has_telugu = contains_telugu_script(message)
    has_latin = _contains_latin_letter(message)
    if has_telugu and has_latin:
        return "mixed_script"
    if has_telugu:
        return "telugu_script"
    if has_latin:
        return "latin_script"
    return "other"


def _source_group_id(row: Mapping[str, str]) -> str:
    for field in SOURCE_GROUP_FIELDS:
        value = row.get(field, "").strip()
        if value:
            return value
    return ""


def _stable_hash(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def validate_and_deduplicate(
    records: Iterable[Mapping[str, object]],
) -> tuple[list[dict[str, object]], dict[str, object]]:
    """Validate, exclude unsafe rows, preserve duplicates, and assign group splits."""
    candidates: list[dict[str, object]] = []
    excluded_indexes: set[int] = set()
    exclusion_reason_counts: Counter[str] = Counter()
    candidate_rows = list(records)
    source_ids: dict[tuple[str, str], list[int]] = defaultdict(list)
    source_message_labels: dict[str, set[str]] = defaultdict(set)
    for index, record in enumerate(candidate_rows):
        source_value = record.get("source", "")
        source_record_id_value = record.get("source_record_id", "")
        message_value = record.get("message", "")
        label_value = record.get("label", "")
        source = source_value.strip() if isinstance(source_value, str) else ""
        source_record_id = (
            source_record_id_value.strip()
            if isinstance(source_record_id_value, str)
            else ""
        )
        message = normalize_whitespace(
            message_value if isinstance(message_value, str) else ""
        )
        label = label_value.strip().lower() if isinstance(label_value, str) else ""
        if source and source_record_id:
            source_ids[(source, source_record_id)].append(index)
        if message:
            source_message_labels[message].add(label)
    conflicting_source_ids = {
        key for key, indexes in source_ids.items() if len(indexes) > 1
    }
    conflicting_messages = {
        message
        for message, labels in source_message_labels.items()
        if len(labels) > 1
    }

    for record in candidate_rows:
        message_value = record.get("message")
        message = normalize_whitespace(message_value if isinstance(message_value, str) else "")
        label_value = record.get("label")
        label = label_value.strip().lower() if isinstance(label_value, str) else ""
        source_label_value = record.get("source_label")
        source_label = (
            source_label_value.strip()
            if isinstance(source_label_value, str)
            else ""
        )
        source_original_label_value = record.get("source_original_label", "")
        source_original_label = (
            source_original_label_value.strip()
            if isinstance(source_original_label_value, str)
            else ""
        )
        source_audit_action_value = record.get("source_audit_action", "")
        source_audit_action = (
            source_audit_action_value.strip().lower()
            if isinstance(source_audit_action_value, str)
            else ""
        )
        source_scam_type_value = record.get("source_scam_type", "")
        source_scam_type = (
            source_scam_type_value.strip()
            if isinstance(source_scam_type_value, str)
            else ""
        )
        source_generator_value = record.get("source_generator", "")
        source_generator = (
            source_generator_value.strip()
            if isinstance(source_generator_value, str)
            else ""
        )
        source_topic_value = record.get("source_topic", "")
        source_topic = (
            source_topic_value.strip()
            if isinstance(source_topic_value, str)
            else ""
        )
        language_value = record.get("language")
        language = language_value.strip() if isinstance(language_value, str) else ""
        source_language_value = record.get("source_language", "")
        source_language = (
            source_language_value.strip()
            if isinstance(source_language_value, str)
            else ""
        )
        source_value = record.get("source")
        source = source_value.strip() if isinstance(source_value, str) else ""
        source_record_id_value = record.get("source_record_id")
        source_record_id = (
            source_record_id_value.strip()
            if isinstance(source_record_id_value, str)
            else ""
        )
        review_status_value = record.get("review_status")
        review_status = (
            review_status_value.strip().lower()
            if isinstance(review_status_value, str)
            else ""
        )
        source_group_id_value = record.get("source_group_id", "")
        source_group_id = (
            source_group_id_value.strip()
            if isinstance(source_group_id_value, str)
            else ""
        )
        synthetic_value = record.get("is_synthetic")
        if isinstance(synthetic_value, bool):
            is_synthetic: bool | None = synthetic_value
        elif isinstance(synthetic_value, str) and synthetic_value.strip().lower() in {
            "true",
            "false",
        }:
            is_synthetic = synthetic_value.strip().lower() == "true"
        else:
            is_synthetic = None

        reasons: set[str] = set()
        explicit_exclusion = record.get("exclusion_reason")
        if isinstance(explicit_exclusion, str) and explicit_exclusion:
            reasons.add(explicit_exclusion)
        if not message:
            reasons.add("missing_message")
        if label not in VALID_LABELS and not (
            not label and explicit_exclusion
        ):
            reasons.add("missing_label" if not label else "invalid_label")
        if language not in VALID_LANGUAGES:
            reasons.add("invalid_language")
        if not review_status:
            reasons.add("missing_review_status")
        elif review_status == "needs_review":
            reasons.add("needs_review")
        elif review_status == "unreviewed":
            reasons.add("unreviewed")
        elif review_status not in TRAINABLE_REVIEW_STATUSES:
            reasons.add("invalid_review_status")
        if source_audit_action == "unreviewed":
            reasons.add("unreviewed")
        if not source:
            reasons.add("missing_source")
        if not source_record_id:
            reasons.add("missing_source_record_id")
        elif (source, source_record_id) in conflicting_source_ids:
            reasons.add("conflicting_source_record_id")
        if not source_label:
            reasons.add("missing_source_label")
        if message and message in conflicting_messages:
            reasons.add("conflicting_duplicate_labels")
        if is_synthetic is None:
            reasons.add("invalid_is_synthetic")
        if source == UCI_SOURCE and is_synthetic is True and review_status:
            reasons.add("source_status_mismatch")
        if source == UCI_SOURCE and review_status != "source_labeled":
            reasons.add("source_status_mismatch")
        if source == SYNTHETIC_SOURCE and is_synthetic is not True:
            reasons.add("source_status_mismatch")
        if source == SYNTHETIC_SOURCE and review_status not in {
            "",
            "reviewed",
            "needs_review",
            "unreviewed",
        }:
            reasons.add("source_status_mismatch")
        if source not in {UCI_SOURCE, SYNTHETIC_SOURCE} and review_status not in {
            "reviewed",
            "needs_review",
            "unreviewed",
            "",
        }:
            reasons.add("source_status_mismatch")
        if message and language in VALID_LANGUAGES:
            mismatch = _language_mismatch(message, language)
            if mismatch:
                reasons.add("language_mismatch")
        privacy_codes = privacy_warning_codes(message) if message else frozenset()
        reasons.update(f"privacy_warning_{code}" for code in privacy_codes)

        if reasons:
            excluded_indexes.add(len(candidates))
            exclusion_reason_counts.update(reasons)
            candidates.append({})
            continue

        candidates.append({
            "message": message,
            "label": label,
            "source_label": source_label,
            "source_original_label": source_original_label,
            "source_audit_action": source_audit_action,
            "source_scam_type": source_scam_type,
            "source_generator": source_generator,
            "source_topic": source_topic,
            "language": language,
            "source_language": source_language or language,
            "script_mode": _script_mode(message),
            "source": source,
            "source_record_id": source_record_id,
            "is_synthetic": is_synthetic,
            "source_group_id": source_group_id,
            "review_status": review_status,
        })

    exact_messages: dict[str, list[int]] = defaultdict(list)
    for index, record in enumerate(candidates):
        if index in excluded_indexes:
            continue
        exact_messages[str(record["message"])].append(index)

    accepted_indexes = [
        index for index in range(len(candidates)) if index not in excluded_indexes
    ]
    parent = {index: index for index in accepted_indexes}

    def find(index: int) -> int:
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    def union(first: int, second: int) -> None:
        first_root = find(first)
        second_root = find(second)
        if first_root != second_root:
            parent[second_root] = first_root

    by_lineage: dict[str, list[int]] = defaultdict(list)
    by_message: dict[str, list[int]] = defaultdict(list)
    for index in accepted_indexes:
        record = candidates[index]
        source_group_id = str(record["source_group_id"])
        if source_group_id:
            by_lineage[source_group_id].append(index)
        by_message[str(record["message"])].append(index)

    for indexes in (*by_lineage.values(), *by_message.values()):
        for index in indexes[1:]:
            union(indexes[0], index)

    groups: dict[int, list[int]] = defaultdict(list)
    for index in accepted_indexes:
        groups[find(index)].append(index)

    split_names = ("train", "validation", "test")
    accepted: list[dict[str, object]] = []
    split_counts: Counter[str] = Counter()
    for indexes in groups.values():
        identity_tokens: set[str] = set()
        for index in indexes:
            record = candidates[index]
            source_group_id = str(record["source_group_id"])
            if source_group_id:
                identity_tokens.add(f"lineage:{source_group_id}")
            message = str(record["message"])
            if len(by_message[message]) > 1:
                identity_tokens.add(f"exact:{_stable_hash(message)}")
        if not identity_tokens:
            identity_tokens.update(
                f"record:{candidates[index]['source']}:{candidates[index]['source_record_id']}"
                for index in indexes
            )
        group_identity = "|".join(sorted(identity_tokens))
        split_group = f"group-{_stable_hash(group_identity)[:16]}"
        bucket = int(_stable_hash(split_group)[:8], 16) % 10
        split = "train" if bucket < 8 else split_names[bucket - 7]
        for index in indexes:
            record = dict(candidates[index])
            record["split_group"] = split_group
            record["split"] = split
            accepted.append(record)
            split_counts[split] += 1

    records_without_supplied_group_id = sum(
        not str(candidates[index]["source_group_id"])
        for index in accepted_indexes
    )
    return accepted, {
        "invalid_records_excluded": len(excluded_indexes),
        "records_excluded_from_training": len(excluded_indexes),
        "exclusion_reason_counts": dict(sorted(exclusion_reason_counts.items())),
        "duplicate_records_removed": 0,
        "exact_duplicate_groups": sum(
            len(indexes) > 1 for indexes in exact_messages.values()
        ),
        "exact_duplicate_records_preserved": sum(
            sum(index not in excluded_indexes for index in indexes)
            for indexes in exact_messages.values()
            if len(indexes) > 1
        ),
        "split_group_count": len(groups),
        "split_counts": dict(sorted(split_counts.items())),
        "records_using_source_record_id_group_fallback": (
            records_without_supplied_group_id
        ),
        "near_duplicate_detection": (
            "Exact normalized text and supplied group identifiers only; "
            "near-duplicate detection is incomplete."
        ),
    }


def _read_csv(
    path: Path,
    *,
    required_fields: set[str] | None = None,
) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as source_file:
        reader = csv.DictReader(source_file)
        if reader.fieldnames is None:
            raise ValueError(f"CSV has no header: {path}")
        missing_fields = (required_fields or set()) - set(reader.fieldnames)
        if missing_fields:
            missing = ", ".join(sorted(missing_fields))
            raise ValueError(f"CSV at {path} is missing required columns: {missing}")
        return [
            {key: value or "" for key, value in row.items() if key is not None}
            for row in reader
        ]


def _download_synthetic_source(destination: Path, force: bool = False) -> Path:
    if destination.is_file() and not force:
        return destination

    destination.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(
        SYNTHETIC_FILE_URL,
        headers={"User-Agent": "ScamShield-AI-multilingual-dataset/1.0"},
    )
    temporary_path: Path | None = None
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            with tempfile.NamedTemporaryFile(
                mode="wb",
                dir=destination.parent,
                suffix=".download",
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)
                total_bytes = 0
                while True:
                    chunk = response.read(64 * 1024)
                    if not chunk:
                        break
                    total_bytes += len(chunk)
                    if total_bytes > MAX_SOURCE_BYTES:
                        raise ValueError("Synthetic source exceeds the 10 MB size limit.")
                    temporary_file.write(chunk)

        _validate_synthetic_source_file(temporary_path)
        temporary_path.replace(destination)
        return destination
    except (OSError, urllib.error.URLError, ValueError, csv.Error) as error:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise RuntimeError(
            "Could not download or validate the pinned public synthetic dataset."
        ) from error


def _validate_synthetic_source_file(path: Path) -> None:
    with path.open("r", encoding="utf-8-sig", newline="") as source_file:
        reader = csv.DictReader(source_file)
        required_fields = {"text", "label", "language"}
        if reader.fieldnames is None or not required_fields.issubset(reader.fieldnames):
            raise ValueError("Synthetic dataset is missing required columns.")
        if not any(reader):
            raise ValueError("Synthetic dataset contains no records.")


def _canonicalize_uci_row(
    row: Mapping[str, str],
    source_row_number: int,
) -> dict[str, object]:
    source_label = row.get("label", "")
    raw_label = source_label.strip().lower()
    message = row.get("message", "")
    return {
        "message": message,
        "label": UCI_LABEL_MAP.get(raw_label, raw_label),
        "source_label": source_label,
        "source_original_label": "",
        "source_audit_action": "",
        "source_scam_type": "",
        "source_generator": "",
        "source_topic": "",
        "language": "english",
        "source_language": "english",
        "script_mode": _script_mode(message),
        "source": UCI_SOURCE,
        "source_record_id": f"uci-row-{source_row_number}",
        "is_synthetic": False,
        "source_group_id": _source_group_id(row),
        "review_status": "source_labeled",
    }


def _canonicalize_synthetic_row(row: Mapping[str, str]) -> dict[str, object] | None:
    raw_language = row.get("language", "").strip().lower()
    if raw_language in KNOWN_SYNTHETIC_LANGUAGES and raw_language not in SYNTHETIC_LANGUAGE_MAP:
        return None

    source_label = row.get("label", "")
    raw_label = source_label.strip().lower()
    scam_type = row.get("scam_type", "").strip().lower()
    exclusion_reason = ""
    if raw_label == "safe":
        label = ""
        exclusion_reason = "ambiguous_synthetic_safe_label"
    elif raw_label == "scam":
        label = "scam"
        if scam_type not in SUPPORTED_SYNTHETIC_SCAM_TYPES:
            label = ""
            exclusion_reason = "ambiguous_synthetic_scam_definition"
    else:
        label = raw_label

    message = row.get("text", "")
    return {
        "message": message,
        "label": label,
        "source_label": source_label,
        "source_original_label": row.get("original_label", ""),
        "source_audit_action": row.get("audit_action", "").strip().lower(),
        "source_scam_type": row.get("scam_type", ""),
        "source_generator": row.get("generator", ""),
        "source_topic": row.get("topic", ""),
        "language": SYNTHETIC_LANGUAGE_MAP.get(raw_language, raw_language),
        "source_language": row.get("language", ""),
        "script_mode": _script_mode(message),
        "source": SYNTHETIC_SOURCE,
        "source_record_id": row.get("row_id", ""),
        "is_synthetic": True,
        "source_group_id": _source_group_id(row),
        "review_status": row.get("review_status", "").strip().lower(),
        "exclusion_reason": exclusion_reason,
    }


def _counts(records: Iterable[Mapping[str, object]], field: str) -> dict[str, int]:
    return dict(
        sorted(
            Counter(str(record[field]) for record in records).items()
        )
    )


def _write_csv(
    path: Path,
    records: list[Mapping[str, object]],
    schema: tuple[str, ...] = SCHEMA,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=path.parent,
            suffix=".csv.tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            writer = csv.DictWriter(temporary_file, fieldnames=schema)
            writer.writeheader()
            for record in records:
                output_record = dict(record)
                output_record["is_synthetic"] = str(record["is_synthetic"]).lower()
                writer.writerow(output_record)
        temporary_path.replace(path)
    except OSError:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise


def _write_json(path: Path, content: Mapping[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=path.parent,
            suffix=".json.tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            json.dump(content, temporary_file, ensure_ascii=False, indent=2)
            temporary_file.write("\n")
        temporary_path.replace(path)
    except OSError:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise


def _create_manual_template(path: Path) -> None:
    if path.exists():
        return
    placeholders = [
        {
            "message": "",
            "label": "",
            "language": language,
            "source": "",
            "is_synthetic": False,
            "split_group": "",
            "review_status": "needs_review",
        }
        for language in ("te", "romanized_te", "te_en")
    ]
    _write_csv(path, placeholders, MANUAL_TEMPLATE_SCHEMA)


def _read_manual_records(
    path: Path,
) -> tuple[list[dict[str, object]], dict[str, object]]:
    _create_manual_template(path)
    rows = _read_csv(path, required_fields=set(MANUAL_TEMPLATE_SCHEMA))
    records: list[dict[str, object]] = []
    blank_rows_skipped = 0

    for row_number, row in enumerate(rows, start=2):
        message = normalize_whitespace(row.get("message", ""))
        source_label = row.get("label", "")
        label = source_label.strip().lower()
        source = row.get("source", "").strip()
        review_status = row.get("review_status", "").strip().lower()

        if not message and not label and not source:
            blank_rows_skipped += 1
            continue
        is_synthetic = row.get("is_synthetic", "").strip().lower()
        message = row.get("message", "")
        source_language = row.get("language", "").strip()

        records.append(
            {
                "message": message,
                "label": label,
                "source_label": source_label,
                "source_original_label": "",
                "source_audit_action": "",
                "source_scam_type": "",
                "source_generator": "",
                "source_topic": "",
                "language": source_language,
                "source_language": source_language,
                "script_mode": _script_mode(message),
                "source": source,
                "source_record_id": f"manual-row-{row_number}",
                "is_synthetic": is_synthetic,
                "source_group_id": row.get("split_group", "").strip(),
                "review_status": review_status,
            }
        )

    return records, {
        "manual_blank_template_rows_skipped": blank_rows_skipped,
    }


def prepare_multilingual_dataset(
    *,
    uci_path: Path = UCI_DATASET_PATH,
    synthetic_source_path: Path = SYNTHETIC_DATASET_PATH,
    output_path: Path = PREPARED_DATASET_PATH,
    summary_path: Path = VALIDATION_SUMMARY_PATH,
    template_path: Path = MANUAL_TEMPLATE_PATH,
    download_if_missing: bool = True,
    refresh_source: bool = False,
) -> dict[str, object]:
    if not uci_path.is_file():
        raise FileNotFoundError(f"Existing UCI dataset not found at {uci_path}.")
    if synthetic_source_path.is_file() and not refresh_source:
        source_path = synthetic_source_path
    elif download_if_missing:
        source_path = _download_synthetic_source(
            synthetic_source_path,
            force=refresh_source,
        )
    else:
        raise FileNotFoundError(
            f"Synthetic source not found at {synthetic_source_path}; "
            "enable download_if_missing to fetch its pinned public revision."
        )

    uci_rows = _read_csv(uci_path, required_fields={"label", "message"})
    synthetic_rows = _read_csv(
        source_path,
        required_fields={"text", "label", "language"},
    )
    candidates = [
        _canonicalize_uci_row(row, source_row_number)
        for source_row_number, row in enumerate(uci_rows, start=1)
    ]
    manual_rows, manual_summary = _read_manual_records(template_path)
    candidates.extend(manual_rows)

    out_of_scope_counts: Counter[str] = Counter()
    synthetic_audit_counts: Counter[str] = Counter()
    for row in synthetic_rows:
        raw_language = row.get("language", "").strip().lower()
        canonical = _canonicalize_synthetic_row(row)
        if canonical is None:
            out_of_scope_counts[raw_language or "(missing)"] += 1
            continue
        candidates.append(canonical)
        audit_action = row.get("audit_action", "").strip().lower() or "(missing)"
        synthetic_audit_counts[f"{raw_language}:{audit_action}"] += 1

    valid_records, validation = validate_and_deduplicate(candidates)
    if not valid_records:
        raise ValueError("No valid multilingual records remained after validation.")

    output_records = [
        {field: record[field] for field in SCHEMA}
        for record in valid_records
    ]
    _write_csv(output_path, output_records)

    summary: dict[str, object] = {
        "schema": list(SCHEMA),
        "source_records_read": len(uci_rows) + len(synthetic_rows),
        "candidate_records": len(candidates),
        "out_of_scope_synthetic_records": sum(out_of_scope_counts.values()),
        "out_of_scope_synthetic_records_by_source_language": dict(
            sorted(out_of_scope_counts.items())
        ),
        "total_records": len(valid_records),
        "records_excluded_from_training": validation[
            "records_excluded_from_training"
        ],
        "exclusion_reason_counts": validation["exclusion_reason_counts"],
        "records_by_language": _counts(valid_records, "language"),
        "records_by_label": _counts(valid_records, "label"),
        "records_by_source": _counts(valid_records, "source"),
        "records_by_review_status": _counts(valid_records, "review_status"),
        "records_by_split": validation["split_counts"],
        "split_group_count": validation["split_group_count"],
        "records_using_source_record_id_group_fallback": validation[
            "records_using_source_record_id_group_fallback"
        ],
        "real_vs_synthetic_records": {
            "non_synthetic": sum(not bool(record["is_synthetic"]) for record in valid_records),
            "synthetic": sum(bool(record["is_synthetic"]) for record in valid_records),
        },
        "synthetic_source_audit_actions_by_language": dict(
            sorted(synthetic_audit_counts.items())
        ),
        "duplicate_records_removed": validation["duplicate_records_removed"],
        "exact_duplicate_groups": validation["exact_duplicate_groups"],
        "exact_duplicate_records_preserved": validation[
            "exact_duplicate_records_preserved"
        ],
        "invalid_records_excluded": validation["invalid_records_excluded"],
        "near_duplicate_detection": validation["near_duplicate_detection"],
        **manual_summary,
        "telugu_script_records": sum(
            record["language"] == "te" for record in valid_records
        ),
        "romanized_telugu_records": sum(
            record["language"] == "romanized_te" for record in valid_records
        ),
        "roman_script_telugu_english_mixed_records": sum(
            record["language"] == "te_en"
            and not contains_telugu_script(str(record["message"]))
            for record in valid_records
        ),
        "synthetic_records_are_real_world_evaluation_data": False,
        "real_world_evaluation_records_created": 0,
        "synthetic_source_revision": SYNTHETIC_REVISION,
        "synthetic_source_license": "CC BY 4.0; upstream model-provider terms also apply",
        "synthetic_training_use_status": (
            "Not approved; review upstream model-provider terms before model training."
        ),
    }
    _write_json(summary_path, summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Do not download the synthetic source if its local copy is missing.",
    )
    parser.add_argument(
        "--refresh-source",
        action="store_true",
        help="Re-download the pinned synthetic source even if the local copy exists.",
    )
    arguments = parser.parse_args()
    summary = prepare_multilingual_dataset(
        download_if_missing=not arguments.offline,
        refresh_source=arguments.refresh_source,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
