"""Conservative Telugu script, Romanized Telugu, and mixed-language evidence.

This module detects Telugu-script letters and a narrow set of Romanized
Telugu evidence. Its mixed-language detector requires independent evidence
for Telugu and English; it does not assess message intent or scam-related
content.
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
_ENGLISH_TOKEN_PATTERN = re.compile(r"[^\W\d_]+", re.UNICODE)

# These hand-reviewed, distinct lexical groups are intentionally narrow.
# Common English words and ambiguous short forms are excluded. Positive
# Romanized detection also requires action/state/preference evidence.
_ROMANIZED_TELUGU_PREDICATE_INDICATORS = frozenset(
    {
        "unnaru",
        "velthunnanu",
        "veltunnanu",
        "vellthunnanu",
        "ishtam",
        "istam",
    }
)
_ROMANIZED_TELUGU_INDICATOR_GROUPS = (
    frozenset({"meeru", "nenu", "naaku", "naku"}),
    frozenset({"ela", "ekkada", "chala", "chaala"}),
    _ROMANIZED_TELUGU_PREDICATE_INDICATORS,
)
_MIN_ROMANIZED_TELUGU_TOKENS = 3
_ENGLISH_MIXED_LANGUAGE_WORDS = frozenset(
    {
        "beautiful",
        "book",
        "class",
        "family",
        "food",
        "friend",
        "garden",
        "good",
        "hello",
        "house",
        "language",
        "lesson",
        "meeting",
        "morning",
        "music",
        "office",
        "school",
        "student",
        "teacher",
        "thank",
        "thanks",
        "today",
        "tomorrow",
        "weather",
        "welcome",
        "work",
    }
)
_MIN_ENGLISH_EVIDENCE_TOKENS = 2


class LanguageCode(str, Enum):
    """Language evidence codes reported by this limited prototype."""

    TELUGU_SCRIPT = "te"
    ROMANIZED_TELUGU = "romanized_te"
    TELUGU_ENGLISH_MIXED = "te_en"
    ENGLISH = "english"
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
    MIXED_LANGUAGE_DETECTED = "mixed_language_detected"
    INSUFFICIENT_MIXED_LANGUAGE_EVIDENCE = (
        "insufficient_mixed_language_evidence"
    )
    ENGLISH_CONTEXT_DETECTED = "english_context_detected"
    INSUFFICIENT_ENGLISH_EVIDENCE = "insufficient_english_evidence"
    AMBIGUOUS_LANGUAGE_EVIDENCE = "ambiguous_language_evidence"


@dataclass(frozen=True, slots=True)
class LanguageDetectionResult:
    """Structured script-evidence result; it is not a language classifier."""

    language_code: LanguageCode
    detection_status: DetectionStatus
    explanation_code: ExplanationCode
    script_evidence: tuple[str, ...]
    uncertainty_reason: str | None


_ROMANIZED_TELUGU_INDICATORS = frozenset().union(
    *_ROMANIZED_TELUGU_INDICATOR_GROUPS
)
_ENGLISH_SUBJECT_PRONOUNS = frozenset(
    {"i", "you", "he", "she", "it", "we", "they"}
)
_ENGLISH_DETERMINERS = frozenset(
    {
        "a",
        "an",
        "her",
        "his",
        "my",
        "our",
        "the",
        "their",
        "this",
        "that",
        "these",
        "those",
        "your",
    }
)
_ENGLISH_AUXILIARIES = frozenset(
    {
        "am",
        "are",
        "be",
        "been",
        "being",
        "can",
        "could",
        "did",
        "do",
        "does",
        "had",
        "has",
        "have",
        "is",
        "might",
        "must",
        "should",
        "was",
        "were",
        "will",
        "would",
    }
)
_ENGLISH_PREPOSITIONS = frozenset(
    {
        "after",
        "at",
        "before",
        "by",
        "for",
        "from",
        "in",
        "into",
        "near",
        "of",
        "on",
        "through",
        "to",
        "with",
    }
)
_ENGLISH_ADJECTIVES = frozenset(
    {
        "available",
        "beautiful",
        "free",
        "little",
        "open",
        "peaceful",
        "pleasant",
        "quiet",
        "ready",
        "small",
    }
)
_ENGLISH_NOUNS = frozenset(
    {
        "bird",
        "book",
        "cafe",
        "café",
        "class",
        "coffee",
        "college",
        "evening",
        "garden",
        "lunch",
        "meeting",
        "museum",
        "office",
        "rain",
        "room",
        "schedule",
        "sister",
        "student",
        "table",
        "teacher",
        "timetable",
        "weather",
        "window",
    }
)
_ENGLISH_VERBS = frozenset(
    {
        "arrive",
        "arrives",
        "arrived",
        "closes",
        "closed",
        "close",
        "looks",
        "looked",
        "look",
        "opens",
        "opened",
        "open",
        "read",
        "reads",
        "reading",
        "sings",
        "sang",
        "starts",
        "started",
        "start",
        "visit",
        "visits",
        "visited",
        "walk",
        "walked",
        "walks",
    }
)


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


def _has_english_context(tokens: tuple[str, ...]) -> bool:
    for index, token in enumerate(tokens):
        if token in _ENGLISH_DETERMINERS:
            noun_index = next(
                (
                    candidate
                    for candidate in range(index + 1, min(index + 4, len(tokens)))
                    if tokens[candidate] in _ENGLISH_NOUNS
                ),
                None,
            )
            if noun_index is not None and _has_english_predicate(tokens, noun_index):
                return True

        if token in _ENGLISH_SUBJECT_PRONOUNS and index + 1 < len(tokens):
            following = tokens[index + 1]
            if following in _ENGLISH_AUXILIARIES:
                complement = tokens[index + 2 : index + 7]
                if (
                    complement
                    and complement[0] not in _ENGLISH_AUXILIARIES
                    and any(
                        item in _ENGLISH_ADJECTIVES | _ENGLISH_NOUNS
                        for item in complement
                    )
                ):
                    return True
                if (
                    len(complement) >= 2
                    and complement[0] in _ENGLISH_PREPOSITIONS
                    and any(item in _ENGLISH_NOUNS for item in complement[1:])
                ):
                    return True
                if (
                    complement
                    and complement[0] not in _ENGLISH_AUXILIARIES
                    and any(item in _ENGLISH_VERBS for item in complement)
                ):
                    return True

            if following in _ENGLISH_VERBS:
                complement = tokens[index + 2 : index + 8]
                if any(
                    item in _ENGLISH_DETERMINERS | _ENGLISH_PREPOSITIONS
                    for item in complement
                ) and any(
                    item in _ENGLISH_NOUNS for item in complement
                ):
                    return True

        if (
            token in _ENGLISH_AUXILIARIES
            and index + 2 < len(tokens)
            and tokens[index + 1] in _ENGLISH_SUBJECT_PRONOUNS
        ):
            complement = tokens[index + 2 : index + 7]
            if any(item in _ENGLISH_ADJECTIVES for item in complement):
                return True
            if (
                len(complement) >= 2
                and complement[0] in _ENGLISH_PREPOSITIONS
                and any(item in _ENGLISH_NOUNS for item in complement[1:])
            ):
                return True

    return False


def _has_english_predicate(
    tokens: tuple[str, ...],
    noun_index: int,
) -> bool:
    for index in range(noun_index + 1, min(noun_index + 5, len(tokens))):
        predicate = tokens[index]
        if predicate in _ENGLISH_VERBS:
            return True
        if predicate not in _ENGLISH_AUXILIARIES:
            continue

        complement = tokens[index + 1 : index + 5]
        if any(
            item in _ENGLISH_ADJECTIVES | _ENGLISH_NOUNS
            for item in complement
        ):
            return True
        if (
            len(complement) >= 2
            and complement[0] in _ENGLISH_PREPOSITIONS
            and any(item in _ENGLISH_NOUNS for item in complement[1:])
        ):
            return True
    return False


def detect_english(text: str) -> LanguageDetectionResult:
    """Detect conservative English evidence without classifying intent.

    English is reported only when a reviewed-style contextual pattern is
    present. Latin letters, isolated words, names, and Romanized Telugu
    indicators are insufficient. This narrow prototype may return
    ``unknown`` for valid English outside its evidence vocabulary.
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

    if other_letters:
        return _result(
            ExplanationCode.UNSUPPORTED_SCRIPT,
            script_evidence,
            uncertainty_reason="unsupported_script",
        )

    if telugu_letters:
        return _result(
            ExplanationCode.AMBIGUOUS_LANGUAGE_EVIDENCE,
            script_evidence,
            uncertainty_reason="telugu_script_present",
        )

    sentences = tuple(
        tuple(_ENGLISH_TOKEN_PATTERN.findall(sentence.casefold()))
        for sentence in re.split(r"[.!?;:\n]+", analysis_text)
    )
    tokens = tuple(token for sentence in sentences for token in sentence)
    token_set = set(tokens)
    if token_set.intersection(_ROMANIZED_TELUGU_INDICATORS):
        return _result(
            ExplanationCode.AMBIGUOUS_LANGUAGE_EVIDENCE,
            script_evidence,
            uncertainty_reason="telugu_transliteration_overlap",
        )

    romanized_result = detect_romanized_telugu(text)
    if romanized_result.language_code is LanguageCode.ROMANIZED_TELUGU:
        return _result(
            ExplanationCode.AMBIGUOUS_LANGUAGE_EVIDENCE,
            script_evidence,
            uncertainty_reason="romanized_telugu_evidence",
        )

    if not any(_has_english_context(sentence) for sentence in sentences):
        return _result(
            ExplanationCode.INSUFFICIENT_ENGLISH_EVIDENCE,
            script_evidence,
            uncertainty_reason="insufficient_english_context",
        )

    return LanguageDetectionResult(
        language_code=LanguageCode.ENGLISH,
        detection_status=DetectionStatus.DETECTED,
        explanation_code=ExplanationCode.ENGLISH_CONTEXT_DETECTED,
        script_evidence=script_evidence,
        uncertainty_reason=None,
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

    The detector requires at least three distinct alphabetic tokens,
    indicators from at least two distinct Telugu-specific lexical groups,
    and at least one action, state, or preference indicator. URLs are excluded
    before analysis, and any Telugu-block or non-ASCII letter prevents a
    ``romanized_te`` result. The small vocabulary does not cover every
    spelling or dialect; uncertain and unsupported text returns ``unknown``.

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
    has_predicate_evidence = bool(
        token_set.intersection(_ROMANIZED_TELUGU_PREDICATE_INDICATORS)
    )
    if (
        len(token_set) < _MIN_ROMANIZED_TELUGU_TOKENS
        or indicator_group_count < 2
        or not has_predicate_evidence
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


def detect_telugu_english_mixed(text: str) -> LanguageDetectionResult:
    """Detect conservative Telugu-English language mixing as ``te_en``.

    Telugu-script input requires at least the existing minimum Telugu letters
    and at least two distinct words from a small English evidence vocabulary.
    Latin-only input must first pass :func:`detect_romanized_telugu` unchanged,
    then also contain at least two distinct English evidence words. URLs are
    excluded and only alphabetic tokens count. Pure Telugu, pure Romanized
    Telugu, English-only, unsupported, or ambiguous input returns ``unknown``.

    This deterministic lexical rule is not a full language classifier; the
    finite English vocabulary can miss valid mixtures and may accept some
    borrowed or contextually ambiguous words. Input text is never returned,
    logged, or stored.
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

    tokens = set(
        _ROMANIZED_TELUGU_TOKEN_PATTERN.findall(analysis_text.casefold())
    )
    english_evidence = tokens.intersection(_ENGLISH_MIXED_LANGUAGE_WORDS)
    has_english_evidence = (
        len(english_evidence) >= _MIN_ENGLISH_EVIDENCE_TOKENS
    )

    has_telugu_script_evidence = (
        telugu_letters >= MIN_TELUGU_LETTERS
        and latin_letters > 0
        and other_letters == 0
    )
    if has_telugu_script_evidence and has_english_evidence:
        return LanguageDetectionResult(
            language_code=LanguageCode.TELUGU_ENGLISH_MIXED,
            detection_status=DetectionStatus.DETECTED,
            explanation_code=ExplanationCode.MIXED_LANGUAGE_DETECTED,
            script_evidence=script_evidence,
            uncertainty_reason=None,
        )

    if has_telugu_script_evidence:
        return _result(
            ExplanationCode.INSUFFICIENT_MIXED_LANGUAGE_EVIDENCE,
            script_evidence,
            uncertainty_reason="missing_independent_english_evidence",
        )

    if not telugu_letters and latin_letters and not other_letters:
        romanized_result = detect_romanized_telugu(text)
        if (
            romanized_result.language_code is LanguageCode.ROMANIZED_TELUGU
            and has_english_evidence
        ):
            return LanguageDetectionResult(
                language_code=LanguageCode.TELUGU_ENGLISH_MIXED,
                detection_status=DetectionStatus.DETECTED,
                explanation_code=ExplanationCode.MIXED_LANGUAGE_DETECTED,
                script_evidence=script_evidence,
                uncertainty_reason=None,
            )
        if romanized_result.language_code is LanguageCode.ROMANIZED_TELUGU:
            return _result(
                ExplanationCode.INSUFFICIENT_MIXED_LANGUAGE_EVIDENCE,
                script_evidence,
                uncertainty_reason="missing_independent_english_evidence",
            )
        return romanized_result

    if telugu_letters or other_letters:
        telugu_result = detect_telugu_script(text)
        if telugu_result.language_code is LanguageCode.TELUGU_SCRIPT:
            return _result(
                ExplanationCode.INSUFFICIENT_MIXED_LANGUAGE_EVIDENCE,
                script_evidence,
                uncertainty_reason="missing_independent_english_evidence",
            )
        return telugu_result

    return _result(
        ExplanationCode.INSUFFICIENT_MIXED_LANGUAGE_EVIDENCE,
        script_evidence,
        uncertainty_reason="insufficient_independent_language_evidence",
    )
