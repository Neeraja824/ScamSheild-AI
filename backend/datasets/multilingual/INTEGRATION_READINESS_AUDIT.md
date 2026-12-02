# Indicator Rule Engine Integration Readiness Audit

## 1. Current implementation status

The standalone implementation is
[`indicator_rule_engine.py`](../../ml/indicator_rule_engine.py). It accepts a
mapping of abstract indicator assessments and returns an immutable,
explainable `AnalysisResult`. It does not accept or process message text,
language, URLs, OCR output, sender identity, recipient preference, or
contextual evidence.

The six supported keys are:

- `urgency_indicator`
- `impersonation_indicator`
- `payment_request_indicator`
- `sensitive_information_request_indicator`
- `unsolicited_promotion_indicator`
- `expected_communication_indicator`

### Input validation and states

- The top-level input must satisfy `collections.abc.Mapping`.
- Only the six exact string keys are accepted. Extra, misspelled, and
  non-string keys are rejected.
- Values must be exact Python `True` or `False`, or
  `IndicatorValue.UNKNOWN`. This strict Boolean check rejects integers
  `0`/`1` despite Python's Boolean/integer relationship.
- An omitted key is reported as missing. Unknown is explicit and distinct;
  neither is converted to false.
- Unsupported values, including `None`, strings, lists, and nested mappings,
  raise `IndicatorInputError`, a `ValueError` subclass. Invalid input does not
  produce an analysis result.
- The supplied mapping is copied before analysis and is not modified.
  Conforming custom mappings can be accepted through the `Mapping`
  interface; callers should supply a well-behaved mapping with the documented
  keys and values.

### Result and explanation

`AnalysisResult` is a frozen, slotted dataclass. It contains:

- `outcome`
- `detected_indicators`
- `not_detected_indicators`
- `missing_indicators`
- `unknown_indicators`
- `reasons`
- `limitations`
- `recommended_next_step`

The indicator and explanation collections are tuples of strings; the next
step is a string. `Outcome` is a string enum with the four documented values.
The engine currently emits only `Outcome.NEEDS_REVIEW`.

Reasons describe the limitations of individual cues, multiple cues, expected
communication alongside warnings, and missing/unknown states. When no cue is
detected, the result expressly says that absence does not establish safety or
legitimacy. Limitations state that no context was supplied and that the module
does not read text or assess language. The recommendation advises human
review and independent verification, and cautions against sharing sensitive
information.

### Classification policy and current tests

**Every valid indicator-only input returns `needs_review`.** This includes all
64 complete Boolean profiles, partial mappings, all-missing input, and
all-unknown input. No feature or combination establishes `legitimate`,
`spam`, or `scam`. Those names exist in the enum for the proposed outcome
vocabulary, but the engine has no evidence input or rules that emit them.

[`test_indicator_rule_engine.py`](../../tests/test_indicator_rule_engine.py)
covers individual indicators, true/false/missing/unknown/invalid states,
empty and incomplete inputs, invalid values and keys, expected communication
with warning cues, multiple indicators, all Boolean profiles, result
immutability, deterministic results, and the 93 abstract fixture rows. These
are unit and fixture checks, not evidence of message classification accuracy.

The engine and tests have no references from the live backend entry point,
the English predictor, data-preparation or training scripts, or frontend
source. No integration is present.

## 2. Evidence limitations

Six abstract indicators record possible cues, not verified claims. They do
not identify who sent a communication, whether it was authorized or wanted,
whether a claim is false, or whether someone intended fraud. Their absence
does not prove safety.

Before outcome-specific rules could be considered, a separately approved
evidence model and review policy would be needed:

- **`legitimate`:** independently supported sender identity and genuine,
  authorized purpose, with enough context to resolve relevant warnings and
  distinguish the communication from unwanted promotion or deception.
- **`spam`:** contextual evidence that communication is unwanted or
  unsolicited promotional/bulk messaging, plus enough evidence to
  distinguish it from a deceptive or fraudulent attempt. Evidence of fraud
  should not be relabeled spam.
- **`scam`:** specific, explainable, sufficiently reliable evidence of
  deception or fraudulent intent, supported beyond the six feature values and
  auditable by a human reviewer.
- **`needs_review`:** missing, unknown, ambiguous, conflicting, or otherwise
  insufficient evidence.

The fixture has no fields for sender verification, authorization,
recipient-level unwantedness, campaign context, or substantiated deception.
The existing module takes none of these as input. Do not infer them from
indicator counts, combinations, category names, or absence of warnings. No
threshold or outcome rule is established by this audit.

## 3. Telugu-language readiness

The module is language-agnostic only in the narrow sense that it processes
already-supplied Boolean/unknown indicators. It does not receive or interpret
text, detect a language, extract indicators from text, or classify a real
communication.

| Language/content type | Current readiness |
|---|---|
| Telugu script | No Telugu text handling or script-specific feature extractor is present in the rule engine or current OCR flow. Not ready for text analysis. |
| Romanized Telugu | No transliteration, language identification, or Romanized Telugu feature extraction is present. Not ready for text analysis. |
| Telugu-English mixed text | No code-mixed language handling or evaluated indicator extraction is present. Not ready for text analysis. |
| English | The existing SMS classifier uses an English UCI-trained spam/legitimate model. The indicator engine itself still does not read English text or establish real-world scam outcomes. The English classifier's scope does not make the rule engine language-capable. |

Keep these tasks distinct:

1. **Abstract indicator processing:** validates and explains supplied states.
   This is what the standalone module currently does.
2. **Language detection:** identifies a language or language mixture; the
   module does not do this.
3. **Text understanding / indicator extraction:** interprets content to
   produce indicators; no such Telugu, Romanized Telugu, or code-mixed
   extractor is included or evaluated here.
4. **Real-world scam classification:** requires contextual evidence and
   independently reviewed evaluation; the engine does not provide it.

The synthetic fixture's `te`, `romanized_te`, and `te_en` fields are metadata
strata only. It contains no text, and it is not evidence of Telugu-language
understanding, language-specific accuracy, or real-world detection.

## 4. Existing application architecture

### English SMS classification

[`predict.py`](../../ml/predict.py) loads the English classifier and
vectorizer from joblib artifacts and returns one of two labels:
`spam` or `legitimate`, plus the selected class's model probability. This
probability is not a verified probability of scam or safety.

In [`main.py`](../../main.py), `_analyze_message_text` calls
`predict_message`, adds English warning-sign pattern matches, and constructs
the current message response. A spam prediction is described as elevated;
the other class is described as unconfirmed, with explicit language that a
non-spam result does not prove legitimacy or safety.

### FastAPI message endpoints

- `POST /api/analyze-message` accepts message text and runs the English
  classifier flow.
- `POST /api/analyze-screenshot` accepts extracted text and runs the same
  classifier flow.
- The current message response includes `predicted_label`,
  `risk_level`, `model_probability`, `explanation`, `warning_signs`, and
  `recommendations`.

There is no indicator-rule request model or endpoint. `main.py` imports
`ml.predict.predict_message`; it does not import the indicator engine.
Database initialization also occurs when `main.py` is imported, so importing
the live application has persistence side effects that the standalone engine
avoids.

### URL scanner

[`url_analysis.py`](../../url_analysis.py) performs local URL syntax checks
and heuristic pattern review; it does not visit the URL or verify reputation.
`POST /api/analyze-url` returns URL-specific indicators, warning signs,
recommendations, and `caution` or `unverified` status. This is a distinct
task and schema, not a source of communication-level indicator evidence.

### Screenshot and OCR flow

`POST /api/extract-text` processes supported images using English OCR
(`lang="eng"`) and returns extracted text. The frontend displays the text for
review/editing and then submits it to `/api/analyze-screenshot`, which uses
the existing English classifier. This flow does not supply abstract rule
indicators and does not provide Telugu OCR or language understanding.

### SQLite scan history

[`scan_history.py`](../../scan_history.py) stores scan result metadata,
explanations, warning/risk-indicator strings, recommendations, and supplied
details. The current message/screenshot calls supply character counts rather
than raw message text. `scan_type` is restricted to `message`, `url`, and
`screenshot`; the `risk_level` column is constrained to
`elevated`, `unconfirmed`, `caution`, or `unverified`. The schema and summary
types do not define a rule-engine outcome field or a `needs_review` risk
level.

### Frontend

[`App.tsx`](../../../frontend/src/App.tsx) calls the existing message,
screenshot, URL, history, dashboard, and text-extraction endpoints. It
validates the current message response against only `spam`/`legitimate` and
`elevated`/`unconfirmed`; history validation also expects the existing scan
types and risk levels. There is no rule-engine endpoint or indicator input
form. A future display location could be a separate, clearly labeled
indicator-review panel or flow; it must not silently replace the current
message result or claim it has verified a scam.

## 5. Integration compatibility

### Import and response shape

The engine is independently importable and uses Python standard-library
modules only. Its pure function has no FastAPI, model, database, OCR, network,
or frontend dependency. `AnalysisResult` can be converted for transport, but
a future API must explicitly serialize `Outcome.value` and the tuple fields
to the approved response schema. API behavior and persistence are not
implemented.

A future API could expose the abstract rule assessment through a separate
structured endpoint and response contract, but the feature source, context
evidence, language scope, errors, and meaning of each field must first be
specified. The existing message endpoints accept text, not indicator
mappings.

### Avoiding classifier conflict

The English model produces only `spam` or `legitimate`; the rule engine
produces only `needs_review` for current inputs. These are not interchangeable
labels or equivalent confidence measures. In particular, English `spam` is
not automatically `scam`, and `needs_review` is not a negative prediction.

If future systems show both results, preserve their source and meaning as
separate assessments. Do not let one silently override, merge with, or
relabel the other. The UI should explain that they answer different
questions, and unresolved disagreement should remain visible for human
review. Preserve current English request/response behavior.

### Language and unsupported inputs

The engine has no language parameter and cannot decide whether a language is
supported. A future extraction layer must define supported-language coverage,
how it reports unsupported or uncertain language, and how it prevents
unassessed cues from becoming false. Unsupported language or failed
extraction should lead to an explicit unsupported/unknown state or a review
path, not an English-only guess presented as multilingual analysis.

Do not pass free text as an indicator value. API validation must retain the
engine's strict Boolean and explicit-unknown semantics; permissive request
model coercion could otherwise turn strings or integers into apparent
Booleans.

## 6. Privacy and security

- The standalone engine receives only a mapping of indicator values. It
  accepts no text and contains no storage, logging, network, or filesystem
  operations.
- Its reasons, limitations, and recommendation are static text generated
  from indicator states. They do not interpolate message content or personal
  data.
- The result is a frozen, slotted dataclass. Its exposed collections contain
  immutable tuples and strings, and ordinary assignment or `__dict__`
  mutation is unavailable. Python objects are not a security boundary against
  deliberate low-level runtime manipulation.
- Validation rejects invalid values, unknown keys, and non-mapping inputs
  with `IndicatorInputError`; invalid input does not return a result. The
  function copies the mapping and does not mutate it. A custom `Mapping`
  implementation must itself behave according to the Mapping contract;
  exceptions raised by a broken custom implementation are not normalized by
  the engine.
- The existing API receives message text for the English classifier and
  extracted screenshot text for analysis. The current history calls pass
  character counts rather than raw text to persistence. A future rule API
  must decide whether feature extraction occurs client-side or server-side,
  communicate that data flow, minimize submitted and retained data, avoid
  logging message content or sensitive values, and review infrastructure
  request logging and retention.
- The module itself does not emit logs. Future error handling must avoid
  returning raw submitted content or arbitrary exception details to users.
- Integrating results into history would change stored fields and semantics.
  The current `risk_level` constraint and frontend validators do not include
  the rule-engine outcomes. Do not store `needs_review` as an existing risk
  level or persist indicator-derived text without a separate privacy and
  schema review.

## 7. Testing and monitoring requirements

Before any integration, add or run separately scoped tests for:

- **Existing English regression:** preserve current UCI classifier predictions,
  current response shape, warning-sign explanations, and behavior when model
  artifacts are missing.
- **API compatibility:** existing message, screenshot, URL, history, and
  dashboard routes retain their request/response contracts. A new endpoint
  must have separate schemas, validation, error responses, and serialization
  tests.
- **Indicator validation:** strict booleans, explicit unknown, omitted keys,
  invalid values, extra/non-string keys, custom mappings, and preservation of
  caller input.
- **Unknown language:** supported, unsupported, mixed, and unrecognized
  language handling must be specified and tested at the extraction/API
  boundary. The engine cannot test language recognition.
- **Error handling:** invalid request bodies, failed extraction, unavailable
  feature generation, and downstream failures must not produce a
  success-shaped classification or expose submitted content.
- **Output schema stability:** all indicator states and the outcome source
  serialize consistently; frontends reject incomplete or unexpected results
  safely; existing UI validators continue to accept existing responses.
- **Privacy:** tests and review establish that messages, credentials, codes,
  payment details, and identifying URLs are not copied into explanations,
  logs, or history unintentionally.
- **Performance and repeatability:** bounded input handling, stable output for
  identical inputs, and predictable behavior for concurrent requests.
- **Conflict handling:** any future combination of model and rule outputs
  remains explicitly separate and cannot silently turn `needs_review` into
  another class.

Current abstract tests establish deterministic behavior on supplied feature
states and the synthetic fixture only. They do not establish extraction
quality, Telugu-language understanding, calibration, or real-world scam
detection accuracy. Any future monitoring must separately track extraction
errors, unsupported/unknown language cases, review outcomes, and user impact
under an approved privacy and data-retention policy.

## 8. Risks and unresolved blockers

| Finding | Status | Basis |
|---|---|---|
| Standalone import and pure indicator handling | **Ready** | The module is independently importable, standard-library-only, and returns a structured result without application side effects. This is readiness for isolated use, not deployment. |
| Boolean, missing, unknown, and invalid input semantics | **Ready with conditions** | The module is strict and tested for abstract values; API-level validation must preserve these distinctions and custom mappings must conform to the Python protocol. |
| Current indicator-only outcome policy | **Ready with conditions** | Returning `needs_review` is appropriately cautious, but it does not deliver outcome-specific real-message classification. |
| Evidence-backed `legitimate`, `spam`, or `scam` rules | **Not ready** | No context/evidence schema, approved evidence standard, or inputs are implemented. |
| Telugu-script, Romanized Telugu, Telugu-English extraction | **Not ready** | No extraction, language identification, or language-specific evaluation is present. |
| English rule-engine extraction | **Not ready** | The engine receives abstract values only; existing English heuristics are not wired to it and are not an evaluated feature extractor. |
| Merging with the current English classifier | **Not ready** | Output meanings and schemas differ; the classifier is binary and its `spam` label is not a scam verdict. |
| API, history, or frontend integration | **Blocked** | No approved endpoint/response contract exists, and current frontend and history schemas do not represent rule outcomes or `needs_review`. |
| Real-world performance or Telugu accuracy claims | **Blocked** | No representative, reviewed, held-out evaluation evidence supports such claims. |

The current engine is **not a working Telugu scam-message detector**. It
neither reads Telugu text nor generates indicators from it, and it cannot
establish real-world scam outcomes.

## 9. Recommended next steps

Keep these as separate future phases, with approval and verification between
them:

1. **Define evidence collection and review policy.** Specify the non-sensitive
   contextual evidence and provenance needed to assess sender authenticity,
   authorization, unwantedness, and substantiated deception. Define human
   review and conflict resolution without inventing feature thresholds.
2. **Design language-specific indicator extraction.** Separately define and
   evaluate extraction for Telugu script, Romanized Telugu, Telugu-English
   mixed text, and English. Specify unsupported/uncertain language behavior
   and preserve unknown or missing states. Do not connect extractors to the
   engine until their contracts are reviewed.
3. **Obtain genuine reviewed Telugu data.** If consent and privacy safeguards
   permit, collect anonymized examples under project procedures, use fluent
   independent reviewers, retain provenance and review status, resolve
   disagreements through `needs_review`, and keep records out of training or
   evaluation unless separately authorized.
4. **Run independent evaluation.** Use separated, reviewed datasets for
   extraction quality and outcome behavior; assess each language category
   independently. Keep synthetic fixture results separate and do not claim
   real-world accuracy from abstract profiles.
5. **Design controlled API integration.** Only after contracts are approved,
   consider a separate structured endpoint with strict input validation,
   explicit source/language/evidence fields, stable serialization, safe
   errors, and no change to the existing English endpoint. Keep rule and
   model results separately attributed.
6. **Design frontend integration.** Add a separately labeled review flow that
   preserves current English behavior, communicates uncertainty and
   unsupported languages clearly, presents safe recommendations, and never
   displays `needs_review` as proof of fraud or safety.
7. **Complete regression, privacy, and rollout checks.** Test current APIs,
   OCR, URL scanning, history, frontend schemas, data retention, logging,
   performance, and failure cases. Use a controlled rollout only after the
   previous phases meet their acceptance criteria.

No implementation or integration is performed by this audit.

## 10. Final readiness decision

# NOT READY

The standalone module is ready for isolated abstract indicator processing,
and its default `needs_review` policy is defensible for the evidence it
accepts. Integration is not ready because there is no language-specific
indicator extractor, no contextual evidence model for outcome-specific
decisions, no API or frontend contract for the new result, and no reviewed
real-world evaluation basis. Integrating it as a Telugu scam detector or
merging its output into the existing English classifier would overstate what
the current system can establish.
