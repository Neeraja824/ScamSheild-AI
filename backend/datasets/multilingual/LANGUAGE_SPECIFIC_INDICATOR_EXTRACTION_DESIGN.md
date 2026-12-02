# Language-Specific Indicator Extraction Design

## 1. Design overview

Future indicator extraction should be one stage in a pipeline, not a
replacement for language identification, the existing English classifier,
or the standalone rule engine. Keep these responsibilities separate:

1. **Language identification** estimates whether the text is Telugu script
   (`te`), Romanized Telugu (`romanized_te`), Telugu-English mixed
   (`te_en`), English (`english`), or uncertain/unsupported. It describes
   the text as written; it does not decide whether any indicator is present.
   Mixed or ambiguous text must remain representable rather than being
   forced into a single-language result.
2. **Text normalization** derives a reversible-as-practical processing view
   for matching. Preserve the submitted original separately and do not treat
   normalization as translation, transliteration, or interpretation.
3. **Indicator extraction** examines the processing view and any explicitly
   approved, non-sensitive context. It returns a state for each of the six
   indicators plus safe, category-level reasons and uncertainty information.
   It does not decide whether the communication is legitimate, spam, or a
   scam.
4. **Rule-engine processing** is the existing standalone
   [`indicator_rule_engine.py`](../../ml/indicator_rule_engine.py), which
   accepts a mapping of strict Boolean values or `IndicatorValue.UNKNOWN`.
   It does not consume text or assess language. An extractor adapter, if
   separately approved later, must preserve unknown states and may omit an
   unassessed key; it must never convert uncertainty into `False`.
5. **Final classification** is a distinct, evidence-based decision stage.
   The current rule engine returns `needs_review` for valid indicator-only
   input. Indicators alone do not verify identity, intent, or authenticity
   and cannot establish a final class. The existing English SMS classifier
   is another separate assessment, not this pipeline's final stage.

Each stage should have an explicit contract, test boundary, and failure
state. Uncertain language or extraction must not be hidden by a downstream
stage.

## 2. Language-specific challenges

### Telugu script (`te`)

- Telugu script uses Unicode characters, so processing must preserve
  characters and combining marks correctly. Byte-oriented assumptions or
  ASCII-only tokenization would be unsuitable.
- A word or phrase may have spelling, inflection, spacing, or informal
  variation. Reviewed vocabulary would need to account for variants without
  assuming that one spelling is canonical or exhaustive.
- Word boundaries and punctuation may not align with assumptions derived
  from English whitespace tokenization. Punctuation, spacing, and script
  boundaries should be retained as useful evidence, not treated as guaranteed
  semantic boundaries.
- Messages may include English terms, abbreviations, numerals, or other
  scripts. Their presence does not automatically make a message English or
  Telugu-English mixed; language identification needs its own uncertainty
  handling.
- No current evidence establishes how well the project handles Telugu text.
  Unicode support is a technical requirement, not evidence of language
  understanding or detection quality.

### Romanized Telugu (`romanized_te`)

- A Telugu word can be written with multiple Latin-letter spellings.
  Transliteration is not standardized in the available project materials, and
  users may vary spellings within one message.
- Inconsistent transliteration makes exact phrase matching brittle. A match
  to one spelling should not be treated as exhaustive coverage, and a
  non-match must not be interpreted as evidence that an indicator is absent.
- English words can appear alongside Telugu written in Latin characters.
  Distinguishing ordinary English use from Telugu-language text requires
  language-aware review; Latin script alone cannot decide the language.
- Any future variant list needs fluent review and provenance. Automatically
  generating transliterations or treating variants as equivalent without
  review could introduce false matches or lose meaning.

### Telugu-English mixed text (`te_en`)

- A message can switch languages within a sentence or between clauses; the
  two languages may also be written in different scripts in the same message.
  A message-level language label alone may not describe which span supports
  an indicator.
- Partial translations, borrowed terms, and spelling variation can change
  how a phrase should be interpreted. Matching a translated fragment without
  its surrounding context can reverse or overstate its meaning.
- Language identification and indicator evidence may need span-level
  attribution, while the result remains one assessment per indicator.
  Unsupported spans or script combinations should produce uncertainty, not a
  confident negative.
- No code-mixed coverage or performance is established by the current
  project fixtures, which contain language metadata but no text.

### English (`english`)

- The existing English SMS classifier, model, vectorizer, predictions, and
  API behavior must remain unchanged.
- Any future English indicator extractor must be an explicitly separate
  assessment. It must not silently replace, relabel, override, or merge with
  the English classifier's `spam`/`legitimate` prediction or model
  probability.
- The English classifier's output is not equivalent to the six indicators
  and does not by itself establish a scam outcome. If results are shown
  together in a future, separately approved integration, their origins and
  meanings must remain distinct.
- There is no evaluated English indicator extractor in the current rule
  engine. Existing English classification does not establish one.

## 3. Indicator extraction design

An indicator is a possible communication cue, not a verified fact. Extraction
should assess contextual evidence, support span-aware interpretation where
feasible, and keep evidence provenance separate from the final indicator
state. The following descriptions specify what a future extractor may
consider; they are not executable rules or a vocabulary.

### `urgency_indicator`

- **Meaning:** Language that appears to convey time pressure, immediacy, or
  a limited time to act.
- **Contextual evidence:** A human-reviewed phrase or combination of language
  features that conveys pressure in its surrounding clause or message.
  Negation, quotation, reported speech, and discussion about urgency must be
  considered.
- **Must not trigger by itself:** A deadline, date, time, short message,
  punctuation, capitalisation, or a single urgency-associated token without
  context. Urgency does not establish deception or fraud.
- **Ambiguous cases:** Sarcasm, ordinary scheduling, a quoted warning, a
  service deadline, translation fragments, or unclear scope of the time
  reference.
- **Unknown / needs review:** Return unknown when the relevant language or
  context is unclear, a phrase is outside reviewed coverage, or the evidence
  cannot distinguish pressure from a routine time reference. A human review
  may resolve it with safe context.

### `impersonation_indicator`

- **Meaning:** A possible claim to represent or imitate another person,
  organization, or authority.
- **Contextual evidence:** A contextual identity claim or imitation cue that
  can be described without asserting that the identity is false. Sender
  verification is external evidence and is not supplied by text matching.
- **Must not trigger by itself:** A proper name, organization name, title,
  signature, brand-like term, or mention of a third party. A textual cue is
  not proof of impersonation.
- **Ambiguous cases:** A quoted conversation, forwarded content, a person
  describing an organization, a legitimate intermediary, or an identity
  claim with no way to verify who sent the message.
- **Unknown / needs review:** Return unknown when the speaker or claimed
  identity cannot be distinguished, the text is incomplete, or independent
  identity context is necessary. A text-only extractor must not report a
  verified identity or false identity.

### `payment_request_indicator`

- **Meaning:** A possible request for money, transfer, payment, or another
  payment action.
- **Contextual evidence:** A contextual request or instruction to make a
  payment, rather than a mere mention of money or a completed transaction.
  Preserve whether the text is asking, describing, refusing, or quoting.
- **Must not trigger by itself:** Currency symbols, amounts, account/payment
  terms, transaction notices, purchase discussions, or payment-related
  vocabulary without a request.
- **Ambiguous cases:** A payment question, refund discussion, invoice
  reference, negated request, quoted instruction, or an unclear actor or
  recipient.
- **Unknown / needs review:** Return unknown when the direction or intent of
  the payment reference is unclear or when extraction cannot distinguish a
  request from discussion. Payment alone is not evidence of fraud.

### `sensitive_information_request_indicator`

- **Meaning:** A possible request for credentials, authentication codes,
  personal information, or other sensitive information.
- **Contextual evidence:** A contextual request for the recipient to disclose
  or provide such information. Detect the request category without copying
  the requested value into output or logs.
- **Must not trigger by itself:** The presence of a number, code-like
  sequence, account term, personal identifier, security topic, or a statement
  that information was already provided.
- **Ambiguous cases:** Advice not to disclose information, a security
  discussion, a quoted request, a legitimate but context-dependent workflow,
  or text that names a category without asking for it.
- **Unknown / needs review:** Return unknown when the requested item or
  speech act cannot be safely distinguished, or when purpose, authorization,
  and channel materially affect interpretation. Do not solicit the sensitive
  value to resolve uncertainty.

### `unsolicited_promotion_indicator`

- **Meaning:** Possible promotional or advertising content that may be
  unwanted by the recipient.
- **Contextual evidence:** A promotional intent cue in the communication.
  Whether it was unsolicited or unwanted generally requires recipient or
  delivery context; message text alone cannot establish the recipient's
  preference.
- **Must not trigger by itself:** An offer, product/service mention, price,
  commercial vocabulary, or promotional phrasing without evidence of
  promotional intent and appropriate context. Promotion alone does not prove
  spam or fraud.
- **Ambiguous cases:** A requested recommendation, service notice, personal
  referral, transactional update, or promotion whose recipient preference is
  unknown.
- **Unknown / needs review:** Return unknown when promotional intent is
  unclear, or when unsolicitedness cannot be assessed because recipient
  preference or delivery context is unavailable. Keep text evidence and
  recipient-context evidence distinguishable.

### `expected_communication_indicator`

- **Meaning:** The recipient expected a communication of this general kind.
- **Contextual evidence:** A recipient-provided, non-sensitive assessment
  that the communication was expected. Text may refer to a prior interaction
  but cannot reliably establish the recipient's expectation.
- **Must not trigger by itself:** A message claiming it is expected, a
  reference to a prior conversation, an apparent transaction, or a
  recognizable sender name.
- **Ambiguous cases:** A partially expected interaction, an expected topic
  from an unverified sender, or a communication that differs materially from
  what the recipient expected.
- **Unknown / needs review:** If recipient context is absent, do not infer
  either expected or unexpected from message text alone; report unknown or
  leave the indicator unassessed. Expectation never verifies sender identity
  or overrides a warning.

## 4. Lightweight technical approach

The target is a Windows laptop with 4 GB RAM. Favor a local, dependency-light
prototype and bounded memory use; do not make a model choice or claim
performance before comparative evaluation.

| Candidate approach | Potential role | Limits and safeguards |
|---|---|---|
| Unicode-aware normalization | Prepare a matching view while preserving Telugu code points, punctuation, and script boundaries. | Normalization cannot resolve meaning, transliteration, or spelling variation. Retain the original separately and make transformations conservative and testable. |
| Small language-specific lexicons | Store reviewed cue phrases and known variants by language/script with provenance and review status. | Coverage is necessarily incomplete; exact matches are brittle and polysemous terms create false positives. Absence of a lexicon match is not a negative assessment. |
| Explainable pattern matching | Match reviewed phrases, local context, and simple structural patterns; return category-level reason codes rather than opaque scores. | Negation, quotation, scope, code switching, and informal grammar need contextual handling. Use an unknown/review state when a rule is not reliable. |
| Character-level features | Explore short character sequences or other compact script-aware features for spelling variation, particularly in Latin-script Telugu. | Character resemblance is not semantic understanding; cross-language overlap and spelling variants may mislead. Evaluate separately by language and script. |
| Optional lightweight statistical methods | Compare compact, local methods only if reviewed data is adequate and an interpretable baseline is insufficient. | Data sparsity, leakage, class imbalance, interpretability, and language-specific performance must be evaluated. Do not select or train a model in this design phase. |

Start future implementation with a transparent baseline and measure runtime,
memory, repeatability, and failure/unknown rates on the target environment.
Compare candidates against the same independently reviewed evaluation
protocol. Do not add a large transformer, cloud inference, or a new dependency
as a shortcut for missing evidence or vocabulary.

## 5. Normalization and transliteration

- **Telugu Unicode:** Preserve the original code-point sequence unchanged.
  A derived processing view may apply Unicode canonical normalization (such
  as NFC) consistently. Avoid compatibility folding that could erase
  distinctions unless a specific transformation is justified and tested.
  Handle combining marks and Telugu script characters with Unicode-aware
  operations rather than ASCII-only logic.
- **Repeated characters and spelling variation:** Do not collapse repeated
  characters indiscriminately; repetition may affect emphasis or meaning.
  Any bounded repeat reduction should retain the untouched original,
  record the transformation, and be evaluated against reviewed examples.
  Prefer reviewed variant entries over broad rewrite rules.
- **Romanized Telugu variants:** Do not implement transliteration in this
  phase. A future design may record reviewed Latin-script variants and their
  provenance, but must not assume a single standard spelling or rewrite the
  source text to a guessed Telugu form.
- **Code-mixed text:** Preserve script changes, punctuation, and token
  boundaries. Do not translate spans or normalize all text as if it were
  English. Keep language/span estimates separate from indicator evidence.
- **Original and processing data:** Keep the original text separate from a
  transient normalized representation. Do not mutate the source or use
  normalized text as a replacement in user-visible output or history.
- **Avoid destructive normalization:** No removal of negation, punctuation,
  diacritics/marks, or meaningful spacing without evidence that it is safe.
  Every transformation should be documented and tested for idempotence,
  repeatability, and preservation of relevant context.

## 6. Confidence and uncertainty

Use explicit states; do not represent all outcomes as Booleans:

- **Detected:** Sufficient reviewed evidence for the extractor to report the
  specific cue, with a category-level reason. This is not proof of harm.
- **Not detected:** The relevant text/context was assessed within a defined,
  reviewed coverage scope and no supporting cue was found. This is not proof
  of safety or the cue's absence outside that scope.
- **Unknown:** Assessment was attempted but could not resolve the cue, for
  example because of ambiguous meaning, unsupported language, incomplete
  context, or a conflicting reading.
- **Ambiguous:** Material interpretations remain plausible. Preserve the
  ambiguity and review reason in the extractor result; at the current
  rule-engine boundary, map it to `IndicatorValue.UNKNOWN`, not `False`.

An unassessed indicator is distinct from an attempted-but-unknown assessment.
The existing rule-engine contract supports an omitted key for missing and
`IndicatorValue.UNKNOWN` for unknown. Do not invent confidence thresholds or
map a numeric score to a Boolean without separate evidence and approval.
Extractor-specific confidence, if later justified, must not erase the
four-state meaning or imply calibrated probability.

## 7. Explainability and privacy

Future explanations should identify the indicator category and a concise,
non-sensitive reason code or description (for example, the type of contextual
cue considered), not repeat the message or expose matched private spans.

- Never include OTPs, phone numbers, account or payment details, credentials,
  personal identifiers, identifying URLs, or raw message excerpts in
  explanations, logs, metrics, or persisted history.
- Do not interpolate message content into a reason. Redact sensitive values
  before any necessary internal diagnostic representation, and prefer not
  to retain matched spans at all.
- Keep original text out of persistent storage unless a separately approved
  collection purpose, consent, retention period, and access policy require
  it. The extractor itself should not create a message archive.
- Record only the minimum non-sensitive assessment metadata needed for
  traceability, such as language state, indicator state, safe reason code,
  extractor/rule version, and whether human review is needed.
- Ensure uncertain and unsupported cases are explained without blame or
  unsupported claims. A warning indicator is not an accusation or verdict.

## 8. Testing strategy

Plan focused, isolated tests before any future integration:

- **Telugu Unicode handling:** Valid Unicode decoding, canonical normalization
  behavior, combining marks, script-aware boundaries, punctuation, and
  round-tripping/preservation of the original.
- **Romanized spelling variation:** Reviewed variants, unrecognized variants,
  ambiguous Latin-script text, and assurance that a miss does not become a
  confident negative.
- **Telugu-English code mixing:** Switching within a message, mixed scripts,
  partial translation, language uncertainty, and span/context attribution.
- **English regression:** Capture existing English classifier and API
  behavior as a baseline; verify the extractor remains separate and cannot
  change predictions, model artifacts, or response semantics.
- **Negation and contextual ambiguity:** Contrast affirmative, negated,
  quoted, reported, hypothetical, and incomplete contexts using reviewed,
  privacy-safe test material.
- **False-positive scenarios:** Exercise ordinary mentions, names, dates,
  numbers, commercial references, security discussions, and text that
  describes rather than requests an action.
- **Missing or unknown indicators:** Test all states, partial assessments,
  unsupported language, extraction failure, and ambiguity. Assert unknown
  is never converted to false and missing remains distinguishable.
- **Privacy-safe explanations:** Assert outputs do not contain raw content,
  secrets, identifiers, payment details, or sensitive spans, including on
  error paths.
- **Repeatability and performance:** Same input and version yield stable
  states and reasons; measure bounded latency and memory on the target
  Windows/4 GB environment and test repeated calls without requiring a
  network.

Use only approved, consented, anonymized text for semantic evaluation.
Synthetic feature fixtures such as
[`synthetic_feature_test_cases.csv`](./synthetic_feature_test_cases.csv)
contain abstract Boolean profiles and language metadata, not message text.
They can exercise a future structured rule-engine boundary but cannot test
Unicode, language identification, spelling variation, contextual meaning,
code mixing, or human language understanding. Passing those tests proves
neither Telugu capability nor real-world accuracy.

## 9. Integration boundaries

If separately authorized, a future extractor could return structured
per-indicator assessments, language identification state, safe reason codes,
and extractor provenance. A narrow adapter could provide the standalone
rule engine a mapping of strict `True`/`False` values and
`IndicatorValue.UNKNOWN`, preserving any unassessed key as missing. Ambiguous
extraction must map to unknown, not false. The extractor should not pass free
text or sensitive content to the rule engine.

No such adapter or integration is part of this phase. Any later integration
must preserve:

- The existing English classifier, its model and vectorizer, their
  predictions, and the distinction between its binary labels and indicator
  review states.
- Current API endpoints, request/response behavior, validation, and error
  semantics.
- Current frontend behavior and response validation.
- OCR behavior and its current flow; no claim of Telugu OCR capability.
- SQLite scan-history schema, retained fields, and current behavior.
- Existing ports, dependencies, and configuration.

The current engine is standalone, returns `needs_review` for valid
indicator-only inputs, and does not read text. No outputs should be silently
merged into the English classifier or persisted as existing risk levels.
Any future API, UI, OCR, history, or classifier integration needs its own
approved contract, privacy review, and regression tests.

## 10. Risks and prerequisites

Implementation should not begin until the following are addressed:

- Reviewed, language-specific vocabulary and variants, with fluent reviewer
  sign-off, scope, and provenance.
- Genuine, consented, anonymized data collected under the project's
  contributor and privacy safeguards; do not solicit unredacted messages.
- Human-reviewed examples, with independent review and unresolved cases
  retained as `needs_review`.
- Independent evaluation for Telugu script, Romanized Telugu,
  Telugu-English mixed text, and any English indicator extraction, with
  separate reporting by language/script and no unsupported performance
  claims.
- A clear, tested policy for unknown, missing, ambiguous, unsupported, and
  conflicting text/context.
- Privacy tests, data minimization and retention decisions, explanation
  redaction, and English/application regression tests before integration.
- Evidence that the chosen lightweight approach is suitable for the target
  laptop; do not assume resource suitability or language performance.

Principal risks are false positives from polysemy or broad matching, false
negatives from spelling and coverage gaps, misidentified language in Latin
script, meaning loss during normalization, and downstream systems treating
unknown as absent. The design mitigates these risks with scoped matching,
explicit uncertainty, human review, and separated evaluation, but does not
eliminate them.

## 11. Recommended implementation phases

These are future phases only; none begins here.

1. **Approve contracts and annotation policy.** Specify language/span
   identification states, indicator definitions, contextual-only fields,
   unknown/ambiguous semantics, safe reasons, and privacy boundaries.
   Independently verify the six indicator definitions with fluent reviewers.
2. **Build a reviewed vocabulary and test protocol.** Gather only
   consented, anonymized, human-reviewed material under project policy.
   Document language-specific variants and disagreements; keep the material
   separate from synthetic feature fixtures and existing English training
   data.
3. **Prototype normalization in isolation.** Test Unicode-safe processing,
   preservation of the original, code-mixed boundaries, and a documented
   non-destructive transformation set. Do not add transliteration by
   assumption.
4. **Evaluate a transparent extraction baseline.** Implement only after
   separate authorization. Start with small reviewed lexicons and explainable
   patterns; emit detected/not-detected/unknown/ambiguous with safe reasons.
   Compare any optional compact statistical method only if data supports
   evaluation.
5. **Run independent language-specific evaluation.** Assess extraction
   errors, uncertainty, false-positive scenarios, repeatability, privacy,
   and target-device resource use. Review failures with qualified language
   reviewers; do not infer performance from synthetic feature profiles.
6. **Define and test a standalone rule-engine adapter.** Preserve strict
   value types, unknown versus missing, and `needs_review` behavior. Keep the
   adapter separate from application paths until approved.
7. **Consider integration in separate approvals.** Only after the
   extractor, evaluation, privacy, and interface contracts are accepted,
   review API/frontend/OCR/history changes independently and run complete
   English and application regressions. Preserve existing behavior.

## 12. Final design decision

**READY WITH CONDITIONS**

This document defines a conservative, explainable design boundary suitable
for planning a future isolated prototype: language identification,
normalization, extraction, rule-engine processing, and final classification
remain separate; each indicator has explicit contextual limits; uncertainty
is preserved; and English classification and application integration are
protected.

This decision is not evidence that an extractor exists, that any language is
understood or detected accurately, or that a model has been selected. The
repository's synthetic feature fixture contains no text, the current rule
engine does not assess language, and the integration audit finds no
language-specific extractor or independent evaluation. Implementation is
conditional on reviewed vocabulary, genuine consented anonymized data,
human-reviewed examples, independent language-specific evaluation, explicit
unknown/ambiguous handling, privacy and regression tests, and a separately
approved integration plan. Until those prerequisites are met, no Telugu
detection accuracy or deployment readiness should be claimed.
