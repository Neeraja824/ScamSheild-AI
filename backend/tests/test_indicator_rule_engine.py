import csv
from dataclasses import FrozenInstanceError
from itertools import product
from pathlib import Path

import pytest

from ml.indicator_rule_engine import (
    INDICATOR_NAMES,
    AnalysisResult,
    IndicatorInputError,
    IndicatorValue,
    Outcome,
    analyze_indicators,
)

FIXTURE_PATH = (
    Path(__file__).resolve().parents[1]
    / "datasets"
    / "multilingual"
    / "synthetic_feature_test_cases.csv"
)


def _profile(*enabled: str) -> dict[str, bool]:
    selected = set(enabled)
    return {name: name in selected for name in INDICATOR_NAMES}


@pytest.mark.parametrize("indicator", INDICATOR_NAMES)
def test_each_indicator_individually_is_reported_without_a_conclusive_label(
    indicator: str,
) -> None:
    result = analyze_indicators(_profile(indicator))

    assert result.outcome is Outcome.NEEDS_REVIEW
    assert result.detected_indicators == (indicator,)
    assert set(result.not_detected_indicators) == set(INDICATOR_NAMES) - {
        indicator
    }
    assert len(result.reasons) >= 2


def test_all_indicators_absent_does_not_establish_legitimacy_or_safety() -> None:
    result = analyze_indicators(_profile())

    assert result.outcome is Outcome.NEEDS_REVIEW
    assert not result.detected_indicators
    assert not result.missing_indicators
    assert not result.unknown_indicators
    assert any("absence does not establish safety" in reason for reason in result.reasons)


def test_missing_inputs_are_reported_separately_from_false() -> None:
    result = analyze_indicators(
        {
            "urgency_indicator": False,
            "payment_request_indicator": True,
        }
    )

    assert result.outcome is Outcome.NEEDS_REVIEW
    assert result.not_detected_indicators == ("urgency_indicator",)
    assert result.detected_indicators == ("payment_request_indicator",)
    assert set(result.missing_indicators) == set(INDICATOR_NAMES) - {
        "urgency_indicator",
        "payment_request_indicator",
    }
    assert not result.unknown_indicators
    assert any("not been treated as false" in reason for reason in result.reasons)


def test_unknown_inputs_are_reported_separately_from_missing_and_false() -> None:
    result = analyze_indicators(
        {
            "urgency_indicator": IndicatorValue.UNKNOWN,
            "impersonation_indicator": False,
        }
    )

    assert result.outcome is Outcome.NEEDS_REVIEW
    assert result.unknown_indicators == ("urgency_indicator",)
    assert result.not_detected_indicators == ("impersonation_indicator",)
    assert set(result.missing_indicators) == set(INDICATOR_NAMES) - {
        "urgency_indicator",
        "impersonation_indicator",
    }
    assert any("could not be resolved" in reason for reason in result.reasons)


def test_all_indicators_missing_are_reported_as_missing() -> None:
    result = analyze_indicators({})

    assert result.outcome is Outcome.NEEDS_REVIEW
    assert not result.detected_indicators
    assert not result.not_detected_indicators
    assert result.missing_indicators == INDICATOR_NAMES
    assert not result.unknown_indicators


def test_all_indicators_unknown_are_reported_as_unknown() -> None:
    result = analyze_indicators(
        {name: IndicatorValue.UNKNOWN for name in INDICATOR_NAMES}
    )

    assert result.outcome is Outcome.NEEDS_REVIEW
    assert not result.detected_indicators
    assert not result.not_detected_indicators
    assert not result.missing_indicators
    assert result.unknown_indicators == INDICATOR_NAMES


def test_mixed_known_missing_and_unknown_states_remain_distinct() -> None:
    result = analyze_indicators(
        {
            "urgency_indicator": True,
            "impersonation_indicator": False,
            "payment_request_indicator": IndicatorValue.UNKNOWN,
        }
    )

    assert result.detected_indicators == ("urgency_indicator",)
    assert result.not_detected_indicators == ("impersonation_indicator",)
    assert result.unknown_indicators == ("payment_request_indicator",)
    assert set(result.missing_indicators) == {
        "sensitive_information_request_indicator",
        "unsolicited_promotion_indicator",
        "expected_communication_indicator",
    }
    assert result.outcome is Outcome.NEEDS_REVIEW


@pytest.mark.parametrize("indicator", INDICATOR_NAMES)
def test_each_indicator_state_is_preserved(indicator: str) -> None:
    values = {name: False for name in INDICATOR_NAMES}

    values[indicator] = True
    true_result = analyze_indicators(values)
    assert indicator in true_result.detected_indicators

    values[indicator] = False
    false_result = analyze_indicators(values)
    assert indicator in false_result.not_detected_indicators

    values[indicator] = IndicatorValue.UNKNOWN
    unknown_result = analyze_indicators(values)
    assert indicator in unknown_result.unknown_indicators
    assert indicator not in unknown_result.not_detected_indicators

    del values[indicator]
    missing_result = analyze_indicators(values)
    assert indicator in missing_result.missing_indicators
    assert indicator not in missing_result.not_detected_indicators

    values[indicator] = "invalid"
    with pytest.raises(IndicatorInputError, match=indicator):
        analyze_indicators(values)


@pytest.mark.parametrize(
    "invalid_value",
    ["yes", "no", "safe", "scam", 0, 1, None, [], object()],
)
def test_invalid_indicator_values_raise_safe_validation_error(
    invalid_value: object,
) -> None:
    with pytest.raises(IndicatorInputError, match="urgency_indicator"):
        analyze_indicators({"urgency_indicator": invalid_value})


def test_non_mapping_and_unsupported_indicator_names_are_rejected() -> None:
    with pytest.raises(IndicatorInputError, match="mapping"):
        analyze_indicators([("urgency_indicator", True)])  # type: ignore[arg-type]

    with pytest.raises(IndicatorInputError, match="unsupported indicator name"):
        analyze_indicators({"urgency": True})

    with pytest.raises(IndicatorInputError, match="unsupported indicator name"):
        analyze_indicators({"unexpected_indicator": False})


def test_invalid_value_mixed_with_valid_indicators_is_rejected() -> None:
    with pytest.raises(IndicatorInputError, match="payment_request_indicator"):
        analyze_indicators(
            {
                "urgency_indicator": True,
                "payment_request_indicator": "yes",
                "expected_communication_indicator": False,
            }
        )


@pytest.mark.parametrize(
    "indicator",
    (
        "urgency_indicator",
        "payment_request_indicator",
        "impersonation_indicator",
        "sensitive_information_request_indicator",
        "unsolicited_promotion_indicator",
    ),
)
def test_single_warning_indicator_never_establishes_scam(indicator: str) -> None:
    result = analyze_indicators(_profile(indicator))

    assert result.outcome is not Outcome.SCAM
    assert result.outcome is Outcome.NEEDS_REVIEW


@pytest.mark.parametrize(
    "warning",
    (
        "urgency_indicator",
        "impersonation_indicator",
        "payment_request_indicator",
        "sensitive_information_request_indicator",
        "unsolicited_promotion_indicator",
    ),
)
def test_expected_communication_does_not_override_warning(warning: str) -> None:
    result = analyze_indicators(_profile("expected_communication_indicator", warning))

    assert result.outcome is Outcome.NEEDS_REVIEW
    assert warning in result.detected_indicators
    assert "expected_communication_indicator" in result.detected_indicators
    assert any("does not override" in reason for reason in result.reasons)


def test_multiple_warning_indicators_do_not_prove_scam() -> None:
    result = analyze_indicators(
        _profile(
            "urgency_indicator",
            "payment_request_indicator",
            "impersonation_indicator",
            "sensitive_information_request_indicator",
        )
    )

    assert result.outcome is Outcome.NEEDS_REVIEW
    assert any("Multiple cues" in reason for reason in result.reasons)


def test_conflicting_indicator_profile_remains_needs_review() -> None:
    result = analyze_indicators(
        _profile(
            "expected_communication_indicator",
            "impersonation_indicator",
            "sensitive_information_request_indicator",
        )
    )

    assert result.outcome is Outcome.NEEDS_REVIEW
    assert any("does not override" in reason for reason in result.reasons)


def test_caller_mapping_is_not_mutated() -> None:
    indicators = {
        "urgency_indicator": True,
        "payment_request_indicator": IndicatorValue.UNKNOWN,
    }
    original = indicators.copy()

    analyze_indicators(indicators)

    assert indicators == original


def test_result_is_immutable_and_explanation_fields_are_consistent() -> None:
    result = analyze_indicators(_profile("payment_request_indicator"))

    assert isinstance(result, AnalysisResult)
    assert result.outcome is Outcome.NEEDS_REVIEW
    assert result.detected_indicators == ("payment_request_indicator",)
    assert set(result.detected_indicators).isdisjoint(
        result.not_detected_indicators
    )
    assert set(result.missing_indicators).isdisjoint(result.unknown_indicators)
    assert result.reasons
    assert result.limitations
    assert "independently" in result.recommended_next_step
    assert not any("safe" in reason.lower() and "does not" not in reason.lower()
                   for reason in result.reasons)

    with pytest.raises(FrozenInstanceError):
        result.outcome = Outcome.SCAM  # type: ignore[misc]


def test_result_outcome_cannot_be_changed_through_instance_dict() -> None:
    result = analyze_indicators(_profile("impersonation_indicator"))

    assert not hasattr(result, "__dict__")
    assert result.outcome is Outcome.NEEDS_REVIEW


def test_results_are_repeatable_and_all_outcome_labels_are_defined() -> None:
    indicators = _profile("urgency_indicator", "expected_communication_indicator")

    assert analyze_indicators(indicators) == analyze_indicators(indicators)
    assert {outcome.value for outcome in Outcome} == {
        "legitimate",
        "spam",
        "scam",
        "needs_review",
    }


def test_no_boolean_indicator_profile_establishes_scam() -> None:
    for profile in product((False, True), repeat=len(INDICATOR_NAMES)):
        indicators = dict(zip(INDICATOR_NAMES, profile))
        result = analyze_indicators(indicators)
        repeated_result = analyze_indicators(indicators)

        assert result == repeated_result
        assert result.outcome is Outcome.NEEDS_REVIEW
        assert result.outcome in set(Outcome)
        assert result.detected_indicators == tuple(
            name for name, value in indicators.items() if value is True
        )
        assert result.not_detected_indicators == tuple(
            name for name, value in indicators.items() if value is False
        )
        assert not result.missing_indicators
        assert not result.unknown_indicators
        assert result.reasons
        assert "contextual evidence" in result.reasons[0]
        assert result.limitations
        assert "independently" in result.recommended_next_step
        explanation = " ".join(
            (*result.reasons, *result.limitations, result.recommended_next_step)
        ).lower()
        assert "message is safe" not in explanation
        assert "communication is safe" not in explanation
        assert "guaranteed" not in explanation
        assert "accuracy" not in explanation


def test_all_fixture_rows_map_to_valid_indicator_only_inputs() -> None:
    with FIXTURE_PATH.open("r", encoding="utf-8-sig", newline="") as fixture_file:
        rows = list(csv.DictReader(fixture_file))

    assert len(rows) == 93
    categories = set()
    outcomes = set()

    for row in rows:
        assert row["is_synthetic"] == "true"
        assert row["source_type"] == "synthetic"
        assert row["language"] in {"te", "romanized_te", "te_en"}
        categories.add(row["expected_test_category"])

        indicators = {}
        for name in INDICATOR_NAMES:
            value = row[name]
            assert value in {"true", "false"}
            indicators[name] = value == "true"

        result = analyze_indicators(indicators)
        outcomes.add(result.outcome)
        assert result.detected_indicators == tuple(
            name for name in INDICATOR_NAMES if indicators[name]
        )
        assert not result.missing_indicators
        assert not result.unknown_indicators

    assert categories == {
        "expected_communication",
        "unsolicited_promotion",
        "suspicious_communication",
        "potential_deception_or_fraud",
        "needs_human_review",
    }
    assert outcomes == {Outcome.NEEDS_REVIEW}
