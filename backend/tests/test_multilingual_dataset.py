import csv
import json

from ml.prepare_multilingual_dataset import (
    MANUAL_TEMPLATE_PATH,
    MANUAL_TEMPLATE_SCHEMA,
    SYNTHETIC_DATASET_PATH,
    UCI_DATASET_PATH,
    SCHEMA,
    _canonicalize_synthetic_row,
    prepare_multilingual_dataset,
    validate_and_deduplicate,
)


def _record(
    *,
    message: str = "[TEST FIXTURE ONLY] Ordinary English test content.",
    label: str = "legitimate",
    language: str = "english",
    source: str = "test-fixture",
    source_record_id: str = "fixture-1",
    review_status: str = "reviewed",
    is_synthetic: bool = False,
    source_group_id: str = "",
    source_label: str | None = None,
) -> dict[str, object]:
    return {
        "message": message,
        "label": label,
        "source_label": label if source_label is None else source_label,
        "source_original_label": "",
        "language": language,
        "source_language": language,
        "source": source,
        "source_record_id": source_record_id,
        "is_synthetic": is_synthetic,
        "source_group_id": source_group_id,
        "review_status": review_status,
    }


def test_whitespace_normalization_preserves_telugu_and_romanized_text() -> None:
    telugu = "  మీ బ్యాంక్\n ఖాతా  "
    romanized = "  Mee banku\tkhata  "
    records, summary = validate_and_deduplicate(
        [
            _record(
                message=telugu,
                label="scam",
                language="te",
                source_record_id="telugu-fixture-1",
            ),
            _record(
                message=romanized,
                language="romanized_te",
                source_record_id="romanized-fixture-1",
            ),
        ]
    )

    assert [record["message"] for record in records] == [
        "మీ బ్యాంక్ ఖాతా",
        "Mee banku khata",
    ]
    assert summary["invalid_records_excluded"] == 0
    assert "మీ బ్యాంక్" in records[0]["message"]


def test_validation_rejects_bad_labels_statuses_language_and_duplicates() -> None:
    records, summary = validate_and_deduplicate(
        [
            _record(
                message="A message   with spaces",
                label="spam",
                source_label="spam",
                source_record_id="duplicate-1",
            ),
            _record(
                message="A message\nwith spaces",
                label="spam",
                source_label="spam",
                source_record_id="duplicate-2",
            ),
            _record(
                message="A message with an unsupported label",
                label="unknown",
                source_label="unknown",
                source_record_id="bad-label",
                review_status="approved",
            ),
            _record(
                message=" ",
                source_record_id="empty-message",
            ),
            _record(
                message="Latin test message",
                language="unknown",
                source_record_id="bad-language",
            ),
        ]
    )

    assert len(records) == 2
    assert summary["duplicate_records_removed"] == 0
    assert summary["exact_duplicate_groups"] == 1
    assert summary["exact_duplicate_records_preserved"] == 2
    assert summary["invalid_records_excluded"] == 3
    assert summary["exclusion_reason_counts"] == {
        "invalid_label": 1,
        "invalid_language": 1,
        "invalid_review_status": 1,
        "missing_message": 1,
        "source_status_mismatch": 1,
    }
    assert records[0]["split_group"] == records[1]["split_group"]
    assert records[0]["split"] == records[1]["split"]


def test_blank_template_rows_are_not_imported_and_source_status_is_preserved(
    tmp_path,
) -> None:
    output_path = tmp_path / "multilingual.csv"
    summary_path = tmp_path / "summary.json"
    template_path = tmp_path / "template.csv"

    summary = prepare_multilingual_dataset(
        uci_path=UCI_DATASET_PATH,
        synthetic_source_path=SYNTHETIC_DATASET_PATH,
        output_path=output_path,
        summary_path=summary_path,
        template_path=template_path,
        download_if_missing=False,
    )

    with output_path.open("r", encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    stored_summary = json.loads(summary_path.read_text(encoding="utf-8"))
    with template_path.open("r", encoding="utf-8", newline="") as file:
        template_reader = csv.DictReader(file)
        template_rows = list(template_reader)

    assert tuple(rows[0]) == SCHEMA
    assert tuple(template_reader.fieldnames or ()) == MANUAL_TEMPLATE_SCHEMA
    assert {row["label"] for row in rows}.issubset({"legitimate", "spam", "scam"})
    assert summary["total_records"] == len(rows)
    assert summary["out_of_scope_synthetic_records"] == 1193
    assert "unreviewed" not in summary["records_by_review_status"]
    assert "needs_review" not in summary["records_by_review_status"]
    assert summary["records_excluded_from_training"] > 0
    assert summary["exclusion_reason_counts"]["unreviewed"] > 0
    assert summary["exclusion_reason_counts"]["ambiguous_synthetic_safe_label"] > 0
    assert summary["exclusion_reason_counts"]["missing_review_status"] > 0
    assert all(row["source_record_id"] for row in rows)
    assert all(row["split_group"] and row["split"] for row in rows)
    assert all(row["source_label"] != "safe" for row in rows)
    assert all(
        row["review_status"] in {"source_labeled", "reviewed"}
        for row in rows
    )
    assert all(row["is_synthetic"] == "false" for row in rows)
    assert all(
        row["script_mode"]
        in {"telugu_script", "latin_script", "mixed_script", "other"}
        for row in rows
    )
    assert summary["duplicate_records_removed"] == 0
    assert summary["near_duplicate_detection"].startswith("Exact normalized text")
    assert summary["manual_blank_template_rows_skipped"] == 3
    assert {row["language"] for row in template_rows} == {
        "te",
        "romanized_te",
        "te_en",
    }
    assert all(
        not row["message"] and row["review_status"] == "needs_review"
        for row in template_rows
    )
    assert summary["synthetic_records_are_real_world_evaluation_data"] is False
    assert stored_summary == summary
    assert MANUAL_TEMPLATE_PATH.name == "manual_telugu_messages_template.csv"
    by_group = {}
    for row in rows:
        by_group.setdefault(row["split_group"], set()).add(row["split"])
    assert all(len(splits) == 1 for splits in by_group.values())
    uci_rows = [
        row
        for row in rows
        if row["source"] == "https://archive.ics.uci.edu/dataset/228/sms+spam+collection"
    ]
    assert all(row["source_record_id"].startswith("uci-row-") for row in uci_rows)
    assert all(
        row["label"] == {"ham": "legitimate", "spam": "spam"}[row["source_label"]]
        for row in uci_rows
    )
    assert all(row["review_status"] == "source_labeled" for row in uci_rows)


def test_only_reviewed_manual_records_enter_prepared_data(tmp_path) -> None:
    output_path = tmp_path / "multilingual.csv"
    summary_path = tmp_path / "summary.json"
    template_path = tmp_path / "template.csv"

    with template_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=MANUAL_TEMPLATE_SCHEMA)
        writer.writeheader()
        for language in ("te", "romanized_te", "te_en"):
            writer.writerow(
                {
                    "message": "",
                    "label": "",
                    "language": language,
                    "source": "",
                    "is_synthetic": "false",
                    "split_group": "",
                    "review_status": "needs_review",
                }
            )
        writer.writerow(
            {
                "message": "TEST-ONLY reviewed fixture",
                "label": "legitimate",
                "language": "english",
                "source": "test-fixture",
                "is_synthetic": "false",
                "split_group": "",
                "review_status": "reviewed",
            }
        )
        writer.writerow(
            {
                "message": "TEST-ONLY pending fixture",
                "label": "",
                "language": "romanized_te",
                "source": "test-fixture",
                "is_synthetic": "true",
                "split_group": "",
                "review_status": "needs_review",
            }
        )

    summary = prepare_multilingual_dataset(
        uci_path=UCI_DATASET_PATH,
        synthetic_source_path=SYNTHETIC_DATASET_PATH,
        output_path=output_path,
        summary_path=summary_path,
        template_path=template_path,
        download_if_missing=False,
    )
    with output_path.open("r", encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))

    assert summary["manual_blank_template_rows_skipped"] == 3
    assert summary["records_excluded_from_training"] > 0
    assert summary["exclusion_reason_counts"]["needs_review"] == 1
    test_record = next(row for row in rows if row["message"] == "TEST-ONLY reviewed fixture")
    assert test_record["is_synthetic"] == "false"
    assert test_record["review_status"] == "reviewed"
    assert not any("TEST-ONLY pending" in row["message"] for row in rows)


def test_unreviewed_pending_and_missing_status_records_are_excluded() -> None:
    records, summary = validate_and_deduplicate(
        [
            _record(source_record_id="unreviewed", review_status="unreviewed"),
            _record(source_record_id="pending", review_status="needs_review"),
            _record(source_record_id="missing-status", review_status=""),
        ]
    )

    assert records == []
    assert summary["records_excluded_from_training"] == 3
    assert summary["exclusion_reason_counts"]["unreviewed"] == 1
    assert summary["exclusion_reason_counts"]["needs_review"] == 1
    assert summary["exclusion_reason_counts"]["missing_review_status"] == 1


def test_missing_or_conflicting_source_record_ids_are_excluded() -> None:
    records, summary = validate_and_deduplicate(
        [
            _record(source_record_id=""),
            _record(
                source_record_id="missing-label",
                label="",
                source_label="",
            ),
            _record(
                message="A distinct fixture message.",
                source_record_id="collision",
            ),
            _record(
                message="A conflicting fixture message.",
                source_record_id="collision",
            ),
        ]
    )

    assert records == []
    assert summary["exclusion_reason_counts"]["missing_source_record_id"] == 1
    assert summary["exclusion_reason_counts"]["missing_label"] == 1
    assert summary["exclusion_reason_counts"]["conflicting_source_record_id"] == 2


def test_source_id_collision_with_invalid_record_excludes_valid_copy() -> None:
    records, summary = validate_and_deduplicate(
        [
            _record(source_record_id="shared-id"),
            _record(
                message="Invalid source record copy.",
                source_record_id="shared-id",
                label="",
                source_label="",
            ),
        ]
    )

    assert records == []
    assert summary["exclusion_reason_counts"]["conflicting_source_record_id"] == 2
    assert summary["exclusion_reason_counts"]["missing_label"] == 1


def test_synthetic_safe_is_excluded_and_supported_scam_label_is_preserved() -> None:
    safe_row = _canonicalize_synthetic_row(
        {
            "row_id": "safe-row",
            "text": "TEST FIXTURE ONLY safe label.",
            "label": "safe",
            "original_label": "safe",
            "scam_type": "none",
            "language": "en",
            "audit_action": "keep",
            "review_status": "reviewed",
        }
    )
    scam_row = _canonicalize_synthetic_row(
        {
            "row_id": "scam-row",
            "text": "TEST FIXTURE ONLY supported scam label.",
            "label": "scam",
            "original_label": "scam",
            "scam_type": "fake_kyc",
            "language": "en",
            "audit_action": "keep",
            "review_status": "reviewed",
        }
    )
    ambiguous_scam_row = _canonicalize_synthetic_row(
        {
            "row_id": "ambiguous-scam-row",
            "text": "TEST FIXTURE ONLY ambiguous scam label.",
            "label": "scam",
            "original_label": "scam",
            "scam_type": "unknown",
            "language": "en",
            "audit_action": "keep",
            "review_status": "reviewed",
        }
    )
    assert safe_row is not None
    assert scam_row is not None
    assert ambiguous_scam_row is not None

    records, summary = validate_and_deduplicate(
        [safe_row, scam_row, ambiguous_scam_row]
    )

    assert len(records) == 1
    assert records[0]["label"] == "scam"
    assert records[0]["source_label"] == "scam"
    assert records[0]["source_original_label"] == "scam"
    assert records[0]["source_record_id"] == "scam-row"
    assert records[0]["source_scam_type"] == "fake_kyc"
    assert records[0]["source_language"] == "en"
    assert summary["exclusion_reason_counts"]["ambiguous_synthetic_safe_label"] == 1
    assert summary["exclusion_reason_counts"]["ambiguous_synthetic_scam_definition"] == 1


def test_synthetic_audit_action_is_not_a_review_status() -> None:
    missing_review = _canonicalize_synthetic_row(
        {
            "row_id": "no-review-status",
            "text": "TEST FIXTURE ONLY source audit action.",
            "label": "scam",
            "original_label": "scam",
            "scam_type": "fake_kyc",
            "language": "en",
            "audit_action": "keep",
        }
    )
    falsely_reviewed = _canonicalize_synthetic_row(
        {
            "row_id": "unreviewed-source-action",
            "text": "TEST FIXTURE ONLY unreviewed action.",
            "label": "scam",
            "original_label": "scam",
            "scam_type": "fake_kyc",
            "language": "en",
            "audit_action": "unreviewed",
            "review_status": "reviewed",
        }
    )
    assert missing_review is not None
    assert missing_review["review_status"] == ""
    assert missing_review["source_audit_action"] == "keep"
    assert falsely_reviewed is not None

    prepared, summary = validate_and_deduplicate([missing_review, falsely_reviewed])

    assert prepared == []
    assert summary["exclusion_reason_counts"]["missing_review_status"] == 1
    assert summary["exclusion_reason_counts"]["unreviewed"] == 1


def test_privacy_warning_excludes_record_without_disclosing_message() -> None:
    records, summary = validate_and_deduplicate(
        [_record(message="TEST FIXTURE ONLY call 0000000000.")]
    )

    assert records == []
    assert summary["exclusion_reason_counts"]["privacy_warning_possible_phone_number"] == 1


def test_exact_duplicate_label_conflicts_are_excluded() -> None:
    records, summary = validate_and_deduplicate(
        [
            _record(
                message="Conflicting label fixture text.",
                source_record_id="label-a",
                label="legitimate",
            ),
            _record(
                message="Conflicting label fixture text.",
                source_record_id="label-b",
                label="spam",
                source_label="spam",
            ),
        ]
    )

    assert records == []
    assert summary["exclusion_reason_counts"]["conflicting_duplicate_labels"] == 2


def test_unreviewed_conflicting_duplicate_prevents_other_row_from_passing() -> None:
    records, summary = validate_and_deduplicate(
        [
            _record(
                message="Unreviewed conflict fixture.",
                source_record_id="reviewed-copy",
                label="legitimate",
            ),
            _record(
                message="Unreviewed conflict fixture.",
                source_record_id="unreviewed-copy",
                label="spam",
                source_label="spam",
                review_status="unreviewed",
            ),
        ]
    )

    assert records == []
    assert summary["exclusion_reason_counts"]["conflicting_duplicate_labels"] == 2
    assert summary["exclusion_reason_counts"]["unreviewed"] == 1


def test_duplicate_records_with_different_lineage_are_preserved_and_grouped() -> None:
    records, summary = validate_and_deduplicate(
        [
            _record(
                message="Exact duplicate fixture text.",
                source_record_id="source-a-row",
                source_group_id="campaign-a",
            ),
            _record(
                message="Exact duplicate fixture text.",
                source_record_id="source-b-row",
                source_group_id="campaign-b",
                source="another-test-source",
            ),
        ]
    )

    assert len(records) == 2
    assert {record["source_record_id"] for record in records} == {
        "source-a-row",
        "source-b-row",
    }
    assert {record["source_group_id"] for record in records} == {
        "campaign-a",
        "campaign-b",
    }
    assert records[0]["split_group"] == records[1]["split_group"]
    assert records[0]["split"] == records[1]["split"]
    assert summary["duplicate_records_removed"] == 0


def test_related_groups_never_cross_deterministic_splits() -> None:
    records = [
        _record(
            message=f"TEST FIXTURE ONLY group {group_number} member {member}.",
            source_record_id=f"record-{group_number}-{member}",
            source_group_id=f"group-{group_number}",
        )
        for group_number in range(40)
        for member in range(2)
    ]

    prepared, _ = validate_and_deduplicate(records)

    split_names = {record["split"] for record in prepared}
    assert split_names == {"train", "validation", "test"}
    by_lineage = {}
    for record in prepared:
        by_lineage.setdefault(record["source_group_id"], set()).add(record["split"])
    assert all(len(splits) == 1 for splits in by_lineage.values())
