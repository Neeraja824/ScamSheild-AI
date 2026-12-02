"""Cautious analysis of structured communication indicators only."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum

INDICATOR_NAMES = (
    "urgency_indicator",
    "impersonation_indicator",
    "payment_request_indicator",
    "sensitive_information_request_indicator",
    "unsolicited_promotion_indicator",
    "expected_communication_indicator",
)


class IndicatorValue(Enum):
    """Explicit non-Boolean assessment states accepted as indicator values."""

    UNKNOWN = "unknown"


class Outcome(str, Enum):
    """Supported result labels; indicator-only analysis yields needs_review."""

    LEGITIMATE = "legitimate"
    SPAM = "spam"
    SCAM = "scam"
    NEEDS_REVIEW = "needs_review"


class IndicatorInputError(ValueError):
    """Raised when the structured indicator input violates its contract."""


@dataclass(frozen=True, slots=True)
class AnalysisResult:
    """Immutable, explainable output for one indicator-only assessment."""

    outcome: Outcome
    detected_indicators: tuple[str, ...]
    not_detected_indicators: tuple[str, ...]
    missing_indicators: tuple[str, ...]
    unknown_indicators: tuple[str, ...]
    reasons: tuple[str, ...]
    limitations: tuple[str, ...]
    recommended_next_step: str


_INDICATOR_REASONS = {
    "urgency_indicator": (
        "Urgency can occur in legitimate communications and does not establish fraud."
    ),
    "impersonation_indicator": (
        "An impersonation cue is a warning, not proof that an identity is false."
    ),
    "payment_request_indicator": (
        "A payment request alone does not establish fraud."
    ),
    "sensitive_information_request_indicator": (
        "A sensitive-information request needs context about purpose, authorization, and channel."
    ),
    "unsolicited_promotion_indicator": (
        "A promotion cue may indicate unwanted promotion, but does not establish fraud."
    ),
    "expected_communication_indicator": (
        "Expected communication does not verify the sender or guarantee safety."
    ),
}

_LIMITATIONS = (
    "These abstract indicators do not verify sender identity, intent, or authenticity.",
    "No contextual evidence was supplied; the result is not a finding that the communication is harmful or safe.",
    "This module does not read message text or assess any language.",
)

_RECOMMENDED_NEXT_STEP = (
    "Have a person review any unresolved concern and verify the sender or request "
    "through a contact channel obtained independently. Do not share passwords, "
    "codes, payment details, or other sensitive information."
)


def analyze_indicators(
    indicators: Mapping[str, bool | IndicatorValue],
) -> AnalysisResult:
    """Validate and explain six abstract indicators without inferring a verdict.

    Omitted keys are reported as missing. Use ``IndicatorValue.UNKNOWN`` for an
    assessment that was attempted but could not be resolved. Because no
    contextual evidence is accepted by this function, every valid input yields
    ``needs_review`` rather than a conclusive class.
    """
    if not isinstance(indicators, Mapping):
        raise IndicatorInputError("indicators must be a mapping.")

    supplied = dict(indicators)
    if any(type(name) is not str or name not in INDICATOR_NAMES for name in supplied):
        raise IndicatorInputError("indicators contains an unsupported indicator name.")

    for name, value in supplied.items():
        if type(value) is bool or value is IndicatorValue.UNKNOWN:
            continue
        raise IndicatorInputError(
            f"{name} must be True, False, or IndicatorValue.UNKNOWN."
        )

    detected = tuple(
        name for name in INDICATOR_NAMES if supplied.get(name) is True
    )
    not_detected = tuple(
        name for name in INDICATOR_NAMES if supplied.get(name) is False
    )
    unknown = tuple(
        name
        for name in INDICATOR_NAMES
        if supplied.get(name) is IndicatorValue.UNKNOWN
    )
    missing = tuple(name for name in INDICATOR_NAMES if name not in supplied)

    reasons = [
        "The six indicators do not provide the contextual evidence needed to establish legitimacy, spam, or fraud."
    ]
    reasons.extend(_INDICATOR_REASONS[name] for name in detected)

    if len(detected) > 1:
        reasons.append(
            "Multiple cues may increase concern, but their combination does not prove deception or fraud."
        )

    warning_indicators = set(detected).difference(
        {"expected_communication_indicator"}
    )
    if (
        "expected_communication_indicator" in detected
        and warning_indicators
    ):
        reasons.append(
            "Expected communication does not override the other detected warning indicators."
        )

    if missing:
        reasons.append(
            "Missing indicators were not assessed and have not been treated as false."
        )
    if unknown:
        reasons.append(
            "Unknown indicators could not be resolved and have not been treated as false."
        )
    if not detected:
        reasons.append(
            "No indicators were detected, but their absence does not establish safety or legitimacy."
        )

    return AnalysisResult(
        outcome=Outcome.NEEDS_REVIEW,
        detected_indicators=detected,
        not_detected_indicators=not_detected,
        missing_indicators=missing,
        unknown_indicators=unknown,
        reasons=tuple(reasons),
        limitations=_LIMITATIONS,
        recommended_next_step=_RECOMMENDED_NEXT_STEP,
    )
