# Rule-Based Detection Implementation Plan

## Status and scope

This is a plan for a future, standalone rule-based module that accepts
abstract indicator assessments and safe contextual evidence. It is not a
runtime policy, verified detector, or implementation. The six indicators are
cues, not verified facts. Indicator presence, count, or combination alone
cannot establish that a communication is legitimate, spam, or a scam.

The existing 93-row feature fixture contains only metadata and Boolean
profiles. Its categories describe test scenarios, not reviewed labels or
expected outputs of a future rule engine. It is useful as reference material
for some abstract profiles only; it cannot provide evidence about message
content, Telugu understanding, or real-world accuracy.

## 1. Input design

### Indicator assessments

The future module should receive one assessment for each of these exact
indicator names:

- `urgency_indicator`
- `impersonation_indicator`
- `payment_request_indicator`
- `sensitive_information_request_indicator`
- `unsolicited_promotion_indicator`
- `expected_communication_indicator`

For a simple, dependency-free Python interface, accept a mapping keyed by
these names. The value for an assessed feature should be a strict Python
`True` or `False`, or an explicit `UNKNOWN` enum value. An omitted key
represents `MISSING`. The implementation should check `type(value) is bool`
for Boolean values rather than using truthiness: integers, strings such as
`"false"`, and other coercible values are not valid Boolean assessments.
`None` should not be overloaded to mean both missing and unknown.

For traceability, the design may pair an assessment with non-sensitive
metadata such as its source (for example, human-reviewed or extracted),
assessment time, and an optional safe reference. Metadata must not require
storing message content, personal details, credentials, codes, payment data,
or identifying URLs. An indicator means only that a cue was or was not
identified under the recorded assessment process; it does not certify the
underlying claim.

Validate the mapping before making any decision:

- Accept only the six documented keys. Reject misspelled or unexpected keys
  rather than silently ignoring them.
- Accept only strict Boolean values or the explicit unknown state.
- Preserve omitted keys as missing; do not fill them with `False`.
- Return a clear, typed validation error for malformed structures or values.
  Do not convert invalid input into an ordinary detection result.
- Keep feature extraction outside this pure decision module. If future
  extractors disagree or cannot assess an indicator, represent that state
  explicitly rather than hiding the disagreement.

### Context and evidence input

The indicators alone cannot substantiate the four outcomes. If the module is
to return outcomes other than `needs_review`, a future design must also define
a separate, validated context-evidence input. It should use explicit
assessment states and safe provenance, not free-form message text or an
unreviewed Boolean that claims a message is fraudulent.

Relevant evidence may include independently verified sender identity,
whether the communication or promotion was authorized or unwanted, and
specific substantiated evidence of deception or fraudulent intent. Each
assessment should distinguish supported, contradicted, and unresolved
evidence; record a non-sensitive basis and source; and permit conflicting
evidence to be represented rather than overwritten. These fields and their
review standard require approval before implementation. Do not invent
numeric scores, evidence thresholds, or certainty from the six indicators.

If no suitable contextual evidence is supplied, the module must not infer
that a communication is safe, spam, or a scam from the indicator map. The
decision should be `needs_review`.

## 2. Missing and unknown values

Keep the following states distinct in input validation, internal processing,
and explanations:

| State | Representation in the planned interface | Meaning and handling |
|---|---|---|
| **True** | Strict Python `True` | The indicator was assessed and the cue was identified. It is a warning or contextual cue, not proof of harm. |
| **False** | Strict Python `False` | The indicator was assessed and the cue was not identified. This is not proof of legitimacy or safety. |
| **Missing** | The indicator key is omitted | No assessment was supplied, the assessment was not run, or data was unavailable. Preserve as missing and report it as such. |
| **Unknown** | Explicit `UNKNOWN` enum value | An assessment was attempted but could not reliably resolve whether the cue is present. Preserve as unknown and report it as such. |
| **Invalid** | Any unsupported value or malformed input | The input violates the contract (for example, `"false"`, `0`, `None`, or an unsupported key). Reject with a clear validation error; do not silently coerce it or return a success-shaped classification. |

Missing and unknown values are not false and must not reduce concern or
support `legitimate`. For valid but incomplete or indeterminate assessments,
the outcome should normally be `needs_review`, with the affected names and
states included in the explanation. Invalid input is a validation failure,
not a `needs_review` detection result.

## 3. Outcome decision design

Use the four outcome identifiers from the safety specification and annotation
guidelines: `legitimate`, `spam`, `scam`, and `needs_review`. The module should
apply explicit contextual evidence requirements, not a feature count,
weighted score, or a truth table of Boolean combinations. No numeric
threshold is proposed here.

### `legitimate`

- Require evidence supporting the sender's authenticity and the
  communication's genuine, authorized purpose, with enough context to
  distinguish it from unwanted promotion or deception.
- An expected-communication indicator is not sender verification. Resolve
  relevant warning indicators and contradictions before assigning this
  outcome.
- Never infer legitimacy from all indicators being false, from no warnings
  being detected, or from missing/unknown inputs.
- If authenticity, purpose, or a material concern remains unresolved, return
  `needs_review`.

### `spam`

- Require contextual evidence that communication is unwanted or unsolicited
  promotion, and enough reviewed context to distinguish it from a deceptive
  or fraudulent attempt.
- An unsolicited-promotion indicator alone is insufficient to establish
  unwantedness or a spam outcome. A payment request or urgency does not
  establish fraud.
- If evidence supports deception or fraudulent intent, use `scam` rather
  than `spam`; if that distinction is unresolved, return `needs_review`.

### `scam`

- Require specific, explainable, sufficiently reliable contextual evidence
  that supports deception or fraudulent intent (for example, a substantiated
  false identity or claim used to obtain money, access, or sensitive
  information).
- The evidence and its safe source must be auditable by a human reviewer.
  A feature extractor's `impersonation_indicator`, any individual cue, any
  number of cues, and any combination of the six indicators are not
  sufficient evidence on their own.
- If evidence is unverified, conflicting, or insufficient, return
  `needs_review`; do not guess or present suspicion as proof.

### `needs_review`

- Use when context or evidence is insufficient, missing, unknown, ambiguous,
  or conflicting, including when a valid input has unassessed indicators.
- Treat this as a review state, not a finding of fraud and not a fourth
  training label.
- Explain what remains unresolved and recommend a safe next step. Do not
  request secrets or require the user to engage with the communication.

### Precedence and conflict handling

Do not silently prioritize a reassuring indicator over a warning one:
expected communication does not cancel impersonation, payment, or sensitive
information concerns. Likewise, warning indicators do not automatically
override reliable contradictory context or prove fraud. When material
evidence conflicts, or it is not clear which outcome's evidence requirements
are met, choose `needs_review`. A future implementation should encode this
policy explicitly and test it; it must not depend on accidental condition
ordering.

With only the six indicators and no separately approved contextual evidence
model, the safe default for an otherwise unclassified communication is
`needs_review`. The indicator map is for explaining cues and directing
verification, not for asserting the three conclusive classes.

## 4. Explanation design

Return a structured explanation alongside each valid outcome. Plan fields
should include:

- The outcome identifier.
- A complete indicator-state summary: detected (`True`), not detected
  (`False`), missing, and unknown. Do not omit absent or unresolved features
  in a way that could be read as assessed false.
- The contextual evidence used for the decision, with non-sensitive
  provenance or safe references. Never include raw message text, secrets,
  account details, payment data, or identifying URLs by default.
- A concise reason tied to the evidence requirements for the outcome.
  Explicitly distinguish an indicator that prompted caution from evidence
  that supports a conclusion.
- An uncertainty/limitations section. State when indicators cannot verify a
  sender, intent, or authenticity, and that absent indicators do not establish
  safety.
- A clear, safe recommendation. For `needs_review`, explain what independent
  verification or human assessment is appropriate. Recommend using contact
  details or channels obtained independently, and do not encourage replying,
  following links, or disclosing sensitive information.

Use stable reason codes or equivalent structured reason identifiers, with
human-readable wording generated consistently from those reasons and the
input states. Do not make confidence claims, display invented certainty, or
say that a result is guaranteed. An explanation should remain consistent with
the outcome and evidence; for example, it must not call a case verified
legitimate while also identifying unresolved sender authenticity.

## 5. Independent module design

When implementation is separately authorized, start with one small,
dependency-free module such as `backend/rule_based_detection.py`, plus focused
tests in `backend/tests/test_rule_based_detection.py`. Keep the module pure:
accept validated feature assessments and explicitly modeled contextual
evidence, return a typed result and explanation, and perform no I/O, model
loading, database access, web requests, or text extraction.

Suggested responsibilities within the single module:

- Input state and outcome types, plus strict validation.
- A pure decision function applying the approved evidence policy.
- Structured explanation construction from the same validated inputs and
  decision reasons.

Avoid adding an abstraction layer, dependency, configuration option, or
separate package until demonstrated requirements justify it. If the module
later grows, split types, decision logic, and explanation logic only while
preserving a small public interface and independent tests.

Keep it separate from:

- `backend/ml/predict.py` and the existing English SMS classifier and model
  artifacts.
- Dataset preparation, exports, training, and evaluation pipelines.
- FastAPI request models, routes, startup, and response schemas in
  `backend/main.py`.
- Frontend code and display behavior.
- OCR processing and extracted text handling.
- SQLite persistence and scan-history logic in `backend/scan_history.py`.

No import or call from those components should be added as part of this plan.
Any future integration requires a separately scoped change, explicit
compatibility review, and regression testing for existing behavior.

## 6. Testing plan

First test input validation and pure decision behavior independently. Tests
should assert both the outcome and the structured explanation, without
claiming empirical detection quality.

### Focused behavior cases

- **Each indicator individually:** Exercise true and false for each of the
  six fields. Confirm urgency alone, payment alone, impersonation alone, and
  a sensitive-information request alone cannot produce `scam`; confirm a
  promotion cue alone does not establish fraud or automatically prove
  unwantedness; confirm expected communication alone does not establish
  `legitimate`.
- **All indicators absent:** With every feature assessed false but no
  independently verified context, assert the result is not described as
  safe or automatically `legitimate`. Use `needs_review` unless the
  separately supplied evidence meets an approved outcome standard.
- **Missing and unknown inputs:** Test every field omitted and explicit
  unknown states, including mixtures with true and false. Ensure each state
  remains distinguishable in the result and explanation and is never
  coerced to false.
- **Invalid inputs:** Reject strings, integers, `None`, arbitrary objects,
  malformed mappings, misspelled keys, and unsupported extra keys. Assert a
  clear validation failure and that no classification result is returned.
- **Conflicting indicators/evidence:** Cover expected communication together
  with impersonation or sensitive-information concerns, and contradictory
  contextual evidence. Assert material unresolved conflicts lead to
  `needs_review`.
- **Ambiguous scenarios:** Test insufficient sender, authorization,
  recipient-preference, or intent context. Confirm review is used rather than
  a guessed class.
- **Expected communication with warning indicators:** Verify expectation
  does not erase warnings or bypass independent identity and request
  verification.
- **No unsupported scam classification:** Use property-style assertions
  across tested individual indicators and combinations: no Boolean feature
  profile, count, or combination without qualifying contextual fraud
  evidence may return `scam`.
- **Outcome evidence requirements:** Include supported contextual cases for
  legitimate, spam, and scam only after their evidence schema and review
  criteria are approved. Assert missing or contradictory evidence falls back
  to review.
- **Consistent explanations:** Check explanations list all six feature
  states, align with the returned outcome, explain unresolved evidence,
  include safe recommendations, and make no unsupported certainty or safety
  claim. Repeated evaluation of the same normalized input should produce
  stable reason codes and wording.

### Using the 93-row fixture

Use
[`synthetic_feature_test_cases.csv`](./synthetic_feature_test_cases.csv)
only as reference data for abstract combinations and coverage review. Do not
equate its `expected_test_category` with a production outcome: it has no
`scam` category, `potential_deception_or_fraud` is not a scam verdict, and
the rows do not contain contextual evidence needed to establish an outcome.
Do not infer rule behavior solely from the current fixture tests or modify
the fixture to make it appear to prove a rule.

Keep these validation activities separate:

1. **Fixture validation** checks the existing CSV schema, row count,
   provenance, and abstract scenario coverage.
2. **Rule behavior tests** exercise a future module with explicit, approved
   inputs and expected safe outcomes, including contextual evidence cases
   that the fixture does not contain.
3. **NLP language understanding evaluation** requires separate text data and
   language-specific evaluation. The fixture has no text and cannot measure
   Telugu-script, Romanized Telugu, code-mixed language understanding, or
   language identification.
4. **Real-world accuracy evaluation** requires a separate, safely collected,
   appropriately reviewed and representative evaluation set. Synthetic
   feature tests are not real-world accuracy evidence.

Report these results separately. Do not claim Telugu detection accuracy or
generalize synthetic fixture test results to deployed performance.

## 7. Integration risks and safeguards

| Risk | Safeguard |
|---|---|
| Feature cues are mistaken for verified facts or proof of fraud. | Label them as indicators in types, explanations, and documentation; require contextual evidence for conclusive outcomes. |
| Missing or failed extraction is treated as no cue. | Preserve explicit missing and unknown states end-to-end; reject invalid values and test absence semantics. |
| Expected communication suppresses a warning or guarantees safety. | Keep expectation independent from sender verification; test expected-plus-warning conflicts. |
| A score or combination silently creates a scam verdict. | Do not introduce unsupported weights or thresholds; require specific evidence of deceptive intent and test all Boolean profiles against the no-evidence boundary. |
| Spam and scam are conflated. | Require evidence of unwanted promotion for spam and evidence of deception for scam; when not distinguishable, defer to review. |
| Explanations overstate certainty or expose sensitive content. | Generate from structured reasons and safe references; prohibit raw sensitive details and make uncertainty explicit. |
| Synthetic fixture categories are treated as labels or accuracy results. | Keep fixture use limited to abstract reference/testing; explicitly separate rule, NLP, and real-world evaluation. |
| Importing rules changes the English SMS classifier or endpoint semantics. | Keep the module standalone and unreferenced by `main.py` and `ml/predict.py`; require separate integration approval and regression tests before any later wiring. |
| Rule results leak into scan history, OCR, or frontend behavior. | Do not connect persistence, OCR, routes, or UI in the module; review data retention and response contracts separately before any integration. |
| Policy changes silently alter classifications. | Version and review policy changes, test backward compatibility, and communicate any approved behavior change before integration. |

Future integration must preserve current ports, dependencies, configuration,
English classifier/model files, datasets and exports, API contracts, frontend
behavior, OCR behavior, and scan-history behavior unless a later, explicit
phase authorizes a narrowly scoped change.

## Intentionally not implemented in Phase 8.23

- No Python detection module, validator, result type, or rule logic.
- No API route, FastAPI schema, backend integration, frontend change, OCR
  integration, or SQLite scan-history change.
- No modification to the 93-row fixture or its existing tests.
- No change to the English SMS classifier, model artifacts, training or
  preparation pipeline, or dataset exports.
- No changes to ports, dependencies, configuration, or existing
  functionality.
- No synthetic message text, message collection, or model training.
- No numeric thresholds, verified-accuracy claims, or claim of Telugu
  detection accuracy.

This phase produces this planning document only. Any implementation or
integration requires a separate explicit phase.
