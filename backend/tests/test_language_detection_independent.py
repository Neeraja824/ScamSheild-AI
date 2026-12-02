import ast
import builtins
import socket
import unicodedata
from pathlib import Path

import pytest

from ml.language_detection import (
    DetectionStatus,
    ExplanationCode,
    LanguageCode,
    detect_english,
    detect_romanized_telugu,
    detect_telugu_english_mixed,
    detect_telugu_script,
)

TELUGU_GREETING = "\u0c28\u0c2e\u0c38\u0c4d\u0c24\u0c47"
HINDI_GREETING = "\u0928\u092e\u0938\u094d\u0924\u0947"
DETECTORS = (
    detect_telugu_script,
    detect_romanized_telugu,
    detect_telugu_english_mixed,
)


@pytest.mark.parametrize(
    ("detector", "text", "language", "explanation", "uncertainty"),
    [
        (
            detect_telugu_script,
            TELUGU_GREETING,
            LanguageCode.TELUGU_SCRIPT,
            ExplanationCode.TELUGU_SCRIPT_DETECTED,
            None,
        ),
        (
            detect_telugu_script,
            TELUGU_GREETING + " 2084,!?",
            LanguageCode.TELUGU_SCRIPT,
            ExplanationCode.TELUGU_SCRIPT_DETECTED,
            None,
        ),
        (
            detect_telugu_script,
            "\u0c28",
            LanguageCode.UNKNOWN,
            ExplanationCode.INSUFFICIENT_TELUGU_EVIDENCE,
            "insufficient_telugu_letters",
        ),
        (
            detect_telugu_script,
            TELUGU_GREETING + " music",
            LanguageCode.UNKNOWN,
            ExplanationCode.MIXED_SCRIPT,
            "mixed_or_unsupported_script",
        ),
        (
            detect_romanized_telugu,
            "naaku music chala ishtam",
            LanguageCode.ROMANIZED_TELUGU,
            ExplanationCode.ROMANIZED_TELUGU_DETECTED,
            None,
        ),
        (
            detect_romanized_telugu,
            "nenu ekkada velthunnanu",
            LanguageCode.ROMANIZED_TELUGU,
            ExplanationCode.ROMANIZED_TELUGU_DETECTED,
            None,
        ),
        (
            detect_romanized_telugu,
            "naaku chala ishtam",
            LanguageCode.ROMANIZED_TELUGU,
            ExplanationCode.ROMANIZED_TELUGU_DETECTED,
            None,
        ),
        (
            detect_romanized_telugu,
            "nenu class ki velthunnanu",
            LanguageCode.ROMANIZED_TELUGU,
            ExplanationCode.ROMANIZED_TELUGU_DETECTED,
            None,
        ),
        (
            detect_romanized_telugu,
            "meeru",
            LanguageCode.UNKNOWN,
            ExplanationCode.INSUFFICIENT_ROMANIZED_TELUGU_EVIDENCE,
            "insufficient_or_ambiguous_latin_evidence",
        ),
        (
            detect_romanized_telugu,
            "you are in class today",
            LanguageCode.UNKNOWN,
            ExplanationCode.INSUFFICIENT_ROMANIZED_TELUGU_EVIDENCE,
            "insufficient_or_ambiguous_latin_evidence",
        ),
        (
            detect_romanized_telugu,
            "ela hello friend",
            LanguageCode.UNKNOWN,
            ExplanationCode.INSUFFICIENT_ROMANIZED_TELUGU_EVIDENCE,
            "insufficient_or_ambiguous_latin_evidence",
        ),
        (
            detect_telugu_english_mixed,
            TELUGU_GREETING + " meeting today",
            LanguageCode.TELUGU_ENGLISH_MIXED,
            ExplanationCode.MIXED_LANGUAGE_DETECTED,
            None,
        ),
        (
            detect_telugu_english_mixed,
            "naaku music chala ishtam, book today!",
            LanguageCode.TELUGU_ENGLISH_MIXED,
            ExplanationCode.MIXED_LANGUAGE_DETECTED,
            None,
        ),
        (
            detect_telugu_english_mixed,
            TELUGU_GREETING + " meeting 2084, today!",
            LanguageCode.TELUGU_ENGLISH_MIXED,
            ExplanationCode.MIXED_LANGUAGE_DETECTED,
            None,
        ),
        (
            detect_telugu_english_mixed,
            TELUGU_GREETING + " meeting",
            LanguageCode.UNKNOWN,
            ExplanationCode.INSUFFICIENT_MIXED_LANGUAGE_EVIDENCE,
            "missing_independent_english_evidence",
        ),
        (
            detect_telugu_english_mixed,
            "naaku music chala ishtam",
            LanguageCode.UNKNOWN,
            ExplanationCode.INSUFFICIENT_MIXED_LANGUAGE_EVIDENCE,
            "missing_independent_english_evidence",
        ),
        (
            detect_telugu_english_mixed,
            TELUGU_GREETING[:1] + " music today",
            LanguageCode.UNKNOWN,
            ExplanationCode.MIXED_SCRIPT,
            "mixed_or_unsupported_script",
        ),
        (
            detect_telugu_english_mixed,
            "The class is open today.",
            LanguageCode.UNKNOWN,
            ExplanationCode.INSUFFICIENT_ROMANIZED_TELUGU_EVIDENCE,
            "insufficient_or_ambiguous_latin_evidence",
        ),
        (
            detect_telugu_script,
            HINDI_GREETING,
            LanguageCode.UNKNOWN,
            ExplanationCode.UNSUPPORTED_SCRIPT,
            "unsupported_script",
        ),
        (
            detect_telugu_english_mixed,
            TELUGU_GREETING + " meeting today " + HINDI_GREETING,
            LanguageCode.UNKNOWN,
            ExplanationCode.MIXED_SCRIPT,
            "mixed_or_unsupported_script",
        ),
        (
            detect_telugu_script,
            "70419",
            LanguageCode.UNKNOWN,
            ExplanationCode.NON_LINGUISTIC_ONLY,
            "no_linguistic_letters",
        ),
        (
            detect_romanized_telugu,
            "https://example.org/item",
            LanguageCode.UNKNOWN,
            ExplanationCode.NON_LINGUISTIC_ONLY,
            "no_linguistic_letters",
        ),
        (
            detect_telugu_english_mixed,
            "\U0001f642\U0001f680",
            LanguageCode.UNKNOWN,
            ExplanationCode.NON_LINGUISTIC_ONLY,
            "no_linguistic_letters",
        ),
        (
            detect_telugu_english_mixed,
            "...!? ",
            LanguageCode.UNKNOWN,
            ExplanationCode.NON_LINGUISTIC_ONLY,
            "no_linguistic_letters",
        ),
        (
            detect_romanized_telugu,
            "",
            LanguageCode.UNKNOWN,
            ExplanationCode.EMPTY_INPUT,
            "empty_or_whitespace_only",
        ),
        (
            detect_telugu_english_mixed,
            "\t  \r\n",
            LanguageCode.UNKNOWN,
            ExplanationCode.EMPTY_INPUT,
            "empty_or_whitespace_only",
        ),
        (
            detect_telugu_english_mixed,
            "to",
            LanguageCode.UNKNOWN,
            ExplanationCode.INSUFFICIENT_ROMANIZED_TELUGU_EVIDENCE,
            "insufficient_or_ambiguous_latin_evidence",
        ),
        (
            detect_telugu_script,
            "Hello, friends. We read books.",
            LanguageCode.UNKNOWN,
            ExplanationCode.NO_TELUGU_SCRIPT,
            "no_telugu_script_letters",
        ),
    ],
)
def test_independent_behavior_matrix(
    detector,
    text: str,
    language: LanguageCode,
    explanation: ExplanationCode,
    uncertainty: str | None,
) -> None:
    result = detector(text)

    assert result.language_code is language
    expected_status = (
        DetectionStatus.UNKNOWN
        if language is LanguageCode.UNKNOWN
        else DetectionStatus.DETECTED
    )
    assert result.detection_status is expected_status
    assert result.explanation_code is explanation
    assert result.uncertainty_reason == uncertainty


def test_telugu_canonical_normalization_is_equivalent_and_non_mutating() -> None:
    decomposed = "\u0c28\u0c46\u0c56\u0c28"
    normalized = unicodedata.normalize("NFC", decomposed)

    assert normalized != decomposed
    original = decomposed
    decomposed_result = detect_telugu_script(decomposed)
    normalized_result = detect_telugu_script(normalized)

    assert decomposed == original
    assert decomposed_result == normalized_result
    assert decomposed_result.language_code is LanguageCode.TELUGU_SCRIPT


@pytest.mark.parametrize(
    "detector",
    [detect_romanized_telugu, detect_telugu_english_mixed],
)
def test_english_sentence_with_indicator_like_names_remains_unknown(
    detector,
) -> None:
    result = detector("Nenu and Ela are in class today.")

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.detection_status is DetectionStatus.UNKNOWN


@pytest.mark.parametrize(
    "text",
    [
        "Nenu invites Ela to a music class.",
        "Ela and Nenu read the book today.",
    ],
)
def test_related_english_name_overlaps_remain_unknown(text: str) -> None:
    for detector in (detect_romanized_telugu, detect_telugu_english_mixed):
        result = detector(text)
        assert result.language_code is LanguageCode.UNKNOWN
        assert result.detection_status is DetectionStatus.UNKNOWN


def test_predicate_evidence_preserves_neutral_romanized_detection() -> None:
    result = detect_romanized_telugu("nenu ela velthunnanu")

    assert result.language_code is LanguageCode.ROMANIZED_TELUGU
    assert result.explanation_code is ExplanationCode.ROMANIZED_TELUGU_DETECTED


def test_predicate_evidence_preserves_neutral_telugu_english_mixing() -> None:
    result = detect_telugu_english_mixed(
        "nenu ela velthunnanu book today"
    )

    assert result.language_code is LanguageCode.TELUGU_ENGLISH_MIXED
    assert result.explanation_code is ExplanationCode.MIXED_LANGUAGE_DETECTED


def test_two_non_predicate_groups_are_still_insufficient() -> None:
    result = detect_romanized_telugu("nenu ela friend")

    assert result.language_code is LanguageCode.UNKNOWN
    assert (
        result.explanation_code
        is ExplanationCode.INSUFFICIENT_ROMANIZED_TELUGU_EVIDENCE
    )


@pytest.mark.parametrize("detector", DETECTORS)
@pytest.mark.parametrize("value", [None, 70419, (), b"neutral"])
def test_all_public_detectors_reject_non_string_values(detector, value) -> None:
    with pytest.raises(TypeError, match="text must be a string") as exc_info:
        detector(value)

    assert repr(value) not in str(exc_info.value)


@pytest.mark.parametrize(
    ("detector", "text"),
    [
        (detect_telugu_script, TELUGU_GREETING + " 2084"),
        (detect_romanized_telugu, "naaku music chala ishtam"),
        (
            detect_telugu_english_mixed,
            "naaku music chala ishtam, book today!",
        ),
    ],
)
def test_results_are_repeatable_private_and_do_not_mutate_input(
    detector, text: str
) -> None:
    original = text
    first = detector(text)
    second = detector(text)

    assert first == second
    assert text == original
    assert text not in repr(first)
    assert first.explanation_code.value not in text
    assert first.uncertainty_reason is None or text not in first.uncertainty_reason


def test_detector_calls_have_no_console_output_or_network_or_file_access(
    monkeypatch, capsys
) -> None:
    def blocked(*args, **kwargs):
        raise AssertionError("unexpected external side effect")

    monkeypatch.setattr(socket.socket, "connect", blocked)
    monkeypatch.setattr(builtins, "open", blocked)

    detect_telugu_script(TELUGU_GREETING)
    detect_romanized_telugu("naaku music chala ishtam")
    detect_telugu_english_mixed(TELUGU_GREETING + " meeting today")

    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_detector_imports_only_standard_library_modules() -> None:
    source_path = Path(detect_telugu_script.__code__.co_filename)
    tree = ast.parse(source_path.read_text(encoding="utf-8"))
    imported_modules = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported_modules.update(
                alias.name.split(".", 1)[0] for alias in node.names
            )
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported_modules.add(node.module.split(".", 1)[0])

    assert imported_modules.issubset(
        {"__future__", "re", "unicodedata", "dataclasses", "enum"}
    )
    forbidden_modules = {
        "joblib",
        "sklearn",
        "ml",
        "datasets",
        "requests",
        "urllib",
        "httpx",
    }
    assert not imported_modules.intersection(forbidden_modules)


@pytest.mark.parametrize(
    "text",
    [
        "Our teacher reads a book by the window.",
        "The student walks through the garden after class.",
        "I will visit a museum after lunch.",
        "Are they ready for the lesson today?",
        "The timetable for 2030 is available at https://example.org/calendar.",
        "The garden looks peaceful after rain 2026! https://example.org 🙂",
    ],
)
def test_independent_contextual_english_examples_are_detected(
    text: str,
) -> None:
    result = detect_english(text)

    assert result.language_code is LanguageCode.ENGLISH
    assert result.detection_status is DetectionStatus.DETECTED
    assert result.explanation_code is ExplanationCode.ENGLISH_CONTEXT_DETECTED
    assert result.script_evidence == ("latin",)
    assert result.uncertainty_reason is None


@pytest.mark.parametrize(
    "text",
    [
        "Nenu and Ela are in class today.",
        "Nenu invites Ela to a music class.",
        "Ela and Nenu read the book today.",
        "nenu college ki velthunnanu",
        "nenu ela velthunnanu",
        "nenu class ki velthunnanu today",
    ],
)
def test_independent_telugu_overlaps_never_become_english(
    text: str,
) -> None:
    result = detect_english(text)

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.detection_status is DetectionStatus.UNKNOWN
    assert result.explanation_code is ExplanationCode.AMBIGUOUS_LANGUAGE_EVIDENCE
    assert result.uncertainty_reason == "telugu_transliteration_overlap"


@pytest.mark.parametrize(
    "text",
    [
        "good",
        "The class today.",
        "The bird is.",
        "you are",
        "https://example.org",
        "42 🙂",
    ],
)
def test_independent_short_or_nonlinguistic_english_inputs_abstain(
    text: str,
) -> None:
    result = detect_english(text)

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.detection_status is DetectionStatus.UNKNOWN


def test_english_detector_is_repeatable_and_keeps_reason_text_free() -> None:
    text = "Our teacher reads a book by the window."

    first = detect_english(text)
    second = detect_english(text)

    assert first == second
    assert text not in repr(first)
    assert first.explanation_code is ExplanationCode.ENGLISH_CONTEXT_DETECTED


def test_english_detector_rejects_non_string_values_without_echoing_them() -> None:
    for value in (None, 42, [], {}, b"neutral"):
        with pytest.raises(TypeError, match="text must be a string") as exc_info:
            detect_english(value)  # type: ignore[arg-type]
        assert repr(value) not in str(exc_info.value)


@pytest.mark.parametrize(
    "text",
    [
        "We read.",
        "Please pass the salt.",
        "I can't find my keys.",
        "I can’t find my keys.",
        "Children are playing outside.",
        "It's a beautiful evening.",
        "The blue bicycle rolled downhill.",
        "Mira reads a novel every night.",
        "The visitors admired a mural.",
        "A curious violinist performed outdoors.",
        "Those hikers rested beside a lake.",
        "The silent chair sings at noon.",
        "I will be ready by noon.",
        "We are reading.",
    ],
)
def test_independent_english_structure_and_lexical_generalization(
    text: str,
) -> None:
    result = detect_english(text)

    assert result.language_code is LanguageCode.ENGLISH
    assert result.detection_status is DetectionStatus.DETECTED
    assert result.explanation_code is ExplanationCode.ENGLISH_CONTEXT_DETECTED
    assert result.script_evidence == ("latin",)
    assert result.uncertainty_reason is None


@pytest.mark.parametrize(
    "text",
    [
        "The bird open is.",
        "I will the garden walk.",
        "The bird is open is.",
        "The student are playing outside.",
        "Please pass the.",
    ],
)
def test_independent_malformed_english_evidence_abstains(text: str) -> None:
    result = detect_english(text)

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.detection_status is DetectionStatus.UNKNOWN
    assert result.explanation_code is ExplanationCode.INSUFFICIENT_ENGLISH_EVIDENCE
    assert result.uncertainty_reason == "insufficient_english_context"


def test_overlapping_name_is_english_only_with_clear_lexical_predicate() -> None:
    english_name = detect_english("Ela walks to school.")
    ambiguous_name = detect_english("Ela is ready.")
    strong_telugu_overlap = detect_english("Nenu is ready.")

    assert english_name.language_code is LanguageCode.ENGLISH
    assert ambiguous_name.language_code is LanguageCode.UNKNOWN
    assert (
        ambiguous_name.explanation_code
        is ExplanationCode.AMBIGUOUS_LANGUAGE_EVIDENCE
    )
    assert strong_telugu_overlap.language_code is LanguageCode.UNKNOWN
    assert detect_romanized_telugu("nenu ela velthunnanu").language_code is (
        LanguageCode.ROMANIZED_TELUGU
    )
    assert (
        detect_telugu_english_mixed("nenu class ki velthunnanu today").language_code
        is LanguageCode.TELUGU_ENGLISH_MIXED
    )


def test_telugu_unicode_and_english_mixing_remain_separate_from_english() -> None:
    telugu_text = "\u0c28\u0c2e\u0c38\u0c4d\u0c24\u0c47"
    english = detect_english(telugu_text + " meeting today")
    mixed = detect_telugu_english_mixed(telugu_text + " meeting today")

    assert english.language_code is LanguageCode.UNKNOWN
    assert english.uncertainty_reason == "telugu_script_present"
    assert mixed.language_code is LanguageCode.TELUGU_ENGLISH_MIXED
