"""Prepare a separate, validated multilingual message dataset."""

from __future__ import annotations

import argparse
import csv
import json
import re
import tempfile
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path
from typing import Iterable, Mapping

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
VALID_REVIEW_STATUSES = {
    "source_labeled",
    "reviewed",
    "needs_review",
    "keep",
    "flip",
    "unreviewed",
}
UCI_LABEL_MAP = {"ham": "legitimate", "spam": "spam"}
SYNTHETIC_LABEL_MAP = {"safe": "legitimate", "scam": "scam"}
SYNTHETIC_LANGUAGE_MAP = {
    "en": "english",
    "te_en": "te_en",
}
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


def validate_and_deduplicate(
    records: Iterable[Mapping[str, object]],
) -> tuple[list[dict[str, object]], dict[str, object]]:
    """Validate canonical records, normalize spacing, and remove exact duplicates."""
    accepted: list[dict[str, object]] = []
    seen_messages: dict[str, dict[str, object]] = {}
    invalid_rows = 0
    duplicate_rows = 0
    issue_counts: Counter[str] = Counter()

    for record in records:
        message_value = record.get("message")
        message = normalize_whitespace(message_value if isinstance(message_value, str) else "")
        label_value = record.get("label")
        label = label_value.strip().lower() if isinstance(label_value, str) else ""
        language_value = record.get("language")
        language = language_value.strip() if isinstance(language_value, str) else ""
        source_value = record.get("source")
        source = source_value.strip() if isinstance(source_value, str) else ""
        review_status_value = record.get("review_status")
        review_status = (
            review_status_value.strip().lower()
            if isinstance(review_status_value, str)
            else ""
        )
        split_group_value = record.get("split_group", "")
        split_group = (
            split_group_value.strip()
            if isinstance(split_group_value, str)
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

        issues: list[str] = []
        if not message:
            issues.append("missing_message")
        if label not in VALID_LABELS:
            issues.append("invalid_label")
        if language not in VALID_LANGUAGES:
            issues.append("invalid_language")
        if review_status not in VALID_REVIEW_STATUSES:
            issues.append("invalid_review_status")
        if not source:
            issues.append("missing_source")
        if is_synthetic is None:
            issues.append("invalid_is_synthetic")
        if message and language in VALID_LANGUAGES:
            mismatch = _language_mismatch(message, language)
            if mismatch:
                issues.append("language_mismatch")

        if issues:
            invalid_rows += 1
            issue_counts.update(issues)
            continue

        normalized_record: dict[str, object] = {
            "message": message,
            "label": label,
            "language": language,
            "source": source,
            "is_synthetic": is_synthetic,
            "split_group": split_group,
            "review_status": review_status,
        }
        existing = seen_messages.get(message)
        if existing is not None:
            duplicate_rows += 1
            if any(
                existing[field] != normalized_record[field]
                for field in ("label", "language", "is_synthetic", "review_status")
            ):
                invalid_rows += 1
                issue_counts["conflicting_duplicate"] += 1
            continue

        seen_messages[message] = normalized_record
        accepted.append(normalized_record)

    return accepted, {
        "invalid_records_excluded": invalid_rows,
        "duplicate_records_removed": duplicate_rows,
        "validation_issue_counts": dict(sorted(issue_counts.items())),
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


def _canonicalize_uci_row(row: Mapping[str, str]) -> dict[str, object]:
    raw_label = row.get("label", "").strip().lower()
    return {
        "message": row.get("message", ""),
        "label": UCI_LABEL_MAP.get(raw_label, raw_label),
        "language": "english",
        "source": UCI_SOURCE,
        "is_synthetic": False,
        "split_group": "",
        "review_status": "source_labeled",
    }


def _canonicalize_synthetic_row(row: Mapping[str, str]) -> dict[str, object] | None:
    raw_language = row.get("language", "").strip().lower()
    if raw_language in KNOWN_SYNTHETIC_LANGUAGES and raw_language not in SYNTHETIC_LANGUAGE_MAP:
        return None

    raw_label = row.get("label", "").strip().lower()
    return {
        "message": row.get("text", ""),
        "label": SYNTHETIC_LABEL_MAP.get(raw_label, raw_label),
        "language": SYNTHETIC_LANGUAGE_MAP.get(raw_language, raw_language),
        "source": SYNTHETIC_SOURCE,
        "is_synthetic": True,
        "split_group": "",
        "review_status": row.get("audit_action", "").strip().lower(),
    }


def _counts(records: Iterable[Mapping[str, object]], field: str) -> dict[str, int]:
    return dict(
        sorted(
            Counter(str(record[field]) for record in records).items()
        )
    )


def _write_csv(path: Path, records: list[Mapping[str, object]]) -> None:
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
            writer = csv.DictWriter(temporary_file, fieldnames=SCHEMA)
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
    _write_csv(path, placeholders)


def _read_manual_records(
    path: Path,
) -> tuple[list[dict[str, object]], dict[str, object]]:
    _create_manual_template(path)
    rows = _read_csv(path, required_fields=set(SCHEMA))
    records: list[dict[str, object]] = []
    blank_rows_skipped = 0
    pending_review_rows = 0
    invalid_rows = 0
    issue_counts: Counter[str] = Counter()

    for row in rows:
        message = normalize_whitespace(row.get("message", ""))
        label = row.get("label", "").strip()
        source = row.get("source", "").strip()
        review_status = row.get("review_status", "").strip().lower()

        if not message and not label and not source:
            blank_rows_skipped += 1
            continue
        if review_status == "needs_review":
            pending_review_rows += 1
            continue
        if review_status != "reviewed":
            invalid_rows += 1
            issue_counts["manual_record_not_reviewed"] += 1
            continue
        if not message or not label or not source:
            invalid_rows += 1
            issue_counts["manual_missing_required_field"] += 1
            continue
        is_synthetic = row.get("is_synthetic", "").strip().lower()
        if is_synthetic not in {"false", "0", "true", "1"}:
            invalid_rows += 1
            issue_counts["manual_invalid_synthetic_flag"] += 1
            continue

        records.append(
            {
                "message": row.get("message", ""),
                "label": label,
                "language": row.get("language", "").strip(),
                "source": source,
                "is_synthetic": is_synthetic,
                "split_group": row.get("split_group", "").strip(),
                "review_status": review_status,
            }
        )

    return records, {
        "manual_blank_template_rows_skipped": blank_rows_skipped,
        "manual_pending_review_records_excluded": pending_review_rows,
        "manual_invalid_records_excluded": invalid_rows,
        "manual_validation_issue_counts": dict(sorted(issue_counts.items())),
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
    candidates = [_canonicalize_uci_row(row) for row in uci_rows]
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

    combined_issue_counts = Counter(validation["validation_issue_counts"])
    combined_issue_counts.update(manual_summary["manual_validation_issue_counts"])
    total_invalid_records = (
        int(validation["invalid_records_excluded"])
        + int(manual_summary["manual_invalid_records_excluded"])
    )

    summary: dict[str, object] = {
        "schema": list(SCHEMA),
        "source_records_read": len(uci_rows) + len(synthetic_rows),
        "candidate_records": len(candidates),
        "out_of_scope_synthetic_records": sum(out_of_scope_counts.values()),
        "out_of_scope_synthetic_records_by_source_language": dict(
            sorted(out_of_scope_counts.items())
        ),
        "total_records": len(valid_records),
        "records_by_language": _counts(valid_records, "language"),
        "records_by_label": _counts(valid_records, "label"),
        "records_by_source": _counts(valid_records, "source"),
        "records_by_review_status": _counts(valid_records, "review_status"),
        "real_vs_synthetic_records": {
            "non_synthetic": sum(not bool(record["is_synthetic"]) for record in valid_records),
            "synthetic": sum(bool(record["is_synthetic"]) for record in valid_records),
        },
        "synthetic_source_audit_actions_by_language": dict(
            sorted(synthetic_audit_counts.items())
        ),
        "duplicate_records_removed": validation["duplicate_records_removed"],
        "invalid_records_excluded": total_invalid_records,
        "validation_issue_counts": dict(sorted(combined_issue_counts.items())),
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
