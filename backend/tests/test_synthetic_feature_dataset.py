import csv
import re
from collections import Counter
from pathlib import Path


DATASET_PATH = (
    Path(__file__).resolve().parents[1]
    / "datasets"
    / "multilingual"
    / "synthetic_feature_test_cases.csv"
)

EXPECTED_COLUMNS = (
    "test_case_id",
    "language",
    "urgency_indicator",
    "impersonation_indicator",
    "payment_request_indicator",
    "sensitive_information_request_indicator",
    "unsolicited_promotion_indicator",
    "expected_communication_indicator",
    "expected_test_category",
    "is_synthetic",
    "source_type",
)
LANGUAGES = {"te", "romanized_te", "te_en"}
TEST_CATEGORIES = {
    "expected_communication",
    "unsolicited_promotion",
    "suspicious_communication",
    "potential_deception_or_fraud",
    "needs_human_review",
}
CATEGORY_COUNTS_PER_LANGUAGE = {
    "expected_communication": 6,
    "unsolicited_promotion": 6,
    "suspicious_communication": 3,
    "potential_deception_or_fraud": 6,
    "needs_human_review": 10,
}
INDICATOR_COLUMNS = (
    "urgency_indicator",
    "impersonation_indicator",
    "payment_request_indicator",
    "sensitive_information_request_indicator",
    "unsolicited_promotion_indicator",
    "expected_communication_indicator",
)
TEST_CASE_ID_PATTERN = re.compile(
    r"(?:TE|ROM|MIX)-"
    r"(?:expected_communication|unsolicited_promotion|"
    r"suspicious_communication|potential_deception_or_fraud|"
    r"needs_human_review)-\d{2}"
)


def _read_dataset() -> tuple[list[str], list[dict[str, str]]]:
    with DATASET_PATH.open("r", encoding="utf-8-sig", newline="") as dataset_file:
        reader = csv.DictReader(dataset_file)
        return list(reader.fieldnames or []), list(reader)


def _assert_scenario(
    rows: list[dict[str, str]],
    language: str,
    enabled_indicators: set[str],
    expected_category: str,
) -> None:
    matching_rows = [
        row
        for row in rows
        if row["language"] == language
        and all(
            row[indicator]
            == ("true" if indicator in enabled_indicators else "false")
            for indicator in INDICATOR_COLUMNS
        )
    ]

    assert matching_rows
    assert {
        row["expected_test_category"] for row in matching_rows
    } == {expected_category}


def test_csv_exists_and_can_be_read() -> None:
    assert DATASET_PATH.is_file()
    fieldnames, rows = _read_dataset()
    assert fieldnames
    assert rows


def test_csv_contains_exactly_90_data_rows() -> None:
    _, rows = _read_dataset()

    assert len(rows) == 93


def test_required_columns_are_present() -> None:
    fieldnames, _ = _read_dataset()

    assert set(EXPECTED_COLUMNS).issubset(fieldnames)


def test_only_allowed_languages_are_present() -> None:
    _, rows = _read_dataset()

    assert {row["language"] for row in rows}.issubset(LANGUAGES)


def test_each_language_contains_31_rows() -> None:
    _, rows = _read_dataset()
    language_counts = Counter(row["language"] for row in rows)

    assert language_counts == {
        "te": 31,
        "romanized_te": 31,
        "te_en": 31,
    }


def test_only_documented_test_categories_are_present() -> None:
    _, rows = _read_dataset()

    assert {row["expected_test_category"] for row in rows}.issubset(
        TEST_CATEGORIES
    )


def test_each_language_category_combination_contains_six_rows() -> None:
    _, rows = _read_dataset()
    counts = Counter(
        (row["language"], row["expected_test_category"]) for row in rows
    )

    assert counts == {
        (language, category): count
        for language in LANGUAGES
        for category, count in CATEGORY_COUNTS_PER_LANGUAGE.items()
    }


def test_isolated_indicators_have_explicit_scenarios() -> None:
    _, rows = _read_dataset()
    scenarios = (
        ("urgency_indicator", "needs_human_review"),
        ("impersonation_indicator", "needs_human_review"),
        ("payment_request_indicator", "needs_human_review"),
        ("sensitive_information_request_indicator", "needs_human_review"),
        ("unsolicited_promotion_indicator", "unsolicited_promotion"),
        ("expected_communication_indicator", "expected_communication"),
    )

    for language in LANGUAGES:
        for indicator, category in scenarios:
            _assert_scenario(rows, language, {indicator}, category)


def test_expected_communication_without_suspicious_indicators_is_present() -> None:
    _, rows = _read_dataset()

    for language in LANGUAGES:
        _assert_scenario(
            rows,
            language,
            {"expected_communication_indicator"},
            "expected_communication",
        )


def test_risk_indicators_are_not_individually_assigned_a_scam_category() -> None:
    _, rows = _read_dataset()
    assert "scam" not in TEST_CATEGORIES

    for language in LANGUAGES:
        for indicator in (
            "urgency_indicator",
            "impersonation_indicator",
            "payment_request_indicator",
            "sensitive_information_request_indicator",
        ):
            _assert_scenario(
                rows,
                language,
                {indicator},
                "needs_human_review",
            )


def test_combinations_and_conflicting_signals_are_represented() -> None:
    _, rows = _read_dataset()
    scenarios = (
        (
            {"urgency_indicator", "payment_request_indicator"},
            "suspicious_communication",
        ),
        (
            {"impersonation_indicator", "payment_request_indicator"},
            "potential_deception_or_fraud",
        ),
        (
            {
                "impersonation_indicator",
                "sensitive_information_request_indicator",
            },
            "potential_deception_or_fraud",
        ),
        (
            {
                "urgency_indicator",
                "impersonation_indicator",
                "payment_request_indicator",
                "sensitive_information_request_indicator",
            },
            "potential_deception_or_fraud",
        ),
        (
            {
                "expected_communication_indicator",
                "impersonation_indicator",
            },
            "needs_human_review",
        ),
        (
            {
                "expected_communication_indicator",
                "sensitive_information_request_indicator",
            },
            "needs_human_review",
        ),
        (
            {
                "urgency_indicator",
                "sensitive_information_request_indicator",
                "unsolicited_promotion_indicator",
            },
            "needs_human_review",
        ),
    )

    for language in LANGUAGES:
        for enabled_indicators, category in scenarios:
            _assert_scenario(rows, language, enabled_indicators, category)


def test_indicators_contain_only_boolean_values() -> None:
    _, rows = _read_dataset()

    assert all(
        row[column] in {"true", "false"}
        for row in rows
        for column in INDICATOR_COLUMNS
    )


def test_test_case_ids_are_unique_and_non_empty() -> None:
    _, rows = _read_dataset()
    case_ids = [row["test_case_id"].strip() for row in rows]

    assert all(case_ids)
    assert len(case_ids) == len(set(case_ids))


def test_complete_csv_rows_are_not_duplicated() -> None:
    fieldnames, rows = _read_dataset()
    complete_rows = [tuple(row[column] for column in fieldnames) for row in rows]

    assert len(complete_rows) == len(set(complete_rows))


def test_every_row_is_explicitly_synthetic() -> None:
    _, rows = _read_dataset()

    assert all(
        row["is_synthetic"] == "true" and row["source_type"] == "synthetic"
        for row in rows
    )


def test_dataset_contains_no_message_text_or_content_columns() -> None:
    fieldnames, rows = _read_dataset()
    normalized_fields = {field.lower() for field in fieldnames}

    assert not normalized_fields.intersection({"message", "text", "content"})
    assert tuple(fieldnames) == EXPECTED_COLUMNS
    assert all(
        TEST_CASE_ID_PATTERN.fullmatch(row["test_case_id"])
        for row in rows
    )


def test_no_required_field_is_empty() -> None:
    _, rows = _read_dataset()

    assert all(
        value.strip()
        for row in rows
        for value in row.values()
        if value is not None
    )
