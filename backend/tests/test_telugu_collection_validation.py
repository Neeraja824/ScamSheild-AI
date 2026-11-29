import csv

from ml.validate_telugu_collection import (
    COLLECTION_COLUMNS,
    main,
    validate_collection_csv,
)


def _valid_record(**overrides: str) -> dict[str, str]:
    record = {
        "message": "[TEST FIXTURE ONLY] Ordinary test content.",
        "label": "legitimate",
        "language": "english",
        "source_type": "voluntary_contribution",
        "consent_confirmed": "yes",
        "is_synthetic": "false",
        "review_status": "reviewed",
        "reviewer_agreement": "agreed",
        "source_batch_id": "test-batch",
        "split_group": "test-group",
        "source_terms_confirmed": "not_applicable",
    }
    record.update(overrides)
    return record


def _write_csv(path, records: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=COLLECTION_COLUMNS)
        writer.writeheader()
        writer.writerows(records)


def test_reviewed_consented_record_is_training_eligible(tmp_path) -> None:
    csv_path = tmp_path / "collection.csv"
    _write_csv(csv_path, [_valid_record()])

    report = validate_collection_csv(csv_path)

    assert report["valid_records"] == 1
    assert report["invalid_records"] == 0
    assert report["training_eligible_records"] == 1
    assert report["records_excluded_from_training"] == 0


def test_needs_review_record_requires_blank_label_and_is_excluded(tmp_path) -> None:
    csv_path = tmp_path / "collection.csv"
    _write_csv(
        csv_path,
        [
            _valid_record(
                label="",
                review_status="needs_review",
                reviewer_agreement="pending",
            )
        ],
    )

    report = validate_collection_csv(csv_path)

    assert report["valid_records"] == 1
    assert report["invalid_records"] == 0
    assert report["training_eligible_records"] == 0
    assert report["records_excluded_from_training"] == 1
    assert "annotation_needs_review" in report["details"][0]["warnings"]


def test_invalid_and_incomplete_records_are_reported(tmp_path) -> None:
    csv_path = tmp_path / "collection.csv"
    _write_csv(
        csv_path,
        [
            _valid_record(label="", review_status="reviewed"),
            _valid_record(
                language="telugu",
                consent_confirmed="no",
                source_batch_id="",
                split_group="",
            ),
        ],
    )

    report = validate_collection_csv(csv_path)

    assert report["invalid_records"] == 2
    assert report["training_eligible_records"] == 0
    assert "blank_label_requires_needs_review" in report["details"][0]["errors"]
    assert "invalid_language" in report["details"][1]["errors"]
    assert "voluntary_contribution_requires_consent" in report["details"][1]["errors"]
    assert "missing_source_batch_id" in report["details"][1]["errors"]
    assert "missing_contributor_split_group" in report["details"][1]["errors"]


def test_reviewer_disagreement_is_flagged_and_excluded(tmp_path) -> None:
    csv_path = tmp_path / "collection.csv"
    _write_csv(
        csv_path,
        [
            _valid_record(
                label="",
                review_status="needs_review",
                reviewer_agreement="disagreed",
            )
        ],
    )

    report = validate_collection_csv(csv_path)

    assert report["invalid_records"] == 0
    assert report["records_with_warnings"] == 1
    assert "reviewer_disagreement" in report["details"][0]["warnings"]
    assert report["records_excluded_from_training"] == 1


def test_privacy_warnings_do_not_print_or_modify_message(tmp_path, capsys) -> None:
    csv_path = tmp_path / "collection.csv"
    message = (
        "[TEST FIXTURE ONLY] OTP 0000; email test@example.invalid; "
        "phone 0000000000; account 111122223333; https://example.invalid"
    )
    _write_csv(csv_path, [_valid_record(message=message)])
    original_content = csv_path.read_text(encoding="utf-8")

    exit_code = main(["--input", str(csv_path)])
    output = capsys.readouterr().out

    assert exit_code == 0
    assert "possible_otp_or_verification_code" in output
    assert "possible_email_or_payment_id" in output
    assert "possible_phone_number" in output
    assert "possible_account_number" in output
    assert "possible_url_or_domain" in output
    assert "0000000000" not in output
    assert "test@example.invalid" not in output
    assert "OTP 0000" not in output
    assert "message" not in output
    assert csv_path.read_text(encoding="utf-8") == original_content

    report = validate_collection_csv(csv_path)
    assert report["records_excluded_from_training"] == 1
    assert report["privacy_checks_are_heuristic"] is True


def test_duplicate_and_conflicting_records_are_flagged(tmp_path) -> None:
    csv_path = tmp_path / "collection.csv"
    first = _valid_record()
    exact_duplicate = _valid_record()
    conflicting_duplicate = _valid_record(label="spam")
    _write_csv(csv_path, [first, exact_duplicate, conflicting_duplicate])

    report = validate_collection_csv(csv_path)

    assert report["records_with_warnings"] == 3
    assert all(
        "conflicting_duplicate" in detail["warnings"]
        for detail in report["details"]
    )
    assert report["training_eligible_records"] == 0
    assert report["records_excluded_from_training"] == 3


def test_blank_template_placeholder_is_skipped(tmp_path) -> None:
    csv_path = tmp_path / "collection.csv"
    _write_csv(csv_path, [{column: "" for column in COLLECTION_COLUMNS}])

    report = validate_collection_csv(csv_path)

    assert report["records_checked"] == 0
    assert report["blank_rows_skipped"] == 1
    assert report["invalid_records"] == 0
    assert report["training_eligible_records"] == 0
