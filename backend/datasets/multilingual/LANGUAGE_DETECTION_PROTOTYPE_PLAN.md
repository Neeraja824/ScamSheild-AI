# Language Detection Prototype Plan

## 1. Prototype architecture

Plan a small, pure, standalone detector that accepts one text value and
returns a structured language assessment. It must not import or call the
English SMS classifier, the indicator rule engine, API routes, OCR, scan
history, or frontend code.

The future processing stages should be explicit and ordered:

1. **Input validation:** Accept text only, reject unsupported input types
   clearly, and handle empty or whitespace-only text as an explicit
   `unknown` result. Bound input length consistently with the eventual
   caller's contract; do not truncate silently.
2. **Unicode/script inspection:** Inspect Unicode characters without
   modifying the original. Identify Telugu-block, Latin-letter, other
   script, and non-linguistic character evidence. Digits, punctuation,
   emojis, symbols, and URLs must not count as language evidence by
   themselves.
3. **Telugu-script evidence analysis:** Assess whether Telugu-script
   characters occur as meaningful linguistic content, rather than treating
   any single Telugu-block character as proof of message language.
4. **Romanized Telugu evidence analysis:** Compare Latin-script linguistic
   tokens with a small, human-reviewed vocabulary of Telugu transliteration
   variants and their context. Preserve ambiguity where variants overlap
   with English.
5. **English evidence analysis:** Consider reviewed English token evidence
   and context conservatively. Latin characters, names, common terms, and
   short fragments alone are insufficient.
6. **Mixed-language decision:** Decide whether evidence supports meaningful
   Telugu and English contributions in the message, whether Telugu is in
   Telugu script or Romanized form. Script mixing alone is not proof of
   language mixing.
7. **Uncertainty handling:** Resolve competing signals conservatively.
   Unsupported language, insufficient content, ambiguous words, or
   conflicting evidence produces `unknown`, not a forced supported label.
8. **Structured output:** Return a compact code, detection status, safe
   explanation code, script evidence, and uncertainty reason. Do not return
   input text, matched tokens, or sensitive spans.

Each stage should be deterministic and separately testable. Language
identification describes language/script evidence; it does not identify
scams, establish message intent, extract communication indicators, or decide
whether a message is safe.

## 2. Detection strategy

Use the following approaches as candidates for evaluation, not as a final
selected method. No definitive vocabulary or numerical confidence threshold
is proposed.

| Candidate evidence | Potential contribution | Limitations |
|---|---|---|
| Telugu Unicode script ranges | The Telugu Unicode block U+0C00–U+0C7F can identify Telugu-script character presence cheaply. | Script presence is not language understanding. A single character, a name, a fragment, or mixed-language text cannot establish the message-level category. |
| Character ratios | Relative Telugu, Latin, other-script, and non-letter counts can help describe script composition. | Ratios cannot distinguish English from Romanized Telugu, and fixed cutoffs would be unsupported without reviewed evaluation. |
| Small reviewed Romanized Telugu vocabulary | Human-reviewed transliteration variants can provide positive evidence for Telugu written in Latin script. | Spellings vary, vocabulary is incomplete, and words can overlap with English. No match is not proof of English; an ambiguous match should not force Telugu. |
| English vocabulary evidence | Reviewed English terms and contextual token evidence may support `english` or the English portion of `te_en`. | Common words, names, abbreviations, and short phrases are ambiguous. Presence of Latin text is not enough. |
| Mixed-script evidence | Co-occurring Telugu and Latin letters can flag a message for mixed-script review or analysis. | Different scripts do not necessarily mean different languages; Latin spans may be names, URLs, numbers, abbreviations, or Romanized Telugu. |
| Optional lightweight statistical approach | A compact local method could be compared if enough reviewed, representative samples exist and rules are insufficient. | Data sparsity, language imbalance, leakage, limited interpretability, and uncalibrated confidence are risks. Do not train or select a model in this planning phase. |

A reasonable candidate baseline is an explainable cascade: validate and
separate linguistic content from symbols; collect script evidence; use
reviewed Telugu and English lexical evidence in context; decide whether both
languages contribute meaningfully; otherwise return `unknown` when the
signals are insufficient or conflict. This is a proposal to evaluate, not a
final method choice.

## 3. Romanized Telugu vocabulary preparation

Prepare any vocabulary only in a separately authorized future phase:

1. **Collect safely:** Obtain spelling variants only from permitted,
   consented sources under the contributor guidance. Prefer appropriately
   redacted and reviewed material. Do not collect private messages without
   authorization or retain unredacted originals.
2. **Minimize content:** Extract only the language evidence needed for a
   candidate term or variant. Exclude names, phone numbers, OTPs, account
   details, identifying URLs, and private message content. If safe
   minimization is uncertain, discard the candidate.
3. **Verify with people:** Have qualified Telugu reviewers verify that each
   candidate represents Telugu written in Latin characters and record
   uncertainty or disagreement. A single reviewer or automatic
   transliteration is not sufficient validation.
4. **Record safe provenance:** Track a non-identifying source/reference,
   language category, reviewer state, variant relationship where known, and
   vocabulary version. Provenance must not identify a contributor or retain
   the original private message.
5. **Represent ambiguity:** Mark variants that can also be English or have
   unresolved interpretations as ambiguous. Do not use an ambiguous term
   alone to decide `romanized_te`, `english`, or `te_en`.
6. **Version and review changes:** Review additions, removals, and meaning
   changes before release. Keep a versioned change record with safe
   provenance, reviewer approval, and regression tests; preserve previous
   versions for reproducibility without retaining sensitive source content.

This phase creates no vocabulary, sample corpus, or synthetic message
examples.

## 4. Detection decision policy

Decisions should be qualitative and based on reviewed evidence. Do not
introduce character-ratio cutoffs, token-count thresholds, or numeric
confidence thresholds without separate evidence and approval.

- **Telugu-script-dominant messages:** When meaningful language content is
  supported as Telugu and written primarily in Telugu script, return `te`.
  Do not decide from one Telugu code point alone. Incidental Latin terms,
  names, numbers, and symbols do not automatically change the category.
- **Romanized Telugu evidence:** Return `romanized_te` when contextual
  evidence supports Telugu written with Latin characters and English is not
  meaningfully mixed. If Latin-script evidence is shared or sparse, return
  `unknown`.
- **Telugu-English mixed messages:** Return `te_en` when both Telugu and
  English contribute meaningful content, including Telugu-script English
  mixing or Romanized Telugu-English code switching. Script coexistence
  without two-language evidence is insufficient.
- **English-dominant messages:** Return `english` when informative English
  language evidence is present and Telugu is not meaningfully contributing.
  Latin letters alone or a few ambiguous tokens must not force this result.
- **Very short input:** Return `unknown` when there is too little linguistic
  evidence to distinguish categories. Do not infer language from a single
  ambiguous word or token.
- **Empty input:** Return `unknown` with a safe empty-input reason code (or
  report a documented validation failure if that contract is selected before
  implementation). Do not fabricate a detection.
- **URL-only or number-only input:** Return `unknown`; URLs, digits, or
  numeric strings are not language evidence. Do not infer language from a
  domain name.
- **Unsupported scripts:** Return `unknown` when content is in an
  unsupported language/script, unless sufficient supported-language
  evidence independently establishes a mixed category.
- **Conflicting evidence:** Return `unknown` when plausible interpretations
  cannot be resolved, including uncertain Romanized Telugu versus English,
  ambiguous language mixing, or disagreement among reviewers.

Do not silently force an uncertain message into English. If a later
indicator extractor receives `unknown`, it must preserve that uncertainty
rather than treating it as an English assessment or a negative indicator
result.

## 5. Output schema

The future result should be compact, immutable where practical, and contain
only safe metadata. One proposed conceptual schema is:

| Field | Proposed meaning |
|---|---|
| `language` | One of `te`, `romanized_te`, `te_en`, `english`, or `unknown`. |
| `detection_status` | `detected` when a supported category is returned; `unknown` when evidence is insufficient, ambiguous, or unsupported. This is a language-identification status, not a classification result. |
| `explanation_code` | Stable, non-sensitive code describing the main evidence class, such as Telugu-script evidence, reviewed Romanized Telugu evidence, English evidence, mixed evidence, insufficient text, unsupported script, or conflicting evidence. |
| `script_evidence` | A compact set of observed categories such as `telugu`, `latin`, `other`, and `non_linguistic`; these describe character/script evidence only. |
| `uncertainty_reason` | Optional safe reason code when uncertainty applies; otherwise absent or an explicit no-uncertainty value chosen in the implementation contract. Never include a matched word or raw text. |

Use fixed enums or constrained values rather than free-form text where
practical. Do not include original message text, token excerpts, URLs,
numbers, names, personal identifiers, or sensitive values. A language code
does not imply `spam`, `scam`, `legitimate`, or `safe`; do not include a
scam-classification field in this result.

## 6. Testing plan

Use focused pytest tests following the repository's existing practice of
small test functions and parametrized cases where inputs share an assertion.
Tests should be deterministic and use non-deceptive, non-sensitive material.
Do not create realistic scam messages or include real personal content.

- **Telugu Unicode:** Telugu-block presence in linguistic content, mixed
  script, and proof that a single unrelated Telugu character does not
  automatically determine the whole message language.
- **Romanized Telugu spelling variants:** Reviewed variants with known
  reviewer-approved language categories, plus unreviewed and ambiguous
  variants that remain `unknown`.
- **Telugu-English code mixing:** Telugu and English contributions in one
  message, including both Telugu-script/Latin mixing and Romanized
  Telugu-English switching; also test script mixing that is not meaningful
  language mixing.
- **English:** Informative English content, with names, numbers, URLs, or
  incidental terms not changing the result by themselves. Add regression
  checks that the current English classifier remains unchanged.
- **Ambiguous words:** Shared English/Romanized Telugu tokens and short
  fragments must not force a language decision.
- **Short messages:** Too little informative content returns `unknown`.
- **Empty input:** Assert the selected documented contract and safe reason
  code or explicit validation error.
- **URLs and numbers:** URL-only, digits-only, and combinations without
  linguistic content return `unknown`.
- **Emojis and punctuation:** Symbol-only inputs return `unknown`; symbols
  surrounding language-bearing text do not independently affect language.
- **Unsupported scripts:** Unsupported script/language content returns
  `unknown` rather than the nearest supported label.
- **Unicode normalization:** Canonical-equivalent forms are handled
  consistently, original input is not modified, and normalization does not
  remove meaningful marks.
- **Repeatability:** Identical input and vocabulary/version produce identical
  language code, status, script evidence, and reason codes.
- **Privacy-safe outputs:** Assert results and error messages contain no
  original text, matched tokens, URLs, names, phone numbers, OTPs, account
  data, or other sensitive values.
- **Validation and bounds:** Test non-string input, whitespace-only input,
  over-limit input if a limit is approved, and ensure failures do not return
  a success-shaped detection.
- **Resources:** Measure repeatability and bounded runtime/memory on the
  target Windows laptop; tests must not require network access or GPU.

The existing synthetic feature fixture contains abstract Boolean indicators
and language metadata, not language samples. It can exercise the structured
rule-engine contract, but cannot validate Unicode script identification,
Romanized Telugu, English-vs-Telugu ambiguity, or code switching. Passing
those tests is not language detection evidence.

## 7. Resource constraints

The intended prototype should run on Windows with 4 GB RAM and use
lightweight local processing:

- Prefer Python standard-library capabilities for input validation, Unicode
  inspection, text segmentation, data structures, and result types where
  practical.
- Keep any reviewed vocabulary small, local, versioned, and loaded without
  network access.
- Do not require transformers, cloud APIs, a GPU, or model downloads.
- Do not introduce dependencies unless a later evidence-based implementation
  demonstrates a necessary capability that the standard library cannot
  reasonably provide.
- Bound input and working memory; do not retain message text in caches or
  persistent storage as part of detection.
- Measure runtime and memory on the target Windows environment before
  declaring the prototype suitable. Do not infer resource suitability solely
  from the method being called lightweight.

## 8. File and module structure

If implementation is later authorized, keep the detector independent:

- Proposed module: `backend/ml/language_detection.py`
- Proposed focused tests: `backend/tests/test_language_detection.py`

The module should expose a small public detection function and typed result
or equivalent structured output, with private helpers for validation,
Unicode/script evidence, vocabulary evidence, decision policy, and output
construction. Avoid I/O, model loading, API imports, database access,
logging of raw input, or side effects. Keep vocabulary versioning simple and
local; add a separate data file only if reviewed content volume and
provenance requirements justify it.

These are recommendations only. Neither file nor a vocabulary data file is
created in this phase. Do not modify the existing rule engine, English
classifier, API, frontend, OCR flow, SQLite history, dependencies, ports, or
configuration.

## 9. Implementation roadmap

All phases below are future work and require separate authorization.

1. **Core script detection**
   - Implement input validation and Unicode/script evidence only.
   - **Acceptance:** Telugu, Latin, other-script, and non-linguistic evidence
     are distinguishable; Telugu-block presence alone does not force `te`;
     original text is unchanged; no language accuracy claim is made.
2. **Reviewed Romanized Telugu vocabulary**
   - Prepare a small, reviewed, privacy-safe vocabulary with provenance and
     ambiguity metadata.
   - **Acceptance:** Each entry has documented reviewer status and version;
     sensitive/private content is excluded; ambiguous English overlaps
     cannot individually force `romanized_te`.
3. **Mixed-language handling**
   - Combine script, Telugu, and English evidence to identify meaningful
     `te_en` content, including mixed-script and Romanized code switching.
   - **Acceptance:** Tests distinguish language mixing from script mixing,
     names, URLs, and other incidental Latin text; unsupported combinations
     remain representable as `unknown`.
4. **Unknown and ambiguity handling**
   - Finalize and apply conservative behavior for short, empty,
     non-linguistic, unsupported, or conflicting input.
   - **Acceptance:** All defined uncertainty cases return the documented
     unknown status/reason or explicit validation failure; no uncertain case
     silently defaults to English.
5. **Independent tests**
   - Add focused unit tests for every requested language/content category,
     privacy, validation, repeatability, and regression boundaries.
   - **Acceptance:** Tests pass on supported Windows Python, use no
     network/GPU, include only non-sensitive fixtures, and establish no
     claim beyond their cases.
6. **Evaluation and readiness audit**
   - Evaluate against a separate, human-reviewed, consented, anonymized
     language set with independent language-specific reporting.
   - **Acceptance:** Review disagreements and failure/unknown cases; assess
     resource use and privacy; document scope and limitations; confirm
     English classifier and application behavior are unchanged. Proceed only
     if reviewers approve the residual risks and evaluation protocol.

## 10. Risks and limitations

- **Script detection is not language understanding:** Unicode ranges reveal
  which script characters occur, not what the message means or which language
  a whole message uses. Mixed scripts, names, fragments, and isolated
  characters can mislead.
- **Romanized Telugu is difficult:** Transliteration varies, and Latin
  spellings overlap with English. A small vocabulary cannot cover every
  speaker or variant; absence of a match is not evidence that the message is
  English.
- **Language does not establish scam status:** A language code says nothing
  about sender identity, intent, legitimacy, spam, or fraud. It must not
  change or override English classifier predictions or rule-engine results.
- **Synthetic feature fixtures cannot validate language:** Their language
  values are metadata attached to abstract indicator profiles; they contain
  no text to identify. Such tests cannot establish script handling or
  language understanding.
- **Independent human-reviewed evaluation is required:** Qualified reviewers
  must assess examples by language and script, including variants,
  disagreement, and unknown cases. Synthetic fixtures, training labels, or
  metadata validation are not substitutes.
- **Privacy and distribution risks remain:** Consent, anonymization,
  provenance, data minimization, access, and retention need review.
  Vocabulary candidates can accidentally encode names or private message
  fragments unless carefully screened.
- **Resource claims require measurement:** Standard-library implementation
  and small vocabularies suggest low overhead but do not prove acceptable
  memory use, latency, or language performance.

## 11. Final decision

**READY WITH CONDITIONS**

The architecture, categories, conservative decision policy, output boundary,
resource constraints, and staged acceptance criteria are defined well enough
to guide a separately authorized prototype. This is planning readiness, not
evidence that a detector exists or that any language can currently be
identified accurately.

Before implementation, the project still needs reviewed language samples,
genuine consented and anonymized data, human verification of Romanized
Telugu variants, independent language-specific evaluation, explicit
unknown/ambiguity handling, privacy review, and English regression tests.
No implementation or application integration is authorized by this plan.
