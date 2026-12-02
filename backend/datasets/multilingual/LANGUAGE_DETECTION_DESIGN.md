# Language Detection Design

## 1. Language detection objectives

Future language identification should precede language-specific indicator
extraction so an extractor can select the appropriate reviewed vocabulary,
script handling, and interpretation policy. If language or script is
uncertain, the extractor must be able to defer rather than apply an
English-only or otherwise unsupported interpretation.

Language identification answers **what language or script evidence is present
in the text as written**. Scam classification asks whether a communication is
legitimate, unwanted promotion, deceptive, or unresolved based on appropriate
evidence and context. A language code is not a safety assessment, a label, or
evidence of intent. It must not be used to infer any of the six communication
indicators or a scam outcome.

Keep the stages independent: language identification, any text
normalization, language-specific indicator extraction, standalone
rule-engine processing, and any final classification must have separate
contracts and tests. The current rule engine accepts structured indicator
states only and does not identify a language.

## 2. Supported language categories

The future detector should return exactly one compact code from `te`,
`romanized_te`, `te_en`, `english`, or `unknown`. A safe explanation may
describe the evidence type and uncertainty without quoting message text.

| Code | Definition | Evidence that may support it |
|---|---|---|
| `te` | Telugu-language content primarily written in Telugu script. | Telugu-script letters occurring in meaningful linguistic content, supported by the message's content and reviewed language examples. Latin terms, digits, or symbols may also occur without making the message mixed. |
| `romanized_te` | Telugu-language content written primarily with Latin/English letters, without substantial English code-mixing. | Reviewed evidence that Latin-script tokens or phrases express Telugu, including known transliteration variants and sentence context. Latin script alone is insufficient. |
| `te_en` | Telugu and English both contribute meaningful content in one message, whether Telugu is written in Telugu script or Latin letters. | Evidence for both languages in context, including language switches or interleaved spans. The script combination alone is insufficient. |
| `english` | English-language content without substantial Telugu. | Reviewed English lexical and contextual evidence in informative text. Latin letters alone or a few generic terms do not establish English. |
| `unknown` | Insufficient or conflicting evidence, non-linguistic content, or a language outside supported scope. | Very short or ambiguous text, only numbers/URLs/symbols, unsupported script/language, or unresolved disagreement between plausible readings. |

These are operational categories for future detection, not a claim that every
message can be assigned reliably. Human review remains appropriate where
evidence does not support a clear category.

## 3. Telugu script identification

The Unicode Telugu block is U+0C00–U+0C7F. A future script-aware detector
may use Unicode properties or this block as a coarse signal that Telugu
script characters are present. This identifies script presence only; it does
not identify the language of the entire message.

- Do not infer `te` from one Telugu-block character. That character could
  appear in a name, fragment, accidental input, or mixed-language text.
  Evaluate the amount and linguistic role of Telugu-script content in
  context; no numerical cutoff is established here.
- A message containing both Telugu-script and Latin-script letters may be
  `te`, `te_en`, or `unknown`. Determine whether Latin spans are meaningful
  English, borrowed terms, names, abbreviations, or non-linguistic tokens
  before deciding.
- Digits, punctuation, emojis, symbols, and whitespace are not evidence of
  Telugu or English by themselves. Exclude them from any language-evidence
  denominator while preserving them in the original text and contextual
  analysis.
- Very short messages may contain too little linguistic evidence for a
  defensible decision. Return `unknown` rather than extrapolating from one
  character or token.
- Messages containing only numbers, URLs, punctuation, emojis, or other
  non-linguistic content should be `unknown` unless separate, reviewed
  linguistic evidence is available. A URL's domain or path must not be
  treated as proof of the surrounding message's language.
- Preserve the original Unicode sequence. A derived view may use
  well-tested canonical Unicode normalization, such as NFC, while keeping
  the original unchanged. Do not remove marks or apply compatibility
  transformations without language-review evidence. Normalization can make
  equivalent representations consistent but cannot identify meaning.

Telugu-script detection should therefore be a piece of evidence in a
language decision, not a complete language detector.

## 4. Romanized Telugu identification

Romanized Telugu is Telugu written using Latin/English letters. There is no
single spelling that can be assumed to cover how people transliterate Telugu.
The same word may have multiple spellings, and spellings may vary within a
message.

- A future detector may consider reviewed transliteration variants and
  surrounding token or sentence context. A match to a reviewed variant is
  evidence, not proof; a non-match does not establish English.
- English words may occur within Romanized Telugu. If English is only
  incidental or borrowed, the message may remain `romanized_te`; if both
  languages contribute meaningful content, `te_en` may be appropriate.
  These distinctions require reviewed examples and contextual interpretation.
- Some common short forms or words may be valid in both English and
  Romanized Telugu. Token-level matches without surrounding context cannot
  reliably distinguish them.
- Do not invent a definitive vocabulary or infer language from informal
  spelling patterns alone. Any lexicon needs fluent review, documented
  provenance, known limitations, and a process for recording ambiguity.
- Short Latin-script messages with only common or ambiguous words may not
  contain enough evidence. Use `unknown`; do not silently default to English
  merely because the script is Latin.

Automatic transliteration is not required for identification and must not be
assumed as a normalization step. The submitted script should remain intact.

## 5. Telugu-English mixed text identification

`te_en` should represent messages in which both Telugu and English make a
meaningful contribution. Telugu may be in Telugu script or Romanized; English
may appear in Latin script alongside Telugu in either form.

- **Telugu and English within one message:** Assess language evidence across
  the message and, where useful, identify language spans internally. Do not
  assign `te_en` merely because an English name, acronym, product term, or
  isolated borrowed word appears.
- **Telugu script mixed with English:** The presence of Telugu-block
  characters and Latin characters is a useful script profile, not sufficient
  proof of two languages. Latin content could be names, numbers, links,
  abbreviations, or Romanized Telugu.
- **Romanized Telugu mixed with English:** Both languages use Latin letters;
  script counts cannot distinguish them. Context and reviewed language
  examples are needed. If those remain inconclusive, use `unknown`.
- **Code switching:** Language may switch within a sentence, clause, or
  message. A message-level output can still be one category, but a future
  detector should retain enough internal evidence to explain that meaningful
  spans supported both languages without exposing the spans in user-facing
  explanations.
- **Partial translations and borrowed terms:** A translated fragment,
  shared vocabulary, or borrowing can resemble another language. Consider
  the surrounding text; do not treat an isolated match as conclusive.
- **Unresolvable cases:** If it is unclear whether one language is
  substantive, whether text is Romanized Telugu or English, or whether the
  message contains enough linguistic material, return `unknown` and allow
  fluent human review.

## 6. English identification

Identify English conservatively from informative language content and
context, not from Latin script alone. Generic tokens, names, acronyms, digits,
URLs, or a short ambiguous fragment do not establish `english`. If the
evidence could plausibly be Romanized Telugu or another unsupported
language, return `unknown` unless reviewed context resolves the ambiguity.

The existing English SMS classifier must remain unchanged. Future language
identification must not silently replace its predictions, retrain it, alter
its vectorizer or model, or override the classifier's output or confidence.
The classifier's `spam` or `legitimate` prediction is not a language code,
and its English training scope does not turn language identification into
scam classification. Any future system that exposes both assessments must
keep their sources and meanings distinct and must require separate approval
for integration.

## 7. Lightweight technical approaches

The target environment is a Windows laptop with 4 GB RAM. The options below
are candidates for future comparison, not a selected implementation.

| Approach | Potential use | Limitations and safeguards |
|---|---|---|
| Unicode script-range analysis | Detect presence of Telugu-block characters; describe script composition cheaply and deterministically. | Detects script, not language. A single character, mixed script, names, or fragments can mislead. |
| Character ratios | Summarize the relative presence of Telugu, Latin, and other letters after excluding non-letter content. | Ratios cannot distinguish English from Romanized Telugu, and no thresholds are justified. Do not select thresholds without reviewed evaluation. |
| Small reviewed language lexicons | Provide evidence for Telugu-script and Romanized Telugu tokens and common English words, with variant/provenance tracking. | Vocabulary is incomplete, ambiguous, and spelling-sensitive. Lack of a match must not force `unknown` to a false language decision or create a confident English fallback. |
| Explainable token matching | Combine script features with reviewed word or phrase evidence and concise reason codes. | Shared/common words, code switching, morphology, transliteration variants, and short text remain difficult. Preserve uncertainty and make rules auditable. |
| Lightweight statistical methods | Compare compact local methods if sufficient reviewed, representative data becomes available. | Requires careful separation and language-specific evaluation; risks include sparse data, leakage, bias, opacity, and unsupported confidence. No model is selected or trained in this design phase. |

A reasonable future baseline to evaluate is a deterministic cascade that
first separates linguistic from non-linguistic content, uses Unicode script
analysis as evidence, and then considers reviewed language evidence for Latin
spans. The final choice must be evidence-driven; the cascade is not approved
as a detector until independently evaluated. Avoid large transformer models
and cloud APIs. Do not add a dependency solely to avoid defining and
evaluating uncertainty.

## 8. Uncertainty and decision policy

Use the following qualitative policy; do not invent numerical thresholds:

- **High evidence:** If reviewed evidence consistently supports one
  category and no material contradictory language evidence remains, return
  that category with a compact, safe explanation. “High evidence” is a
  design description, not a calibrated probability or guarantee.
- **Mixed evidence:** If meaningful Telugu and English are both supported,
  return `te_en`. If the evidence instead reflects names, symbols, fragments,
  or uncertain language spans, return `unknown` rather than forcing a mixed
  label.
- **Insufficient text:** Empty, very short, or ambiguous content without
  enough informative language evidence returns `unknown`. Do not infer
  English from the use of Latin letters alone.
- **Unsupported language:** Text that appears to use a language outside the
  supported categories returns `unknown`; do not map it to the nearest
  supported language.
- **URLs, numbers, emojis, and non-linguistic content:** These do not
  independently identify a language. If there is no informative language
  evidence beyond such content, return `unknown`.
- **Contradiction or disagreement:** When evidence supports multiple
  incompatible readings and the distinction cannot be resolved, return
  `unknown` and preserve a safe reason code such as `mixed_or_ambiguous`.

Never silently coerce `unknown` into `english`, or reinterpret it as evidence
that a language-specific indicator is absent. Any downstream extractor must
receive the uncertainty explicitly and preserve it in its own assessment.

## 9. Privacy and explainability

Return a compact language code and a safe explanation based on evidence
types, for example, that script evidence was insufficient or that language
evidence was mixed. Do not repeat text excerpts or matched tokens.

- Do not store original messages solely to support language identification.
  Keep processing in memory where feasible and follow existing approved
  retention policy if a future workflow has a separately justified data need.
- Do not expose personal information, phone numbers, OTPs, credentials,
  account/payment details, names, identifying URLs, or matched private spans
  in explanations, logs, metrics, or detection history.
- Prefer output limited to the language code, stable reason code(s), and
  non-sensitive detector/version metadata. Explanations should not imply
  certainty beyond the evidence or make safety/classification claims.
- Make the method deterministic for a fixed input, configuration, and
  version. Document the Unicode handling, script ranges, vocabulary version,
  decision order, and unknown cases so assessments can be audited and
  reproduced.
- Review logging and error paths so that failures do not return or persist
  raw input.

## 10. Testing strategy

Future tests should isolate language identification from indicator extraction
and classification, and use only approved, consented, anonymized text for
semantic judgments.

- **Telugu script:** Telugu-block characters in meaningful text, irrelevant
  isolated characters, Telugu with Latin names/terms, and script boundaries.
- **Romanized Telugu spelling variation:** Multiple human-reviewed
  transliteration spellings, unrecognized variants, and uncertainty when
  coverage is insufficient.
- **Telugu-English code mixing:** Telugu script with English spans,
  Romanized Telugu with English spans, switching within a message, borrowed
  terms, and cases where the distinction is unclear.
- **English:** Informative English text, English with names/numbers/URLs,
  Latin-only ambiguity, and regression checks proving the existing classifier
  remains unchanged.
- **Short messages:** Very short unambiguous and ambiguous content; assert
  `unknown` when evidence is insufficient.
- **Empty input:** Verify the detector contract explicitly handles empty
  input as `unknown` (or reports a documented input validation error without
  inventing a language result).
- **URLs and numbers only:** Assert no language is inferred from non-linguistic
  content alone.
- **Emojis and punctuation:** Test mixtures with language-bearing text and
  content containing only symbols/emojis; do not count them as language
  evidence.
- **Unsupported scripts:** Include script/language content outside supported
  categories and ensure the result is `unknown`, not a forced supported
  label.
- **Unicode normalization:** Test canonical-equivalent representations,
  preservation of original input, combining marks, repeatability, and absence
  of destructive transformations.
- **Ambiguous words:** Review and test tokens shared by English and
  Romanized Telugu, and ensure isolated ambiguous matches do not force
  English or Telugu.
- **Repeatability and performance:** Same input and detector version produce
  stable codes/reasons; measure bounded runtime and memory on the target
  Windows/4 GB environment without network access.

The 93-row
[`synthetic_feature_test_cases.csv`](./synthetic_feature_test_cases.csv)
contains abstract indicator profiles and language metadata, not language
samples. It can test structured rule-engine behavior but cannot test script
detection, language identification, transliteration ambiguity, code
switching, or language accuracy. Passing those fixture tests would not
validate a language detector.

## 11. Future integration boundary

If separately approved, a future detector could return a validated language
code (`te`, `romanized_te`, `te_en`, `english`, or `unknown`), safe reason
codes, and non-sensitive version metadata. A future indicator extractor
could use that code to select reviewed language-specific resources. If the
code is `unknown`, unsupported, or ambiguous, the extractor should preserve
uncertainty and avoid language-specific guesses.

No integration is performed here. Any future integration must preserve:

- The existing English classifier, its vectorizer and model, and their
  current predictions and behavior.
- Current API behavior and request/response contracts.
- Existing frontend behavior.
- The URL scanner and its independent purpose.
- OCR behavior, including the current English OCR flow; no Telugu OCR
  capability is implied.
- SQLite scan-history schema and behavior.
- Existing ports and configuration.

The language code must not silently replace or override an English classifier
result, determine a scam label, or be persisted through existing history
fields without a separately approved schema and privacy review. Any future
endpoint, UI, OCR, history, or model integration requires its own scope,
contracts, and regression tests.

## 12. Risks and prerequisites

Before implementation, obtain or define:

- Reviewed language samples covering Telugu script, Romanized Telugu,
  Telugu-English code mixing, English, short/ambiguous inputs, and unsupported
  languages.
- Genuine consented and anonymized data under the contributor guidance;
  do not solicit unredacted messages.
- Qualified human verification, with independent review where practical and
  disagreements retained as unresolved rather than forced into a category.
- Independent language-specific evaluation, with clear scope and limitations
  for each category and script form.
- Explicit `unknown` behavior for empty, ambiguous, unsupported, and
  non-linguistic content.
- English regression tests protecting the current classifier, vectorizer,
  model, and API behavior.
- Privacy review covering retention, logging, explanations, data flow, and
  access.

The existing
[`prepare_multilingual_dataset.py`](../../ml/prepare_multilingual_dataset.py)
contains `contains_telugu_script`, a coarse U+0C00–U+0C7F character-presence
check, plus metadata consistency checks for recorded labels and script
presence. The collection validator also restricts submitted language labels
to the four current supported categories. These are dataset validation
utilities, not message-level language identification: they do not distinguish
Romanized Telugu from English, assess code-mixed meaning, emit `unknown`, or
provide evaluated language predictions. No standalone language detector was
found in the inspected project paths.

Major risks include false language assignments from shared words, insufficient
Romanized Telugu coverage, overinterpreting one script character, short
texts, code switching, unsupported languages, and normalization that erases
useful distinctions. Lightweight methods may reduce resource demands but do
not eliminate these language-evidence risks.

## 13. Recommended implementation phases

These are future phases only; none begins here.

1. **Approve definitions and output contract.** Confirm the five language
   codes, evidence needed for `te_en`, unknown-state behavior, explanation
   fields, and separation from scam classification and indicator extraction.
2. **Prepare reviewed evaluation material.** Obtain genuine consented,
   anonymized samples with human-verified language/script labels, source
   lineage, and unresolved/unsupported cases represented explicitly.
3. **Implement and test Unicode/script evidence in isolation.** Only after
   separate authorization, test Telugu block handling, original-text
   preservation, normalization, and non-linguistic content without claiming
   full language identification.
4. **Compare explainable Latin-script evidence approaches.** Evaluate
   reviewed lexicons, token context, and optional lightweight local methods
   for Romanized Telugu, English, and code-mixing. Do not assume a definitive
   vocabulary, transliteration, or numerical cutoff.
5. **Run independent evaluation and resource checks.** Report errors,
   unknown rates, ambiguity, and limitations separately by language and
   script; measure repeatability and resource use on the target Windows
   laptop. Do not use feature-only synthetic fixtures as language evidence.
6. **Design a separate extractor handoff.** Define how the language code and
   unknown state select or decline language-specific indicator resources;
   preserve existing rule-engine input semantics.
7. **Consider application integration separately.** Only after evaluation,
   privacy review, and explicit approval, scope any API/frontend/OCR/history
   changes and run English and application regressions without altering
   existing behavior.

## 14. Final design decision

**READY WITH CONDITIONS**

The category definitions, evidence boundaries, qualitative unknown policy,
privacy considerations, testing plan, and future integration boundary are
specified well enough to guide a separately authorized prototype.

The project does not currently have a message-level language detector or
independent evaluation for these categories. Existing dataset checks provide
coarse script-presence and label-consistency validation only. Romanized
Telugu and code-mixed text remain especially dependent on reviewed samples
and human verification. No category's identification quality is established
by this design, and implementation readiness depends on reviewed samples,
consented anonymized data, human verification, independent language-specific
evaluation, robust `unknown` handling, English regression tests, and privacy
review.
