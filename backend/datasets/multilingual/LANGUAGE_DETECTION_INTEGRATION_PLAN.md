# Language Detection Integration Plan

**Status: Planning only — integration is not approved.**

This document describes a possible future integration boundary for the
experimental standalone language detector. It does not change application
behavior, classify scams, or establish language accuracy. The detector and
current application flow remain separate.

## 1. Current architecture and message flow

### Message scan

1. In [`App.tsx`](../../../frontend/src/App.tsx), the message form trims the
   submitted text, enforces a 2,000-character UI limit, and sends
   `POST /api/analyze-message` with `{"message": "..."}`.
2. [`main.py`](../../main.py) validates the request with
   `AnalyzeMessageRequest`. Whitespace is stripped; the accepted length is
   1–5,000 characters. Invalid, empty, whitespace-only, or over-limit input
   is rejected by request validation rather than classified.
3. The route calls `_analyze_message_text`, which passes the text to
   [`predict_message`](../../ml/predict.py), adds warning-sign matches, and
   builds the message response. No language detector or rule engine is
   called.
4. `predict_message` validates its input, lazily loads the English
   classifier/vectorizer artifacts through `joblib`, and returns either
   `spam` or `legitimate` with the selected class's model probability. That
   probability is not a verified probability of scam or safety.
5. The route records the result through [`scan_history.py`](../../scan_history.py).
   For message scans, details include a character count, not the submitted
   text. The database stores result metadata, explanations, warning signs,
   recommendations, and JSON-serialized details; it does not store the
   message body.
6. The frontend validates the response and displays the predicted class,
   risk level, model confidence, explanation, warning signs, and
   recommendations. The UI explicitly cautions that model confidence is not
   a guaranteed scam probability and that a non-spam result does not prove
   safety.

### Screenshot and URL scans

- `POST /api/extract-text` accepts an image upload, applies English OCR
  (`lang="eng"`), and returns extracted text. The frontend lets the user
  review/edit that text before submitting it to
  `POST /api/analyze-screenshot`. The screenshot route validates
  `extracted_text` (1–5,000 characters) and then uses the same English
  classifier path and response contract as message scans. The extraction
  flow is not Telugu OCR.
- `POST /api/analyze-url` is a separate local URL syntax/heuristic analysis
  path. It does not call the message classifier, visit the URL, or perform
  language detection. It has a URL-specific response schema and UI.

| Route | Request | Current behavior and response |
|---|---|---|
| `POST /api/analyze-message` | `{"message": string}` | English SMS classifier; `predicted_label`, `risk_level`, `model_probability`, `explanation`, `warning_signs`, `recommendations`. |
| `POST /api/analyze-screenshot` | `{"extracted_text": string}` | Same classifier and six-field response as message scans. |
| `POST /api/extract-text` | Multipart image file | English OCR; `success`, `extracted_text`, `message`. |
| `POST /api/analyze-url` | `{"url": string}` | Separate local URL analysis and URL-specific response. |

History scan types are `message`, `url`, and `screenshot`. The current
`risk_level` values are `elevated`, `unconfirmed`, `caution`, and
`unverified`; there is no language field or `needs_review` risk level.
History detail records expose their `details` mapping, while summary records
do not include it. Database initialization occurs when `main.py` is
imported, so a future pure detector must remain free of application/database
imports and side effects.

The requested paths `backend/ml/scan_history.py` and
`backend/ml/url_analysis.py` are not the repository paths. The actual modules
are `backend/scan_history.py` and `backend/url_analysis.py`.

## 2. Current detector and rule-engine boundary

[`language_detection.py`](../../ml/language_detection.py) is a standalone,
deterministic prototype with separate Telugu-script,
Romanized-Telugu, and Telugu-English-mixed detection functions. Its result
codes are `te`, `romanized_te`, `te_en`, and `unknown`. It does **not**
currently emit `english`; English-only text remains `unknown`. It returns
evidence/reason metadata, not a scam assessment, and its vocabulary-based
Romanized Telugu behavior remains experimental.

The existing indicator rule engine accepts abstract structured indicators;
it does not read messages, detect language, extract indicators, or run in the
message route. Its current outcome is `needs_review`. Any future rule-engine
assessment must remain separately attributed and must not be derived from a
language code or merged with the English model's binary result.

The synthetic feature fixture contains abstract indicators and language
metadata, not Telugu or English messages. It cannot validate language
detection or language-specific classification.

## 3. Proposed future architecture

After the prerequisites and go/no-go gates below are met, a versioned
message-analysis flow could:

1. Validate the text using an explicit request contract and the existing
   length bound; do not silently truncate.
2. Run language detection before selecting a classifier. Preserve the
   language code, detection status, and a stable privacy-safe reason code.
   Do not include matched tokens, spans, URLs, or raw message text in the
   result or history metadata.
3. Apply an explicit classifier-suitability gate:

   | Language result | Proposed use of existing English SMS classifier |
   |---|---|
   | `english` | Eligible only after the detector can emit this code and its English identification is independently evaluated. Then call the existing classifier without changing its model, vectorizer, or output meaning. |
   | `te` | Do not call the English classifier; report classification as unsupported by that model. |
   | `romanized_te` | Do not call the English classifier; report classification as unsupported by that model. |
   | `te_en` | Do not call the English classifier by default. Code-mixed text is outside its established English-only scope; return an explicit unsupported result unless separately reviewed evidence later justifies a different policy. |
   | `unknown` | Do not call the English classifier. Return an explicit uncertain/needs-review state; never coerce to English or to a negative prediction. |

4. Return language identification separately from message classification.
   Language detection alone must never create a `spam`, `legitimate`, scam,
   or safe result.
5. If the rule engine is ever used, return its separately sourced
   `needs_review` assessment; do not let it override, relabel, or supply
   confidence to the English model.
6. Record only approved, non-sensitive result metadata in history. Do not
   persist raw message or OCR text for language detection.

**Current implementation blocker:** no message can currently be positively
identified as `english` by this detector. Therefore the proposed gate cannot
yet route a message to the English model based on detector output. Do not
work around this by treating `unknown` or Latin script as English. Adding or
validating an English-identification result requires separate implementation
and evaluation approval.

## 4. API compatibility and result semantics

### Preserve the existing contract

The current frontend checks the existing message-response fields and expects
`predicted_label` to be `spam` or `legitimate` and `risk_level` to be
`elevated` or `unconfirmed`. Existing API tests assert the response shape.
An unsupported-language result cannot safely be represented by fabricating
either label, a probability, or an `unconfirmed` risk value. Simply adding
language fields to the existing response would not solve this mismatch and
could also break exact-schema clients or tests.

**Recommended compatibility strategy:** define a separate, explicitly
versioned message-analysis endpoint and response contract (for example,
`/api/v2/analyze-message`). Keep `/api/analyze-message` and its current
behavior unchanged until a separately approved migration/deprecation plan.
The existing endpoint is not language-aware and retains its current
English-model limitation; clients must not interpret its result as validated
for Telugu or mixed-language text. Do not silently fall back from v2 to v1
when v2 is unavailable or returns `unknown`.

The versioned response should make the two assessments distinct, using
constrained values rather than free-form text. A future schema could contain:

- `language`: code, detection status, and a safe reason code.
- `classification_status`: `classified`, `unsupported_language`, or
  `needs_review`.
- `classification`: the existing model's source, label, model probability,
  explanation, warnings, and recommendations only when classification was
  actually run; otherwise `null`.
- Optionally, a separate `rule_assessment` only if a future route explicitly
  invokes the rule engine. It must not be represented as a model prediction.

For `te`, `romanized_te`, or `te_en`, report
`classification_status="unsupported_language"` and no English-model
prediction. For `unknown`, report `classification_status="needs_review"`
and no English-model prediction. Do not call either of these results
`legitimate`, `safe`, or a zero-risk outcome. For `english`, report a
classifier result only after the detector emits and independently validates
that language category.

### Input, uncertainty, and errors

- Preserve strict string validation and the current 1–5,000-character
  backend limit. Missing, null, non-string, malformed, empty/whitespace, or
  over-limit request bodies should be rejected explicitly using validation
  errors (currently FastAPI request validation returns 422 for the tested
  invalid/blank cases). They must not produce a success-shaped classification
  or a history record.
- A well-formed but ambiguous or unsupported-language message is not a
  malformed request. The future versioned endpoint should return a
  structured `unknown`/`needs_review` result with no classifier label.
- Downstream model unavailability should remain an explicit service error
  (currently a missing model artifact is handled as service unavailable).
  Unexpected detection, model, or persistence failures must not silently
  produce an English classification or a default label. Error responses and
  logs must not echo submitted text.
- The frontend must validate the v2 discriminated result before display. If
  the response is incomplete or inconsistent, show an error and no
  classification. Never retry by sending the same content to the legacy
  endpoint automatically.

### Frontend compatibility

The current frontend's message result component renders a binary label and
confidence, and its response validator requires those fields. It is not
compatible with a null/unavailable prediction. A future frontend change must
add a separately designed language/unsupported state and update its
TypeScript types and validator together with the versioned API. Keep the
existing English result presentation for cases actually classified as
English; display language identification as language metadata, not as a
fraud verdict.

## 5. Scan-history and privacy considerations

The existing history database has a JSON-serialized `details` field and
message/screenshot scans currently store a character count instead of
submitted text. A future version could store flat scalar metadata there,
such as `language_code`, `language_detection_status`, and
`language_reason_code`, along with an optional detector version. This
approach appears not to require new SQLite columns, provided the existing
schema and `details` contract are confirmed during implementation.

Keep values non-sensitive and scalar: the history detail UI renders string
and numeric values and does not render arbitrary nested objects. Do not store
raw text, matched words/spans, source URLs, OCR output, personal data, or
the detector's full token-level evidence. Do not misuse `risk_level` to
encode language or unsupported status. The history API and frontend must
explicitly allowlist and test any new metadata. Adding dedicated columns,
exposing metadata in summary records, or changing retention behavior would
require a separate schema/API review and, if columns change, a database
migration.

Review server, proxy, analytics, crash-reporting, and client logging paths
before release; current database behavior alone does not establish that
every operational layer omits request bodies. Keep processing in memory
where feasible and preserve the existing clear-history behavior.

## 6. Future testing strategy

Tests must distinguish language detection, classifier suitability, model
output, rule-engine output, and transport/storage behavior.

- **Existing English regression:** preserve v1 request/response behavior,
  classifier outputs, warning signs, model-missing errors, and current
  frontend parsing. For v2, invoke the English model only for a positively
  identified and evaluated `english` result.
- **Language categories:** test Telugu script, Romanized Telugu, and
  Telugu-English mixed results using neutral examples; assert status and
  safe reason codes where defined. Test that their inputs do not receive an
  English-model label.
- **Unknown/ambiguity:** test short, conflicting, unsupported-language,
  non-linguistic, and insufficient-evidence inputs, including the English
  name overlaps discovered in Phase 8.35.1. Assert `unknown` remains
  unclassified.
- **Input errors:** test missing, malformed, non-string, null, empty,
  whitespace-only, and over-limit values; assert explicit validation errors
  and no history insertion.
- **API compatibility:** keep v1 exact-contract tests; test v2's discriminated
  schema, error states, no automatic v1 fallback, and frontend behavior for
  classified, unsupported, and needs-review results.
- **History privacy:** verify that language code/status/reason metadata may
  be saved without raw message/OCR text or matched spans; verify details
  remain renderable and current list/clear behavior remains correct.
- **Rule-engine separation:** if exposed in a later phase, test that
  `needs_review` stays a separate result and is never merged into a spam,
  legitimate, or language label.
- **URL and screenshot regressions:** existing URL analysis must remain
  independent. Preserve upload validation and English OCR behavior. If
  language detection is later applied to extracted screenshot text, test
  that OCR output is treated as fallible text and that no Telugu OCR
  capability is implied.
- **Safety and determinism:** assert no raw text in explanations/errors,
  no input mutation, deterministic language metadata, no detector network or
  model loading, and no dependency on English training data.

The existing independent detector tests can verify their neutral,
handwritten examples and output schema only. They do not prove real-world
language accuracy, vocabulary coverage, English-vs-Romanized-Telugu
separation, or behavior on natural code-switching. No synthetic examples
should be represented as genuine Telugu scam samples. Tests without genuine
Telugu data can validate API gating, no-classification behavior, and privacy,
but cannot validate semantic accuracy or real-world false-positive and
false-negative rates.

## 7. Risks and prerequisites

- Language detection remains experimental. Vocabulary-based Romanized
  Telugu identification can produce false positives and false negatives,
  even after the known English-name overlap correction.
- Genuine consented, anonymized, human-reviewed Telugu, Romanized Telugu,
  mixed-language, English, ambiguous, and unsupported-language samples are
  needed for language-specific evaluation. Use qualified fluent reviewers,
  preserve disagreement as uncertainty, and establish provenance and data
  retention safeguards.
- The synthetic feature fixture contains no language examples.
- The rule engine's six abstract indicators do not substantiate a definitive
  scam label; its current `needs_review` result must not be upgraded by
  language detection.
- The English classifier is trained for English SMS classification and
  returns `spam`/`legitimate`, not verified scam/safe outcomes. Do not apply
  it to Telugu or `te_en` merely because English words are present.
- Current OCR is English-only. This plan adds no Telugu OCR capability.
- No production language accuracy or scam-classification claim is supported
  by the current prototype or its handwritten test fixtures.

### Ordered future implementation phases

These are future work items requiring separate scope and approval.

1. **Evaluation and data-governance gate:** approve consent, anonymization,
   reviewer qualifications, data minimization, retention, provenance, and
   a held-out evaluation protocol. Obtain reviewed samples for every
   category and uncertainty case.
2. **Detector contract and English-evidence decision:** define safe reason
   codes and behavior for all five target codes. Decide whether and how to
   add an `english` result; evaluate it independently before the English
   classifier is eligible to run. No Latin-script or `unknown` fallback.
3. **API contract approval:** finalize a versioned endpoint, response
   schemas, validation, error semantics, unsupported/unknown behavior, and
   compatibility/deprecation policy. Keep v1 unchanged.
4. **Backend gate implementation:** only after approval, run detection before
   classifier selection. Test that only supported `english` inputs can
   reach the existing model; no model, vectorizer, or training changes.
5. **History/privacy implementation:** select allowlisted flat metadata,
   retention, and history-detail behavior. Avoid database migrations unless
   explicitly justified and approved.
6. **Frontend support:** update API types/validators and present separate
   language and classification states. Maintain current English UX while
   never presenting unsupported or unknown input as legitimate or safe.
7. **Regression and rollout review:** verify backend, frontend, OCR, URL,
   history, privacy, error, and performance tests; stage rollout with a
   documented rollback path and review of unsupported/unknown outcomes.

## 8. Go/no-go decision

### Current decision: **NO-GO for integration**

The plan is suitable as a future design boundary only. Application
integration is not ready because:

1. the detector does not emit `english`, so it cannot safely select the
   existing English classifier;
2. Romanized Telugu and mixed-language detection remain experimental and
   lack genuine human-reviewed evaluation data;
3. the current API and UI require binary English-model output and cannot
   represent unsupported/uncertain results without a separate contract; and
4. English OCR and the abstract rule engine do not supply Telugu language
   understanding or definitive scam evidence.

### Go criteria

Proceed to a separately approved implementation phase only when all are met:

- A qualified, consented, anonymized, human-reviewed evaluation set and
  privacy/retention policy are approved.
- Category definitions, reason codes, and `unknown` behavior are reviewed;
  the English-identification gap is resolved and independently evaluated
  before any classifier gate uses it.
- False-positive/false-negative and unknown rates are reported by category
  with limitations; no verified-accuracy or scam-safety claim is made from
  synthetic tests.
- A versioned API and frontend contract can express unsupported and
  uncertain results without fabricating a class or probability.
- History metadata is allowlisted, contains no message text or sensitive
  spans, and has approved retention and UI behavior.
- Existing English API, model, URL, screenshot/OCR, history, and privacy
  regressions pass; errors never fall back to a success-shaped result.
- Rule-engine output, if later included, remains a separate `needs_review`
  assessment and is not inferred from language.

### Open decisions for a future approval

- Whether v2 should replace the frontend's v1 message route immediately or
  after a staged opt-in period.
- Whether language metadata belongs only in history detail records or also
  in history summaries.
- Whether users should be offered manual language confirmation, and how
  that choice is distinguished from automated evidence.
- The reviewed data source, consent process, sample size, review procedure,
  retention schedule, and acceptance criteria for each language category.

No application integration, API change, frontend change, OCR change,
database change, model training, or language-accuracy claim is performed by
this plan.
