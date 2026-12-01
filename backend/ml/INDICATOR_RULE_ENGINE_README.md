# Indicator Rule Engine

## What it does

`indicator_rule_engine.py` validates six structured Boolean indicators and
returns an immutable, explainable result. It distinguishes cues detected,
cues not detected, omitted (missing) assessments, and explicitly unknown
assessments. It does not modify the supplied mapping.

Valid indicator-only input always produces `needs_review`. The indicators do
not include the contextual evidence required to determine whether a
communication is legitimate, spam, or a scam. The module does not invent that
evidence. The other outcome labels are represented as supported outcome names
for consistency, but this function does not emit them.

## What it does not do

- It is not an NLP classifier and does not inspect message text.
- It does not read or understand Telugu, Romanized Telugu, English, or any
  other language.
- It does not verify a sender, establish intent, or determine whether a
  communication is safe or harmful.
- It does not connect to FastAPI, the frontend, OCR, SQLite scan history, or
  the English SMS classifier.
- It does not use a model, score, confidence value, or numerical threshold.

## Accepted input

Pass a mapping with any subset of the six exact indicator names. Values must
be strict Python `True` or `False`, or `IndicatorValue.UNKNOWN`. An omitted key
is missing; it is not assumed to be false. `None`, integers, strings, other
enum values, unrecognized names, and non-mappings raise
`IndicatorInputError`, a `ValueError` subclass. Values are not coerced.

```python
from ml.indicator_rule_engine import (
    IndicatorValue,
    analyze_indicators,
)

result = analyze_indicators(
    {
        "urgency_indicator": True,
        "impersonation_indicator": False,
        "payment_request_indicator": IndicatorValue.UNKNOWN,
    }
)

print(result.outcome.value)  # needs_review
print(result.detected_indicators)
print(result.unknown_indicators)
print(result.missing_indicators)
print(result.recommended_next_step)
```

The function accepts structured indicators only. Do not pass message text,
secrets, personal information, or payment details.

## Indicator meanings

- `urgency_indicator`: an urgency cue may be present; urgency alone is not
  proof of fraud.
- `impersonation_indicator`: an identity imitation cue may be present; it is a
  warning, not proof that the identity is false.
- `payment_request_indicator`: a payment request may be present; payment alone
  is not proof of fraud.
- `sensitive_information_request_indicator`: a request for sensitive
  information may be present; purpose, authorization, and channel need
  context.
- `unsolicited_promotion_indicator`: a promotion may be unsolicited; this may
  indicate spam but does not establish fraud or, by itself, prove
  recipient-level unwantedness.
- `expected_communication_indicator`: the recipient may have expected this
  kind of communication; expectation does not authenticate the sender or
  override warnings.

## Indicator values

- **True:** assessed and the cue was identified. It is not proof of harm.
- **False:** assessed and the cue was not identified. It is not proof of
  safety.
- **Missing:** the mapping omitted the key; no assessment was supplied.
- **Unknown:** use `IndicatorValue.UNKNOWN` when an assessment was attempted
  but could not resolve the cue.
- **Invalid:** an unsupported type, value, or key. The function raises a
  validation error rather than returning a detection result.

Missing and unknown values are included in separate result fields and are
never converted to false.

## Output outcomes

`AnalysisResult.outcome` is an `Outcome` enum with these labels:

- `needs_review`: the only outcome emitted by this indicator-only function.
  Context is insufficient to support a more conclusive outcome.
- `legitimate`: a supported label, but not emitted; this requires evidence of
  authenticity and appropriate purpose beyond these indicators.
- `spam`: a supported label, but not emitted; this requires contextual
  evidence of unwanted promotion and enough information to distinguish it
  from fraud.
- `scam`: a supported label, but not emitted; this requires specific,
  explainable evidence of deception or fraudulent intent beyond any indicator
  or combination.

The result also contains `detected_indicators`,
`not_detected_indicators`, `missing_indicators`, and `unknown_indicators` as
tuples, along with `reasons`, `limitations`, and a `recommended_next_step`.
The function makes no claim that a communication is safe.

## Safety limitations

Indicators can identify cues worth reviewing, but cannot independently
establish sender authenticity, recipient preference, deception, intent, or
fraud. Multiple cues may increase concern without proving fraud. No warning
cues does not prove legitimacy. An expected communication does not guarantee
safety. Verify concerning requests through an independently obtained contact
channel, and do not disclose passwords, codes, payment details, or other
sensitive information.

The existing 93-case synthetic fixture contains abstract feature combinations
and language metadata only. It has no message text and is not evidence of
Telugu-language understanding, trained-model performance, or real-world
accuracy. This module is standalone rule-based handling of supplied
indicators, not Telugu-language detection or a trained machine-learning model.
