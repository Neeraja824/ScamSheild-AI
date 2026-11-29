import csv
import json

from ml.prepare_multilingual_dataset import (
    MANUAL_TEMPLATE_PATH,
    SYNTHETIC_DATASET_PATH,
    UCI_DATASET_PATH,
    SCHEMA,
    prepare_multilingual_dataset,
    validate_and_deduplicate,
)


def test_whitespace_normalization_preserves_telugu_and_romanized_text() -> None:
    telugu = "  మీ బ్యాంక్\n ఖాతా  "
    romanized = "  Mee banku\tkhata  "
    records, summary = validate_and_deduplicate(
        [
            {
                "message": telugu,
                "label": "scam",
                "language": "te",
                "source": "test-fixture-only",
                "is_synthetic": True,
                "review_status": "reviewed",
            },
            {
                "message": romanized,
                "label": "legitimate",
                "language": "romanized_te",
                "source": "test-fixture-only",
                "is_synthetic": True,
                "review_status": "reviewed",
            },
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
            {
                "message": "A message   with spaces",
                "label": "spam",
                "language": "english",
                "source": "test-fixture-only",
                "is_synthetic": True,
                "review_status": "source_labeled",
            },
            {
                "message": "A message\nwith spaces",
                "label": "spam",
                "language": "english",
                "source": "test-fixture-only",
                "is_synthetic": True,
                "review_status": "source_labeled",
            },
            {
                "message": "తెలుగు text",
                "label": "unknown",
                "language": "english",
                "source": "test-fixture-only",
                "is_synthetic": True,
                "review_status": "approved",
            },
            {
                "message": "  ",
                "label": "legitimate",
                "language": "english",
                "source": "test-fixture-only",
                "is_synthetic": True,
                "review_status": "reviewed",
            },
            {
                "message": "Latin test message",
                "label": "scam",
                "language": "unknown",
                "source": "test-fixture-only",
                "is_synthetic": True,
                "review_status": "reviewed",
            },
        ]
    )

    assert len(records) == 1
    assert summary["duplicate_records_removed"] == 1
    assert summary["invalid_records_excluded"] == 3
    assert summary["validation_issue_counts"] == {
        "invalid_label": 1,
        "invalid_language": 1,
        "invalid_review_status": 1,
        "language_mismatch": 1,
        "missing_message": 1,
    }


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
    assert tuple(template_reader.fieldnames or ()) == SCHEMA
    assert {row["label"] for row in rows} == {"legitimate", "spam", "scam"}
    assert summary["total_records"] == 5547
    assert summary["out_of_scope_synthetic_records"] == 1193
    assert summary["real_vs_synthetic_records"] == {
        "non_synthetic": 5160,
        "synthetic": 387,
    }
    assert summary["records_by_review_status"]["unreviewed"] == 341
    te_en_unreviewed = [
        row
        for row in rows
        if row["language"] == "te_en" and row["review_status"] == "unreviewed"
    ]
    assert len(te_en_unreviewed) == 106
    assert all(row["is_synthetic"] == "true" for row in te_en_unreviewed)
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


def test_only_reviewed_manual_records_enter_prepared_data(tmp_path) -> None:
    output_path = tmp_path / "multilingual.csv"
    summary_path = tmp_path / "summary.json"
    template_path = tmp_path / "template.csv"

    with template_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=SCHEMA)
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
                "message": "TEST-ONLY తెలుగు",
                "label": "legitimate",
                "language": "te",
                "source": "test-fixture",
                "is_synthetic": "true",
                "split_group": "",
                "review_status": "reviewed",
            }
        )
        writer.writerow(
            {
                "message": "TEST-ONLY pending message",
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

    assert summary["total_records"] == 5548
    assert summary["manual_blank_template_rows_skipped"] == 3
    assert summary["manual_pending_review_records_excluded"] == 1
    test_record = next(row for row in rows if row["message"] == "TEST-ONLY తెలుగు")
    assert test_record["is_synthetic"] == "true"
    assert test_record["review_status"] == "reviewed"
    assert not any("TEST-ONLY pending" in row["message"] for row in rows)
    assert summary["records_by_review_status"]["unreviewed"] == 341
