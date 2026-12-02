"""Conservative Telugu script and Romanized Telugu evidence detection.

This module detects Telugu-script letters and a narrow set of Romanized
Telugu evidence. It does not identify English, code-mixed language, or
scam-related content.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from enum import Enum

TELUGU_BLOCK_START = 0x0C00
TELUGU_BLOCK_END = 0x0C7F
MIN_TELUGU_LETTERS = 2

_URL_PATTERN = re.compile(
    r"(?i)(?:https?://|www\.)[^\s<>]+|"
    r"(?:\b[a-z0-9-]+\.)+[a-z]{2,}(?:/[^\s<>]*)?"
)
_ROMANIZED_TELUGU_TOKEN_PATTERN = re.compile(r"[a-z]+")

# These hand-reviewed, distinct lexical groups are intentionally narrow.
# Common English words and ambiguous short forms are excluded; a positive
# result requires evidence from at least two groups.
_ROMANIZED_TELUGU_INDICATOR_GROUPS = (
    frozenset({"meeru", "nenu", "naaku", "naku"}),
    frozenset({"ela", "ekkada", "chala", "chaala"}),
    frozenset(
        {
            "unnaru",
            "velthunnanu",
            "veltunnanu",
            "vellthunnanu",
            "ishtam",
            "istam",
        }
    ),
)
_MIN_ROMANIZED_TELUGU_TOKENS = 3


class LanguageCode(str, Enum):
    """Language evidence codes reported by this limited prototype."""

    TELUGU_SCRIPT = "te"
    ROMANIZED_TELUGU = "romanized_te"
    UNKNOWN = "unknown"


class DetectionStatus(str, Enum):
    """Whether sufficient Telugu-script evidence was found."""

    DETECTED = "detected"
    UNKNOWN = "unknown"


class ExplanationCode(str, Enum):
    """Stable, privacy-safe explanation codes."""

    TELUGU_SCRIPT_DETECTED = "telugu_script_detected"
    NO_TELUGU_SCRIPT = "no_telugu_script"
    MIXED_SCRIPT = "mixed_script"
    INSUFFICIENT_TELUGU_EVIDENCE = "insufficient_telugu_evidence"
    NON_LINGUISTIC_ONLY = "non_linguistic_only"
    EMPTY_INPUT = "empty_input"
    UNSUPPORTED_SCRIPT = "unsupported_script"
    ROMANIZED_TELUGU_DETECTED = "romanized_telugu_detected"
    INSUFFICIENT_ROMANIZED_TELUGU_EVIDENCE = (
        "insufficient_romanized_telugu_evidence"
    )


@dataclass(frozen=True, slots=True)
class LanguageDetectionResult:
    """Structured script-evidence result; it is not a language classifier."""

    language_code: LanguageCode
    detection_status: DetectionStatus
    explanation_code: ExplanationCode
    script_evidence: tuple[str, ...]
    uncertainty_reason: str | None


def _result(
    explanation_code: ExplanationCode,
    script_evidence: tuple[str, ...],
    uncertainty_reason: str | None = None,
) -> LanguageDetectionResult:
    if uncertainty_reason is None:
        return LanguageDetectionResult(
            language_code=LanguageCode.TELUGU_SCRIPT,
            detection_status=DetectionStatus.DETECTED,
            explanation_code=explanation_code,
            script_evidence=script_evidence,
            uncertainty_reason=None,
        )
    return LanguageDetectionResult(
        language_code=LanguageCode.UNKNOWN,
        detection_status=DetectionStatus.UNKNOWN,
        explanation_code=explanation_code,
        script_evidence=script_evidence,
        uncertainty_reason=uncertainty_reason,
    )


def _letter_script_counts(text: str) -> tuple[int, int, int]:
    telugu_letters = 0
    latin_letters = 0
    other_letters = 0

    for character in text:
        if not unicodedata.category(character).startswith("L"):
            continue

        codepoint = ord(character)
        name = unicodedata.name(character, "")
        if (
            TELUGU_BLOCK_START <= codepoint <= TELUGU_BLOCK_END
            and name.startswith("TELUGU ")
        ):
            telugu_letters += 1
        elif name.startswith("LATIN "):
            latin_letters += 1
        else:
            other_letters += 1

    return telugu_letters, latin_letters, other_letters


def detect_telugu_script(text: str) -> LanguageDetectionResult:
    """Detect conservative Telugu-script letter evidence.

    The detector applies NFC to a temporary analysis view, removes common URL
    forms, and counts only Unicode letters. It reports ``te`` only when at
    least two Telugu-block letters are present and there are no Latin or
    other-script letters. All other cases return ``unknown``. This threshold
    is a conservative script-evidence rule, not evidence of language
    understanding or a calibrated confidence level.

    Non-string input raises ``TypeError`` without including the submitted
    value in the error. Input text is not logged, returned, or modified.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string.")

    if not text or text.isspace():
        return _result(
            ExplanationCode.EMPTY_INPUT,
            (),
            uncertainty_reason="empty_or_whitespace_only",
        )

    analysis_text = unicodedata.normalize("NFC", text)
    analysis_text = _URL_PATTERN.sub(" ", analysis_text)
    telugu_letters, latin_letters, other_letters = _letter_script_counts(
        analysis_text
    )

    script_evidence = tuple(
        script
        for script, count in (
            ("telugu", telugu_letters),
            ("latin", latin_letters),
            ("other", other_letters),
        )
        if count
    )

    if not script_evidence:
        return _result(
            ExplanationCode.NON_LINGUISTIC_ONLY,
            (),
            uncertainty_reason="no_linguistic_letters",
        )

    if telugu_letters and (latin_letters or other_letters):
        return _result(
            ExplanationCode.MIXED_SCRIPT,
            script_evidence,
            uncertainty_reason="mixed_or_unsupported_script",
        )

    if other_letters:
        return _result(
            ExplanationCode.UNSUPPORTED_SCRIPT,
            script_evidence,
            uncertainty_reason="unsupported_script",
        )

    if not telugu_letters:
        return _result(
            ExplanationCode.NO_TELUGU_SCRIPT,
            script_evidence,
            uncertainty_reason="no_telugu_script_letters",
        )

    if telugu_letters < MIN_TELUGU_LETTERS:
        return _result(
            ExplanationCode.INSUFFICIENT_TELUGU_EVIDENCE,
            script_evidence,
            uncertainty_reason="insufficient_telugu_letters",
        )

    return _result(
        ExplanationCode.TELUGU_SCRIPT_DETECTED,
        script_evidence,
    )


def detect_romanized_telugu(text: str) -> LanguageDetectionResult:
    """Detect conservative evidence of Telugu written with Latin letters.

    The detector requires at least three distinct alphabetic tokens and
    indicators from at least two distinct Telugu-specific lexical groups.
    URLs are excluded before analysis, and any Telugu-block or non-ASCII
    letter prevents a ``romanized_te`` result. The small vocabulary does not
    cover every spelling or dialect; uncertain and unsupported text returns
    ``unknown``.

    Non-string input raises ``TypeError`` without including the submitted
    value in the error. Input text is not logged, returned, or modified.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string.")

    if not text or text.isspace():
        return _result(
            ExplanationCode.EMPTY_INPUT,
            (),
            uncertainty_reason="empty_or_whitespace_only",
        )

    analysis_text = unicodedata.normalize("NFC", text)
    analysis_text = _URL_PATTERN.sub(" ", analysis_text)
    telugu_letters, latin_letters, other_letters = _letter_script_counts(
        analysis_text
    )
    script_evidence = tuple(
        script
        for script, count in (
            ("telugu", telugu_letters),
            ("latin", latin_letters),
            ("other", other_letters),
        )
        if count
    )

    if not script_evidence:
        return _result(
            ExplanationCode.NON_LINGUISTIC_ONLY,
            (),
            uncertainty_reason="no_linguistic_letters",
        )

    if any(
        TELUGU_BLOCK_START <= ord(character) <= TELUGU_BLOCK_END
        or (
            unicodedata.category(character).startswith("L")
            and not character.isascii()
        )
        for character in analysis_text
    ):
        return _result(
            ExplanationCode.INSUFFICIENT_ROMANIZED_TELUGU_EVIDENCE,
            script_evidence,
            uncertainty_reason="non_latin_or_mixed_script",
        )

    tokens = _ROMANIZED_TELUGU_TOKEN_PATTERN.findall(
        analysis_text.casefold()
    )
    token_set = set(tokens)
    indicator_group_count = sum(
        bool(token_set.intersection(group))
        for group in _ROMANIZED_TELUGU_INDICATOR_GROUPS
    )
    if (
        len(token_set) < _MIN_ROMANIZED_TELUGU_TOKENS
        or indicator_group_count < 2
    ):
        return _result(
            ExplanationCode.INSUFFICIENT_ROMANIZED_TELUGU_EVIDENCE,
            script_evidence,
            uncertainty_reason="insufficient_or_ambiguous_latin_evidence",
        )

    return LanguageDetectionResult(
        language_code=LanguageCode.ROMANIZED_TELUGU,
        detection_status=DetectionStatus.DETECTED,
        explanation_code=ExplanationCode.ROMANIZED_TELUGU_DETECTED,
        script_evidence=("latin",),
        uncertainty_reason=None,
    )
