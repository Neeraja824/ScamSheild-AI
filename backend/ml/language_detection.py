"""Conservative English, Telugu, Romanized Telugu, and mixed-language evidence.

The experimental English helper uses local contextual evidence. Telugu-script
detection counts script letters, Romanized Telugu uses a narrow reviewed
vocabulary, and mixed detection requires independent evidence for both
languages. None of these functions assesses message intent or scam-related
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
_ENGLISH_NUMBER_MODIFIER_PATTERN = re.compile(
    r"(?i)\b(?:at|by|for|from|in|on|until)\s+\d+(?:[.,:/-]\d+)*\b"
)
_ROMANIZED_TELUGU_TOKEN_PATTERN = re.compile(r"[a-z]+")
_ENGLISH_TOKEN_PATTERN = re.compile(
    r"[^\W\d_]+(?:['’][^\W\d_]+)?",
    re.UNICODE,
)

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
    """Whether sufficient evidence was found for a supported code."""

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
    """Structured language-evidence result; it is not a full classifier."""

    language_code: LanguageCode
    detection_status: DetectionStatus
    explanation_code: ExplanationCode
    script_evidence: tuple[str, ...]
    uncertainty_reason: str | None


_ROMANIZED_TELUGU_INDICATORS = frozenset().union(
    *_ROMANIZED_TELUGU_INDICATOR_GROUPS
)
_STRONG_ROMANIZED_TELUGU_INDICATORS = (
    _ROMANIZED_TELUGU_INDICATORS - frozenset({"ela"})
)
_ENGLISH_SUBJECT_PRONOUNS = frozenset(
    {"i", "you", "he", "she", "it", "we", "they"}
)
_ENGLISH_OBJECT_PRONOUNS = frozenset({"me", "him", "her", "us", "them"})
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
        "may",
        "might",
        "must",
        "shall",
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
        "blue",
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
        "children",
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
_ENGLISH_VERB_BASES = frozenset(
    {
        "arrive",
        "close",
        "find",
        "finish",
        "help",
        "look",
        "open",
        "pass",
        "play",
        "read",
        "roll",
        "sing",
        "start",
        "visit",
        "walk",
        "wait",
    }
)
_ENGLISH_IRREGULAR_PAST = frozenset({"read", "sang", "found"})
_ENGLISH_IRREGULAR_PARTICIPLES = frozenset({"read", "found", "been", "being"})
_ENGLISH_IRREGULAR_PLURAL_NOUNS = frozenset(
    {"children", "people", "men", "women"}
)
_ENGLISH_CONNECTORS = frozenset({"and", "or", "but", "because", "so"})
_ENGLISH_NEGATIONS = frozenset({"not"})
_ENGLISH_CONTRACTIONS = {
    "can't": ("can", "not"),
    "cannot": ("can", "not"),
    "couldn't": ("could", "not"),
    "didn't": ("did", "not"),
    "doesn't": ("does", "not"),
    "don't": ("do", "not"),
    "hadn't": ("had", "not"),
    "hasn't": ("has", "not"),
    "haven't": ("have", "not"),
    "isn't": ("is", "not"),
    "mightn't": ("might", "not"),
    "mustn't": ("must", "not"),
    "shan't": ("shall", "not"),
    "shouldn't": ("should", "not"),
    "wasn't": ("was", "not"),
    "weren't": ("were", "not"),
    "won't": ("will", "not"),
    "wouldn't": ("would", "not"),
    "i'm": ("i", "am"),
    "you're": ("you", "are"),
    "he's": ("he", "is"),
    "she's": ("she", "is"),
    "it's": ("it", "is"),
    "we're": ("we", "are"),
    "they're": ("they", "are"),
    "i've": ("i", "have"),
    "you've": ("you", "have"),
    "we've": ("we", "have"),
    "they've": ("they", "have"),
    "i'll": ("i", "will"),
    "you'll": ("you", "will"),
    "he'll": ("he", "will"),
    "she'll": ("she", "will"),
    "it'll": ("it", "will"),
    "we'll": ("we", "will"),
    "they'll": ("they", "will"),
    "that's": ("that", "is"),
    "there's": ("there", "is"),
}
_ENGLISH_BE_AUXILIARIES = frozenset(
    {"am", "are", "be", "been", "being", "is", "was", "were"}
)
_ENGLISH_MODAL_AUXILIARIES = frozenset(
    {
        "can",
        "could",
        "may",
        "might",
        "must",
        "shall",
        "should",
        "will",
        "would",
    }
)
_ENGLISH_DO_AUXILIARIES = frozenset({"did", "do", "does"})
_ENGLISH_HAVE_AUXILIARIES = frozenset({"had", "has", "have"})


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


def _english_verb_forms(token: str) -> frozenset[str]:
    forms: set[str] = set()
    if token in _ENGLISH_VERB_BASES:
        forms.add("base")
    if token in _ENGLISH_IRREGULAR_PAST:
        forms.add("past")
    if token in _ENGLISH_IRREGULAR_PARTICIPLES:
        forms.add("participle")

    for base in _ENGLISH_VERB_BASES:
        if token == _english_third_person_form(base):
            forms.add("third_person")
        if token == _english_regular_past_form(base):
            forms.add("past")
        if token == _english_present_participle_form(base):
            forms.add("participle")

    if (
        token.endswith("ed")
        and len(token) > 4
        and any(character in "aeiou" for character in token[:-2])
    ):
        forms.add("past")
    if (
        token.endswith("ing")
        and len(token) >= 6
        and any(character in "aeiou" for character in token[:-3])
    ):
        forms.add("participle")
    return frozenset(forms)


def _english_third_person_form(base: str) -> str:
    if base.endswith("y") and len(base) > 1 and base[-2] not in "aeiou":
        return base[:-1] + "ies"
    if base.endswith(("s", "sh", "ch", "x", "z", "o")):
        return base + "es"
    return base + "s"


def _english_regular_past_form(base: str) -> str:
    if base.endswith("e"):
        return base + "d"
    if base.endswith("y") and len(base) > 1 and base[-2] not in "aeiou":
        return base[:-1] + "ied"
    return base + "ed"


def _english_present_participle_form(base: str) -> str:
    if base.endswith("ie"):
        return base[:-2] + "ying"
    if base.endswith("e") and not base.endswith("ee"):
        return base[:-1] + "ing"
    return base + "ing"


def _expand_english_contractions(tokens: tuple[str, ...]) -> tuple[str, ...]:
    expanded: list[str] = []
    for token in tokens:
        normalized = token.casefold().replace("’", "'")
        expanded.extend(_ENGLISH_CONTRACTIONS.get(normalized, (normalized,)))
    return tuple(expanded)


def _subject_agreement(subject: str) -> str:
    if subject == "i":
        return "first_singular"
    if subject == "you":
        return "second_person"
    if (
        subject in {"we", "they"}
        or subject in _ENGLISH_IRREGULAR_PLURAL_NOUNS
    ):
        return "plural"
    if subject.endswith("s") and not subject.endswith(("ss", "us", "is")):
        return "plural"
    return "third_singular"


def _is_possible_noun_head(token: str) -> bool:
    if token in _ENGLISH_NOUNS or token in _ENGLISH_IRREGULAR_PLURAL_NOUNS:
        return True
    excluded = (
        _ENGLISH_DETERMINERS
        | _ENGLISH_SUBJECT_PRONOUNS
        | _ENGLISH_OBJECT_PRONOUNS
        | _ENGLISH_PREPOSITIONS
        | _ENGLISH_AUXILIARIES
        | _ENGLISH_ADJECTIVES
        | _ENGLISH_CONNECTORS
        | _ENGLISH_NEGATIONS
        | _ENGLISH_VERB_BASES
        | frozenset({"please", "very"})
    )
    return len(token) > 1 and token not in excluded and not _english_verb_forms(token)


def _noun_head_candidates(
    tokens: tuple[str, ...],
    start: int,
) -> tuple[int, ...]:
    candidates: list[int] = []
    for index in range(start, min(start + 5, len(tokens))):
        token = tokens[index]
        if token in _ENGLISH_CONNECTORS or token in _ENGLISH_PREPOSITIONS:
            break
        if token in _ENGLISH_ADJECTIVES or token in _ENGLISH_DETERMINERS:
            continue
        if _is_possible_noun_head(token):
            candidates.append(index)
    return tuple(candidates)


def _noun_phrase_end(tokens: tuple[str, ...], start: int) -> int | None:
    if start >= len(tokens):
        return None
    if tokens[start] in _ENGLISH_OBJECT_PRONOUNS:
        return start + 1
    if tokens[start] in _ENGLISH_DETERMINERS:
        candidates = _noun_head_candidates(tokens, start + 1)
        return candidates[0] + 1 if candidates else None
    if _is_possible_noun_head(tokens[start]):
        return start + 1
    return None


def _has_complete_determiner_phrases(
    tokens: tuple[str, ...],
    start: int,
) -> bool:
    return all(
        _noun_phrase_end(tokens, index) is not None
        for index in range(start, len(tokens))
        if tokens[index] in _ENGLISH_DETERMINERS
    )


def _has_no_extra_predicate(tokens: tuple[str, ...], start: int) -> bool:
    for token in tokens[start:]:
        if token in _ENGLISH_AUXILIARIES:
            return False
        if _english_verb_forms(token).intersection({"past", "third_person"}):
            return False
    return _has_complete_determiner_phrases(tokens, start)


def _auxiliary_agrees(auxiliary: str, agreement: str) -> bool:
    if auxiliary == "am":
        return agreement == "first_singular"
    if auxiliary in {"is", "has", "does"}:
        return agreement == "third_singular"
    if auxiliary in {"are", "were"}:
        return agreement in {"second_person", "plural"}
    if auxiliary == "was":
        return agreement in {"first_singular", "third_singular"}
    if auxiliary in {"have", "do"}:
        return agreement != "third_singular"
    if auxiliary in {"be", "been", "being"}:
        return False
    return True


def _english_complement_end(
    tokens: tuple[str, ...],
    start: int,
) -> int | None:
    if start >= len(tokens):
        return None
    token = tokens[start]
    if token in _ENGLISH_ADJECTIVES:
        return start + 1
    if "participle" in _english_verb_forms(token):
        return start + 1
    if token in _ENGLISH_PREPOSITIONS:
        return _noun_phrase_end(tokens, start + 1)
    return _noun_phrase_end(tokens, start)


def _has_auxiliary_predicate(
    tokens: tuple[str, ...],
    auxiliary_index: int,
    complement_index: int,
    agreement: str,
    require_content_verb: bool,
) -> bool:
    auxiliary = tokens[auxiliary_index]
    if not _auxiliary_agrees(auxiliary, agreement):
        return False
    if (
        complement_index < len(tokens)
        and tokens[complement_index] in _ENGLISH_NEGATIONS
    ):
        complement_index += 1
    if complement_index >= len(tokens):
        return False

    if auxiliary in _ENGLISH_BE_AUXILIARIES:
        complement = tokens[complement_index]
        has_content_verb = "participle" in _english_verb_forms(complement)
        if require_content_verb and not has_content_verb:
            return False
        complement_end = _english_complement_end(tokens, complement_index)
        return (
            complement_end is not None
            and _has_no_extra_predicate(tokens, complement_end)
        )

    following = tokens[complement_index]
    following_forms = _english_verb_forms(following)
    if auxiliary in _ENGLISH_MODAL_AUXILIARIES:
        if following == "be":
            complement_end = _english_complement_end(tokens, complement_index + 1)
            has_content_verb = (
                complement_index + 1 < len(tokens)
                and "participle"
                in _english_verb_forms(tokens[complement_index + 1])
            )
            return (
                complement_end is not None
                and (not require_content_verb or has_content_verb)
                and _has_no_extra_predicate(tokens, complement_end)
            )
        return (
            "base" in following_forms
            and _has_no_extra_predicate(tokens, complement_index + 1)
        )
    if auxiliary in _ENGLISH_DO_AUXILIARIES:
        return (
            "base" in following_forms
            and _has_no_extra_predicate(tokens, complement_index + 1)
        )
    if auxiliary in _ENGLISH_HAVE_AUXILIARIES:
        return (
            bool(following_forms.intersection({"past", "participle"}))
            and _has_no_extra_predicate(tokens, complement_index + 1)
        )
    return False


def _has_clause_predicate(
    tokens: tuple[str, ...],
    predicate_index: int,
    agreement: str,
    require_content_verb: bool,
) -> bool:
    if predicate_index >= len(tokens):
        return False
    predicate = tokens[predicate_index]
    if predicate in _ENGLISH_AUXILIARIES:
        return _has_auxiliary_predicate(
            tokens,
            predicate_index,
            predicate_index + 1,
            agreement,
            require_content_verb,
        )

    forms = _english_verb_forms(predicate)
    finite = "past" in forms or (
        "third_person" in forms
        if agreement == "third_singular"
        else "base" in forms
    )
    return finite and _has_no_extra_predicate(tokens, predicate_index + 1)


def _has_english_context(
    tokens: tuple[str, ...],
    initial_capitalized: bool = False,
    require_content_verb: bool = False,
) -> bool:
    if not tokens:
        return False

    if tokens[0] == "please":
        if len(tokens) < 2 or "base" not in _english_verb_forms(tokens[1]):
            return False
        return _has_no_extra_predicate(tokens, 2)

    if (
        tokens[0] in _ENGLISH_AUXILIARIES
        and len(tokens) > 1
        and tokens[1] in _ENGLISH_SUBJECT_PRONOUNS
    ):
        return _has_auxiliary_predicate(
            tokens,
            0,
            2,
            _subject_agreement(tokens[1]),
            require_content_verb,
        )

    if tokens[0] in _ENGLISH_SUBJECT_PRONOUNS:
        return _has_clause_predicate(
            tokens,
            1,
            _subject_agreement(tokens[0]),
            require_content_verb,
        )

    if tokens[0] in _ENGLISH_DETERMINERS:
        for head_index in _noun_head_candidates(tokens, 1):
            if _has_clause_predicate(
                tokens,
                head_index + 1,
                _subject_agreement(tokens[head_index]),
                require_content_verb,
            ):
                return True
        return False

    if _is_possible_noun_head(tokens[0]) and (
        tokens[0] in _ENGLISH_NOUNS
        or tokens[0] in _ENGLISH_IRREGULAR_PLURAL_NOUNS
        or _subject_agreement(tokens[0]) == "plural"
    ):
        if _has_clause_predicate(
            tokens,
            1,
            _subject_agreement(tokens[0]),
            require_content_verb,
        ):
            return True

    if (
        initial_capitalized
        and tokens[0] not in _ENGLISH_AUXILIARIES
        and tokens[0] not in _ENGLISH_PREPOSITIONS
        and tokens[0] not in _ENGLISH_CONNECTORS
        and _is_possible_noun_head(tokens[0])
    ):
        return _has_clause_predicate(
            tokens,
            1,
            "third_singular",
            require_content_verb,
        )

    return False


def detect_english(text: str) -> LanguageDetectionResult:
    """Detect conservative English evidence without classifying intent.

    English requires a bounded clause or request pattern, not merely Latin
    letters or isolated vocabulary. Strong Romanized Telugu indicators veto
    an English result; a soft transliteration overlap needs a content-verb
    pattern. These lightweight rules are not a full grammar and may abstain
    on valid English outside their coverage.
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
    analysis_text = _ENGLISH_NUMBER_MODIFIER_PATTERN.sub(" ", analysis_text)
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

    sentence_views = []
    for sentence in re.split(r"[.!?;:\n]+", analysis_text):
        raw_tokens = tuple(_ENGLISH_TOKEN_PATTERN.findall(sentence))
        tokens = _expand_english_contractions(raw_tokens)
        if tokens:
            sentence_views.append(
                (
                    tokens,
                    bool(raw_tokens and raw_tokens[0][:1].isupper()),
                )
            )
    romanized_tokens = frozenset(
        _ROMANIZED_TELUGU_TOKEN_PATTERN.findall(analysis_text.casefold())
    )
    if romanized_tokens.intersection(_STRONG_ROMANIZED_TELUGU_INDICATORS):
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

    soft_telugu_overlap = "ela" in romanized_tokens
    if not any(
        _has_english_context(
            sentence_tokens,
            initial_capitalized,
            require_content_verb=soft_telugu_overlap,
        )
        for sentence_tokens, initial_capitalized in sentence_views
    ):
        if soft_telugu_overlap:
            return _result(
                ExplanationCode.AMBIGUOUS_LANGUAGE_EVIDENCE,
                script_evidence,
                uncertainty_reason="telugu_transliteration_overlap",
            )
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
