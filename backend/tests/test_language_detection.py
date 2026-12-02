import unicodedata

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

TELUGU_TEXT = "\u0c24\u0c46\u0c32\u0c41\u0c17\u0c41"


def test_telugu_script_only_text_is_detected_as_script_evidence() -> None:
    result = detect_telugu_script(TELUGU_TEXT)

    assert result.language_code is LanguageCode.TELUGU_SCRIPT
    assert result.detection_status is DetectionStatus.DETECTED
    assert result.explanation_code is ExplanationCode.TELUGU_SCRIPT_DETECTED
    assert result.script_evidence == ("telugu",)
    assert result.uncertainty_reason is None


def test_english_only_text_is_not_classified_as_telugu() -> None:
    result = detect_telugu_script("Hello world")

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.detection_status is DetectionStatus.UNKNOWN
    assert result.explanation_code is ExplanationCode.NO_TELUGU_SCRIPT
    assert result.script_evidence == ("latin",)
    assert result.uncertainty_reason == "no_telugu_script_letters"


def test_telugu_and_english_mixed_scripts_return_unknown() -> None:
    result = detect_telugu_script(TELUGU_TEXT + " meeting")

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.detection_status is DetectionStatus.UNKNOWN
    assert result.explanation_code is ExplanationCode.MIXED_SCRIPT
    assert result.script_evidence == ("telugu", "latin")


@pytest.mark.parametrize("text", ["12345", "https://example.com", "www.example.com"])
def test_numbers_and_urls_only_have_no_script_evidence(text: str) -> None:
    result = detect_telugu_script(text)

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.explanation_code is ExplanationCode.NON_LINGUISTIC_ONLY
    assert result.script_evidence == ()


def test_emojis_only_have_no_script_evidence() -> None:
    result = detect_telugu_script("\U0001f600\U0001f642")

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.explanation_code is ExplanationCode.NON_LINGUISTIC_ONLY
    assert result.script_evidence == ()


def test_punctuation_only_has_no_script_evidence() -> None:
    result = detect_telugu_script("...!?")

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.explanation_code is ExplanationCode.NON_LINGUISTIC_ONLY
    assert result.script_evidence == ()


@pytest.mark.parametrize("text", ["", " ", "\t\r\n"])
def test_empty_and_whitespace_only_input_is_unknown(text: str) -> None:
    result = detect_telugu_script(text)

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.explanation_code is ExplanationCode.EMPTY_INPUT
    assert result.uncertainty_reason == "empty_or_whitespace_only"


def test_telugu_text_with_digits_and_punctuation_is_detected() -> None:
    result = detect_telugu_script(TELUGU_TEXT + " 123,!?")

    assert result.language_code is LanguageCode.TELUGU_SCRIPT
    assert result.script_evidence == ("telugu",)


def test_unsupported_script_returns_unknown() -> None:
    hindi_text = "\u0928\u092e\u0938\u094d\u0924\u0947"
    result = detect_telugu_script(hindi_text)

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.explanation_code is ExplanationCode.UNSUPPORTED_SCRIPT
    assert result.script_evidence == ("other",)
    assert result.uncertainty_reason == "unsupported_script"


def test_nfc_normalization_produces_equivalent_analysis_without_mutation() -> None:
    decomposed = "\u0c15\u0c15\u0c46\u0c56"
    normalized = unicodedata.normalize("NFC", decomposed)
    assert normalized != decomposed

    original = decomposed
    decomposed_result = detect_telugu_script(decomposed)
    normalized_result = detect_telugu_script(normalized)

    assert decomposed == original
    assert decomposed_result == normalized_result
    assert decomposed_result.language_code is LanguageCode.TELUGU_SCRIPT


@pytest.mark.parametrize("value", [None, 1, [], {}, b"text"])
def test_invalid_input_types_raise_safe_type_error(value: object) -> None:
    with pytest.raises(TypeError, match="text must be a string"):
        detect_telugu_script(value)  # type: ignore[arg-type]


def test_single_telugu_letter_is_insufficient() -> None:
    result = detect_telugu_script("\u0c15")

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.explanation_code is ExplanationCode.INSUFFICIENT_TELUGU_EVIDENCE
    assert result.uncertainty_reason == "insufficient_telugu_letters"


def test_repeated_calls_return_identical_privacy_safe_results() -> None:
    text = TELUGU_TEXT + " 123"

    first = detect_telugu_script(text)
    second = detect_telugu_script(text)

    assert first == second
    assert text not in repr(first)
    assert "123" not in repr(first)


@pytest.mark.parametrize(
    "text",
    [
        "meeru ela unnaru",
        "nenu college ki velthunnanu",
        "naaku telugu chala ishtam",
        "meeru ekkada unnaru",
    ],
)
def test_clear_romanized_telugu_phrases_are_detected(text: str) -> None:
    result = detect_romanized_telugu(text)

    assert result.language_code is LanguageCode.ROMANIZED_TELUGU
    assert result.detection_status is DetectionStatus.DETECTED
    assert result.explanation_code is ExplanationCode.ROMANIZED_TELUGU_DETECTED
    assert result.script_evidence == ("latin",)
    assert result.uncertainty_reason is None


@pytest.mark.parametrize(
    "text",
    [
        "naku chaala istam",
        "nenu college ki veltunnanu",
        "meeru ela unnaru",
    ],
)
def test_common_transliteration_spelling_variants_are_supported(text: str) -> None:
    assert (
        detect_romanized_telugu(text).language_code
        is LanguageCode.ROMANIZED_TELUGU
    )


@pytest.mark.parametrize(
    "text",
    [
        "you are going to the college today",
        "you are is the college help please",
        "please help me with the college",
    ],
)
def test_english_words_do_not_trigger_romanized_telugu(text: str) -> None:
    assert detect_romanized_telugu(text).language_code is LanguageCode.UNKNOWN


@pytest.mark.parametrize(
    "text",
    [
        "Nenu and Ela are in class today.",
        "Nenu invites Ela to a music class.",
        "Ela and Nenu read the book today.",
    ],
)
def test_english_name_overlaps_do_not_trigger_telugu_or_mixed(text: str) -> None:
    romanized_result = detect_romanized_telugu(text)
    mixed_result = detect_telugu_english_mixed(text)

    assert romanized_result.language_code is LanguageCode.UNKNOWN
    assert (
        romanized_result.explanation_code
        is ExplanationCode.INSUFFICIENT_ROMANIZED_TELUGU_EVIDENCE
    )
    assert mixed_result.language_code is LanguageCode.UNKNOWN


def test_romanized_detection_requires_independent_predicate_evidence() -> None:
    assert (
        detect_romanized_telugu("nenu ela friend").language_code
        is LanguageCode.UNKNOWN
    )
    assert (
        detect_romanized_telugu("nenu ela velthunnanu").language_code
        is LanguageCode.ROMANIZED_TELUGU
    )


@pytest.mark.parametrize(
    "text",
    ["ela", "meeru", "meeru ela", "meeru meeru ela", "meeru ela ela"],
)
def test_very_short_or_single_indicator_input_is_unknown(text: str) -> None:
    assert detect_romanized_telugu(text).language_code is LanguageCode.UNKNOWN


@pytest.mark.parametrize("text", ["12345", "...!?", "42 🙂"])
def test_numbers_and_punctuation_only_are_unknown(text: str) -> None:
    result = detect_romanized_telugu(text)

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.explanation_code is ExplanationCode.NON_LINGUISTIC_ONLY


@pytest.mark.parametrize(
    "text",
    [
        "https://example.com/nenu-ela-unnaru",
        "www.example.com/meeru/ekkada/unnaru",
        "😀🙂",
        "meeru ela unnaru 😀",
    ],
)
def test_urls_and_emojis_are_not_language_indicators(text: str) -> None:
    result = detect_romanized_telugu(text)

    if "meeru ela unnaru" in text:
        assert result.language_code is LanguageCode.ROMANIZED_TELUGU
    else:
        assert result.language_code is LanguageCode.UNKNOWN


@pytest.mark.parametrize("text", [TELUGU_TEXT, TELUGU_TEXT + " hello"])
def test_telugu_unicode_text_is_not_romanized_telugu(text: str) -> None:
    result = detect_romanized_telugu(text)

    assert result.language_code is LanguageCode.UNKNOWN
    assert "telugu" in result.script_evidence


def test_telugu_unicode_detection_from_phase_8_31_is_unchanged() -> None:
    result = detect_telugu_script(TELUGU_TEXT)

    assert result.language_code is LanguageCode.TELUGU_SCRIPT
    assert result.explanation_code is ExplanationCode.TELUGU_SCRIPT_DETECTED


@pytest.mark.parametrize(
    "text",
    [
        "you are",
        "college help please",
        "nenu please help",
    ],
)
def test_ambiguous_latin_text_remains_unknown(text: str) -> None:
    assert detect_romanized_telugu(text).language_code is LanguageCode.UNKNOWN


@pytest.mark.parametrize("text", ["", " ", "\t\r\n"])
def test_romanized_telugu_empty_input_is_unknown(text: str) -> None:
    result = detect_romanized_telugu(text)

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.explanation_code is ExplanationCode.EMPTY_INPUT


@pytest.mark.parametrize("value", [None, 1, [], {}, b"text"])
def test_romanized_telugu_invalid_input_types_raise_safe_type_error(
    value: object,
) -> None:
    with pytest.raises(TypeError, match="text must be a string"):
        detect_romanized_telugu(value)  # type: ignore[arg-type]


def test_romanized_telugu_results_are_repeatable_and_do_not_expose_text() -> None:
    text = "nenu college ki velthunnanu"

    first = detect_romanized_telugu(text)
    second = detect_romanized_telugu(text)

    assert first == second
    assert text not in repr(first)
    assert "velthunnanu" not in repr(first)


def test_telugu_unicode_and_english_words_are_detected_as_mixed() -> None:
    result = detect_telugu_english_mixed(TELUGU_TEXT + " meeting today")

    assert result.language_code is LanguageCode.TELUGU_ENGLISH_MIXED
    assert result.detection_status is DetectionStatus.DETECTED
    assert result.explanation_code is ExplanationCode.MIXED_LANGUAGE_DETECTED
    assert result.script_evidence == ("telugu", "latin")
    assert result.uncertainty_reason is None


def test_romanized_telugu_and_english_words_are_detected_as_mixed() -> None:
    result = detect_telugu_english_mixed(
        "nenu class ki velthunnanu today"
    )

    assert result.language_code is LanguageCode.TELUGU_ENGLISH_MIXED
    assert result.script_evidence == ("latin",)


def test_romanized_telugu_with_english_remains_mixed_after_stricter_evidence() -> None:
    result = detect_telugu_english_mixed(
        "nenu ela velthunnanu book today"
    )

    assert result.language_code is LanguageCode.TELUGU_ENGLISH_MIXED


@pytest.mark.parametrize(
    "text",
    [
        "This is a beautiful day at school today.",
        "The class has a good book.",
        "you are is the college help please",
    ],
)
def test_english_only_sentences_are_not_mixed(text: str) -> None:
    assert detect_romanized_telugu(text).language_code is LanguageCode.UNKNOWN
    assert detect_telugu_english_mixed(text).language_code is LanguageCode.UNKNOWN


def test_pure_telugu_unicode_is_not_mixed() -> None:
    assert (
        detect_telugu_english_mixed(TELUGU_TEXT).language_code
        is LanguageCode.UNKNOWN
    )


def test_pure_romanized_telugu_is_not_mixed() -> None:
    assert (
        detect_telugu_english_mixed("nenu college ki velthunnanu").language_code
        is LanguageCode.UNKNOWN
    )


def test_telugu_unicode_with_only_one_english_word_is_unknown() -> None:
    result = detect_telugu_english_mixed(TELUGU_TEXT + " meeting")

    assert result.language_code is LanguageCode.UNKNOWN
    assert (
        result.explanation_code
        is ExplanationCode.INSUFFICIENT_MIXED_LANGUAGE_EVIDENCE
    )
    assert result.uncertainty_reason == "missing_independent_english_evidence"


def test_romanized_telugu_with_only_one_english_word_is_unknown() -> None:
    result = detect_telugu_english_mixed(
        "nenu ela unnaru good"
    )

    assert result.language_code is LanguageCode.UNKNOWN
    assert (
        result.explanation_code
        is ExplanationCode.INSUFFICIENT_MIXED_LANGUAGE_EVIDENCE
    )
    assert result.uncertainty_reason == "missing_independent_english_evidence"


def test_telugu_unicode_mixed_with_english_and_digits_is_detected() -> None:
    result = detect_telugu_english_mixed(
        TELUGU_TEXT + " meeting today 12345"
    )

    assert result.language_code is LanguageCode.TELUGU_ENGLISH_MIXED
    assert result.script_evidence == ("telugu", "latin")


def test_romanized_telugu_mixed_with_english_punctuation_is_detected() -> None:
    result = detect_telugu_english_mixed(
        "nenu class, ki velthunnanu today!"
    )

    assert result.language_code is LanguageCode.TELUGU_ENGLISH_MIXED


@pytest.mark.parametrize(
    "text",
    [
        "nenu ela unnaru",
        "nenu ela unnaru good",
    ],
)
def test_romanized_indicator_words_do_not_supply_english_evidence(
    text: str,
) -> None:
    assert (
        detect_telugu_english_mixed(text).language_code
        is LanguageCode.UNKNOWN
    )


@pytest.mark.parametrize(
    "text",
    [
        "hello",
        "nenu ela",
        TELUGU_TEXT[:1] + " hello",
    ],
)
def test_short_or_ambiguous_mixed_input_is_unknown(text: str) -> None:
    assert (
        detect_telugu_english_mixed(text).language_code
        is LanguageCode.UNKNOWN
    )


@pytest.mark.parametrize(
    "text",
    [
        "https://example.com/nenu-ela-unnaru",
        "www.example.com/meeting/today",
        "12345",
        "42 🙂",
        "\U0001f600\U0001f642",
        "...!?",
        TELUGU_TEXT + " https://example.com",
    ],
)
def test_urls_numbers_emojis_and_punctuation_are_not_language_evidence(
    text: str,
) -> None:
    assert (
        detect_telugu_english_mixed(text).language_code
        is LanguageCode.UNKNOWN
    )


@pytest.mark.parametrize(
    "text",
    [
        "12345",
        "...!?",
        "42 🙂",
        "\U0001f600\U0001f642",
        "https://example.com/nenu-ela-unnaru",
        "www.example.com/meeting/today",
    ],
)
def test_non_linguistic_only_input_has_specific_unknown_reason(
    text: str,
) -> None:
    result = detect_telugu_english_mixed(text)

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.explanation_code is ExplanationCode.NON_LINGUISTIC_ONLY
    assert result.script_evidence == ()
    assert result.uncertainty_reason == "no_linguistic_letters"


def test_unsupported_script_in_mixed_detection_is_unknown() -> None:
    hindi_text = "\u0928\u092e\u0938\u094d\u0924\u0947"
    result = detect_telugu_english_mixed(hindi_text)

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.explanation_code is ExplanationCode.UNSUPPORTED_SCRIPT
    assert result.script_evidence == ("other",)


def test_telugu_script_with_romanized_indicators_but_no_english_is_unknown() -> None:
    result = detect_telugu_english_mixed(
        TELUGU_TEXT + " nenu ela unnaru"
    )

    assert result.language_code is LanguageCode.UNKNOWN
    assert (
        result.explanation_code
        is ExplanationCode.INSUFFICIENT_MIXED_LANGUAGE_EVIDENCE
    )
    assert result.uncertainty_reason == "missing_independent_english_evidence"


def test_conflicting_supported_and_unsupported_scripts_are_unknown() -> None:
    hindi_text = "\u0928\u092e\u0938\u094d\u0924\u0947"
    result = detect_telugu_english_mixed(
        TELUGU_TEXT + " meeting today " + hindi_text
    )

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.explanation_code is ExplanationCode.MIXED_SCRIPT
    assert result.script_evidence == ("telugu", "latin", "other")
    assert result.uncertainty_reason == "mixed_or_unsupported_script"


@pytest.mark.parametrize("text", ["", " ", "\t\r\n"])
def test_mixed_detection_empty_input_is_unknown(text: str) -> None:
    result = detect_telugu_english_mixed(text)

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.explanation_code is ExplanationCode.EMPTY_INPUT


@pytest.mark.parametrize("value", [None, 1, [], {}, b"text"])
def test_mixed_detection_invalid_types_raise_safe_type_error(
    value: object,
) -> None:
    with pytest.raises(TypeError, match="text must be a string"):
        detect_telugu_english_mixed(value)  # type: ignore[arg-type]


def test_mixed_detection_is_repeatable_and_does_not_expose_text() -> None:
    text = "nenu class ki velthunnanu today"

    first = detect_telugu_english_mixed(text)
    second = detect_telugu_english_mixed(text)

    assert first == second
    assert text not in repr(first)
    assert "velthunnanu" not in repr(first)


@pytest.mark.parametrize(
    "text",
    [
        "The little bird sings softly in the garden.",
        "My sister reads by the window every evening.",
        "Are you free for lunch later?",
        "We walked through the quiet museum yesterday.",
        "The weather looks pleasant today.",
        "The timetable is available today at https://example.com/schedule.",
        "The garden looks peaceful after rain 2026! https://example.org 🙂",
    ],
)
def test_contextual_english_sentences_are_detected(text: str) -> None:
    result = detect_english(text)

    assert result.language_code is LanguageCode.ENGLISH
    assert result.detection_status is DetectionStatus.DETECTED
    assert result.explanation_code is ExplanationCode.ENGLISH_CONTEXT_DETECTED
    assert result.script_evidence == ("latin",)
    assert result.uncertainty_reason is None


@pytest.mark.parametrize(
    "text",
    [
        "hello",
        "weather",
        "The class today.",
        "The bird is.",
        "you are",
        "you are is the college help please",
    ],
)
def test_isolated_words_and_ambiguous_latin_text_remain_unknown(
    text: str,
) -> None:
    result = detect_english(text)

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.detection_status is DetectionStatus.UNKNOWN
    assert result.explanation_code is ExplanationCode.INSUFFICIENT_ENGLISH_EVIDENCE
    assert result.uncertainty_reason == "insufficient_english_context"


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
def test_telugu_indicators_and_name_overlaps_are_not_english(
    text: str,
) -> None:
    result = detect_english(text)

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.explanation_code is ExplanationCode.AMBIGUOUS_LANGUAGE_EVIDENCE
    assert result.uncertainty_reason == "telugu_transliteration_overlap"


def test_telugu_unicode_and_unsupported_scripts_are_not_english() -> None:
    telugu_result = detect_english(TELUGU_TEXT)
    hindi_result = detect_english("\u0928\u092e\u0938\u094d\u0924\u0947")

    assert telugu_result.language_code is LanguageCode.UNKNOWN
    assert (
        telugu_result.explanation_code
        is ExplanationCode.AMBIGUOUS_LANGUAGE_EVIDENCE
    )
    assert telugu_result.uncertainty_reason == "telugu_script_present"
    assert hindi_result.language_code is LanguageCode.UNKNOWN
    assert hindi_result.explanation_code is ExplanationCode.UNSUPPORTED_SCRIPT
    assert hindi_result.uncertainty_reason == "unsupported_script"


@pytest.mark.parametrize(
    "text",
    [
        "https://example.com",
        "www.example.com/schedule",
        "2048",
        "...!?",
        "42 🙂",
        "\U0001f600\U0001f642",
    ],
)
def test_non_linguistic_only_input_is_unknown_for_english(text: str) -> None:
    result = detect_english(text)

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.explanation_code is ExplanationCode.NON_LINGUISTIC_ONLY
    assert result.script_evidence == ()
    assert result.uncertainty_reason == "no_linguistic_letters"


@pytest.mark.parametrize("text", ["", " ", "\t\r\n"])
def test_english_detector_empty_input_is_unknown(text: str) -> None:
    result = detect_english(text)

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.explanation_code is ExplanationCode.EMPTY_INPUT
    assert result.uncertainty_reason == "empty_or_whitespace_only"


@pytest.mark.parametrize("value", [None, 1, [], {}, b"text"])
def test_english_detector_invalid_input_types_raise_safe_type_error(
    value: object,
) -> None:
    with pytest.raises(TypeError, match="text must be a string") as exc_info:
        detect_english(value)  # type: ignore[arg-type]

    assert repr(value) not in str(exc_info.value)


def test_english_detector_nfc_normalization_is_equivalent_and_non_mutating() -> None:
    decomposed = "The cafe\u0301 is open today."
    normalized = unicodedata.normalize("NFC", decomposed)

    decomposed_result = detect_english(decomposed)
    normalized_result = detect_english(normalized)

    assert decomposed != normalized
    assert decomposed == "The cafe\u0301 is open today."
    assert decomposed_result == normalized_result
    assert decomposed_result.language_code is LanguageCode.ENGLISH


def test_english_detector_results_are_repeatable_and_do_not_expose_text() -> None:
    text = "The little bird sings softly in the garden."

    first = detect_english(text)
    second = detect_english(text)

    assert first == second
    assert text not in repr(first)
    assert first.explanation_code.value not in text
    assert first.uncertainty_reason is None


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
        "Please help me with the college.",
        "The visitors admired a mural.",
        "A curious violinist performed outdoors.",
        "Those hikers rested beside a lake.",
        "The silent chair sings at noon.",
        "I will be ready by noon.",
        "We are reading.",
    ],
)
def test_english_detector_recognizes_varied_grammatical_contexts(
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
def test_english_detector_rejects_malformed_or_incomplete_context(
    text: str,
) -> None:
    result = detect_english(text)

    assert result.language_code is LanguageCode.UNKNOWN
    assert result.detection_status is DetectionStatus.UNKNOWN
    assert result.explanation_code is ExplanationCode.INSUFFICIENT_ENGLISH_EVIDENCE
    assert result.uncertainty_reason == "insufficient_english_context"


def test_ela_overlap_needs_clear_english_verb_context() -> None:
    english_name = detect_english("Ela walks to school.")
    ambiguous_name = detect_english("Ela is ready.")

    assert english_name.language_code is LanguageCode.ENGLISH
    assert english_name.explanation_code is ExplanationCode.ENGLISH_CONTEXT_DETECTED
    assert detect_romanized_telugu("Ela walks to school.").language_code is (
        LanguageCode.UNKNOWN
    )
    assert detect_telugu_english_mixed("Ela walks to school.").language_code is (
        LanguageCode.UNKNOWN
    )
    assert ambiguous_name.language_code is LanguageCode.UNKNOWN
    assert (
        ambiguous_name.explanation_code
        is ExplanationCode.AMBIGUOUS_LANGUAGE_EVIDENCE
    )


def test_strong_romanized_telugu_evidence_still_blocks_english() -> None:
    for text in (
        "Nenu is ready.",
        "Nenu and Ela are in class today.",
        "nenu class ki velthunnanu today",
    ):
        result = detect_english(text)
        assert result.language_code is LanguageCode.UNKNOWN
        assert result.explanation_code is ExplanationCode.AMBIGUOUS_LANGUAGE_EVIDENCE

    mixed = detect_telugu_english_mixed("nenu class ki velthunnanu today")
    assert mixed.language_code is LanguageCode.TELUGU_ENGLISH_MIXED
