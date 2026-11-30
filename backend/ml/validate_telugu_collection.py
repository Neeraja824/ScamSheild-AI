"""Validate the separate Telugu collection CSV without changing its contents."""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path
from typing import Iterable, Mapping

COLLECTION_DIR = Path(__file__).resolve().parents[1] / "datasets" / "multilingual"
DEFAULT_INPUT_PATH = COLLECTION_DIR / "telugu_collection_template.csv"

COLLECTION_COLUMNS = (
    "message",
    "label",
    "language",
    "source_type",
    "consent_confirmed",
    "is_synthetic",
    "review_status",
    "reviewer_agreement",
    "source_batch_id",
    "split_group",
    "source_terms_confirmed",
)
ALLOWED_LANGUAGES = {"te", "romanized_te", "te_en", "english"}
ALLOWED_LABELS = {"legitimate", "spam", "scam"}
ALLOWED_SOURCE_TYPES = {
    "voluntary_contribution",
    "licensed_public_dataset",
    "synthetic_generated",
}
ALLOWED_CONSENT_VALUES = {"yes", "no", "not_applicable"}
ALLOWED_SYNTHETIC_VALUES = {"true", "false"}
ALLOWED_REVIEW_STATUSES = {"needs_review", "reviewed"}
ALLOWED_REVIEWER_AGREEMENTS = {
    "pending",
    "agreed",
    "disagreed",
    "adjudicated",
}
ALLOWED_SOURCE_TERM_VALUES = {"yes", "no", "not_applicable"}

EMAIL_OR_PAYMENT_ID_PATTERN = re.compile(
    r"(?i)\b[a-z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-z0-9.-]+\b"
)
PHONE_PATTERN = re.compile(
    r"(?<!\d)(?:\+?\d{1,3}[ .()\-]?)?(?:\d[ .()\-]?){9,12}(?!\d)"
)
ACCOUNT_PATTERN = re.compile(r"(?<!\d)(?:\d[ -]?){8,18}(?!\d)")
OTP_CONTEXT_PATTERN = re.compile(
    r"(?i)\b(?:otp|one[- ]time(?: password| code)?|verification code|"
    r"passcode|security code)\b[^\d]{0,30}\d{4,8}\b|"
    r"\b\d{4,8}\b[^\w]{0,30}\b(?:otp|one[- ]time(?: password| code)?|"
    r"verification code|passcode|security code)\b"
)
URL_PATTERN = re.compile(
    r"(?i)\b(?:https?://|www\.)[^\s<>\]]+|"
    r"\b(?:[a-z0-9-]+\.)+[a-z]{2,}\b"
)
NAME_CONTEXT_PATTERN = re.compile(
    r"(?i)\b(?:name|dear|mr\.?|mrs\.?|ms\.?|miss|dr\.?)"
    r"\s*[:,-]?\s+[a-z][a-z'-]{1,}\b"
)


def _value(row: Mapping[object, object], field: str) -> str:
    value = row.get(field, "")
    return value.strip() if isinstance(value, str) else ""


def _privacy_warnings(message: str) -> set[str]:
    warnings: set[str] = set()
    if PHONE_PATTERN.search(message):
        warnings.add("possible_phone_number")
    if EMAIL_OR_PAYMENT_ID_PATTERN.search(message):
        warnings.add("possible_email_or_payment_id")
    if OTP_CONTEXT_PATTERN.search(message):
        warnings.add("possible_otp_or_verification_code")
    if ACCOUNT_PATTERN.search(message):
        warnings.add("possible_account_number")
    if URL_PATTERN.search(message):
        warnings.add("possible_url_or_domain")
    if NAME_CONTEXT_PATTERN.search(message):
        warnings.add("possible_name_in_context")
    return warnings


def privacy_warning_codes(message: str) -> frozenset[str]:
    """Return heuristic privacy warning codes without exposing matched text."""
    return frozenset(_privacy_warnings(message))


def _record_result(
    row: Mapping[object, object],
    row_number: int,
) -> tuple[dict[str, object], dict[str, str]]:
    values = {field: _value(row, field) for field in COLLECTION_COLUMNS}
    errors: set[str] = set()
    warnings = _privacy_warnings(values["message"]) if values["message"] else set()

    if not values["message"]:
        errors.add("missing_message")
    if values["label"] and values["label"] not in ALLOWED_LABELS:
        errors.add("invalid_label")
    if values["language"] not in ALLOWED_LANGUAGES:
        errors.add("invalid_language")
    if values["source_type"] not in ALLOWED_SOURCE_TYPES:
        errors.add("invalid_source_type")
    if values["consent_confirmed"] not in ALLOWED_CONSENT_VALUES:
        errors.add("invalid_consent_confirmation")
    if values["is_synthetic"] not in ALLOWED_SYNTHETIC_VALUES:
        errors.add("invalid_synthetic_status")
    if values["review_status"] not in ALLOWED_REVIEW_STATUSES:
        errors.add("invalid_review_status")
    if values["reviewer_agreement"] not in ALLOWED_REVIEWER_AGREEMENTS:
        errors.add("invalid_reviewer_agreement")
    if values["source_terms_confirmed"] not in ALLOWED_SOURCE_TERM_VALUES:
        errors.add("invalid_source_terms_confirmation")
    if not values["source_batch_id"]:
        errors.add("missing_source_batch_id")

    if not values["label"] and values["review_status"] != "needs_review":
        errors.add("blank_label_requires_needs_review")
    if values["label"] and values["review_status"] == "needs_review":
        errors.add("needs_review_label_must_be_blank")
    if values["review_status"] == "reviewed":
        if not values["label"]:
            errors.add("reviewed_record_requires_label")
        if values["reviewer_agreement"] not in {"agreed", "adjudicated"}:
            errors.add("reviewed_record_requires_agreement")
    if values["review_status"] == "needs_review":
        warnings.add("annotation_needs_review")
        if values["reviewer_agreement"] not in {"pending", "disagreed"}:
            errors.add("needs_review_agreement_mismatch")
    if values["reviewer_agreement"] == "disagreed":
        warnings.add("reviewer_disagreement")

    source_type = values["source_type"]
    consent = values["consent_confirmed"]
    is_synthetic = values["is_synthetic"]
    terms = values["source_terms_confirmed"]

    if source_type == "voluntary_contribution":
        if consent != "yes":
            errors.add("voluntary_contribution_requires_consent")
        if is_synthetic != "false":
            errors.add("voluntary_contribution_must_be_genuine")
        if terms != "not_applicable":
            errors.add("voluntary_contribution_terms_must_be_not_applicable")
        if not values["split_group"]:
            errors.add("missing_contributor_split_group")
    elif source_type == "licensed_public_dataset":
        if consent != "not_applicable":
            errors.add("public_dataset_consent_must_be_not_applicable")
        if is_synthetic != "false":
            errors.add("public_dataset_must_be_non_synthetic")
        if terms != "yes":
            errors.add("public_dataset_terms_not_confirmed")
    elif source_type == "synthetic_generated":
        if consent != "not_applicable":
            errors.add("synthetic_consent_must_be_not_applicable")
        if is_synthetic != "true":
            errors.add("synthetic_source_must_be_marked_synthetic")
        if terms != "yes":
            errors.add("synthetic_source_terms_not_confirmed")

    if any(key is None for key in row):
        errors.add("extra_csv_fields")

    result: dict[str, object] = {
        "row_number": row_number,
        "errors": errors,
        "warnings": warnings,
        "training_eligible": False,
    }
    return result, values


def validate_rows(rows: Iterable[Mapping[object, object]]) -> dict[str, object]:
    """Validate parsed rows and return a report containing no message values."""
    results: list[dict[str, object]] = []
    values_by_result: list[dict[str, str]] = []
    blank_rows_skipped = 0

    for row_number, row in enumerate(rows, start=2):
        values = {field: _value(row, field) for field in COLLECTION_COLUMNS}
        if not any(values.values()) and not any(key is None for key in row):
            blank_rows_skipped += 1
            continue
        result, values = _record_result(row, row_number)
        results.append(result)
        values_by_result.append(values)

    message_groups: dict[str, list[int]] = {}
    for index, values in enumerate(values_by_result):
        normalized_message = re.sub(r"\s+", " ", values["message"]).strip()
        if normalized_message:
            message_groups.setdefault(normalized_message, []).append(index)

    duplicate_fields = (
        "label",
        "language",
        "source_type",
        "consent_confirmed",
        "is_synthetic",
        "review_status",
        "reviewer_agreement",
        "source_batch_id",
        "split_group",
        "source_terms_confirmed",
    )
    for indexes in message_groups.values():
        if len(indexes) < 2:
            continue
        signatures = {
            tuple(values_by_result[index][field] for field in duplicate_fields)
            for index in indexes
        }
        warning = "conflicting_duplicate" if len(signatures) > 1 else "duplicate_message"
        for index in indexes:
            warnings = results[index]["warnings"]
            assert isinstance(warnings, set)
            warnings.add(warning)

    for result, values in zip(results, values_by_result):
        errors = result["errors"]
        warnings = result["warnings"]
        assert isinstance(errors, set)
        assert isinstance(warnings, set)
        result["training_eligible"] = (
            not errors
            and not warnings
            and values["review_status"] == "reviewed"
            and values["label"] in ALLOWED_LABELS
            and values["reviewer_agreement"] in {"agreed", "adjudicated"}
        )
        result["errors"] = sorted(errors)
        result["warnings"] = sorted(warnings)

    invalid_records = sum(bool(result["errors"]) for result in results)
    records_with_warnings = sum(bool(result["warnings"]) for result in results)
    warning_count = sum(len(result["warnings"]) for result in results)
    training_eligible = sum(bool(result["training_eligible"]) for result in results)

    return {
        "records_checked": len(results),
        "blank_rows_skipped": blank_rows_skipped,
        "valid_records": len(results) - invalid_records,
        "invalid_records": invalid_records,
        "records_with_warnings": records_with_warnings,
        "warnings_requiring_manual_review": warning_count,
        "training_eligible_records": training_eligible,
        "records_excluded_from_training": len(results) - training_eligible,
        "privacy_checks_are_heuristic": True,
        "details": results,
    }


def validate_collection_csv(input_path: Path) -> dict[str, object]:
    """Read and validate a CSV without printing or changing its contents."""
    with input_path.open("r", encoding="utf-8-sig", newline="") as source_file:
        reader = csv.DictReader(source_file)
        if reader.fieldnames is None:
            raise ValueError("CSV is missing its header.")
        if len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError("CSV contains duplicate column names.")

        missing_columns = set(COLLECTION_COLUMNS) - set(reader.fieldnames)
        extra_columns = set(reader.fieldnames) - set(COLLECTION_COLUMNS)
        if missing_columns or extra_columns:
            missing = ", ".join(sorted(missing_columns)) or "none"
            extra = ", ".join(sorted(extra_columns)) or "none"
            raise ValueError(
                f"CSV schema mismatch; missing columns: {missing}; "
                f"unexpected columns: {extra}."
            )
        return validate_rows(reader)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate the Telugu collection CSV without displaying message text."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT_PATH,
        help="Collection CSV path (defaults to the project collection template).",
    )
    args = parser.parse_args(argv)

    try:
        report = validate_collection_csv(args.input)
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        parser.error(f"Could not validate collection CSV: {error}")

    print(json.dumps(report, ensure_ascii=True, indent=2))
    return 1 if report["invalid_records"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
