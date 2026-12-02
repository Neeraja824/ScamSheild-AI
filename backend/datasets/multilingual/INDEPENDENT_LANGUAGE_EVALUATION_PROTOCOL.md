# Independent Language Evaluation Protocol

**Status:** Protocol only. No evaluation data has been collected or scored.

## 1. Objective and scope

Define a human-reviewed, independent evaluation for the standalone
experimental language-evidence helpers in
[`language_detection.py`](../../ml/language_detection.py). The evaluation is
about language and script evidence only. It is not a scam, spam, legitimacy,
intent, or safety assessment, and it must not be used as evidence for those
tasks.

The result type supports these five codes:

- `english`: informative English content, without meaningful Telugu.
- `te`: informative Telugu content primarily written in Telugu script.
- `romanized_te`: Telugu expressed in Latin letters, without meaningful
  English mixing.
- `te_en`: meaningful Telugu and English contributions in one input; Telugu
  may be written in Telugu script or Latin letters.
- `unknown`: non-linguistic, unsupported, too short, ambiguous, conflicting,
  or otherwise insufficient content.

Meaningful content, not script counts alone, determines the gold label.
Names, acronyms, borrowed words, links, numbers, punctuation, and emojis do
not by themselves establish a language or mixed-language label. If both
languages contribute meaningfully, use `te_en`; incidental English does not
automatically make Telugu text mixed.

The current module exposes `detect_english`, `detect_telugu_script`,
`detect_romanized_telugu`, and `detect_telugu_english_mixed` as separate
helpers. `LanguageCode` contains all five values, but there is no public
`detect_language()` orchestrator that returns one combined five-way decision.
The evaluation must therefore report each helper's documented output
separately and must not imply that a combined production decision exists.
Invalid non-string inputs raise `TypeError`; they are input-contract checks,
not gold `unknown` examples.

## 2. Current readiness and existing materials

The checked-in
[`telugu_collection_template.csv`](./telugu_collection_template.csv) and
[`manual_telugu_messages_template.csv`](./manual_telugu_messages_template.csv)
contain only blank placeholders. The collection checklist also states that
the dedicated template is not consumed by the preparation pipeline. No
human-reviewed, locked, five-category evaluation set is evidenced by the
inspected project documentation.

The dedicated collection template's language field has four values and does
not include `unknown`; the older manual template also does not provide the
evaluation metadata needed here. Do not force ambiguous or unsupported
examples into either schema. A separately approved evaluation manifest or
schema is needed before data entry; this protocol does not create or populate
one.

The existing
[`CONTRIBUTOR_CONSENT.md`](./CONTRIBUTOR_CONSENT.md),
[`CONTRIBUTOR_GUIDE.md`](./CONTRIBUTOR_GUIDE.md), and
[`COLLECTION_CHECKLIST.md`](./COLLECTION_CHECKLIST.md) set useful voluntary
participation, consent, anonymization, and review safeguards. Before an
evaluation collection begins, confirm that the consent language specifically
covers independent language-detector evaluation, evaluation-set retention,
access, withdrawal, and any planned sharing. Do not assume a prior consent
covers a new purpose without review.

The contributor guide's small collection pilot is not a final evaluation
set. Synthetic examples and the existing hand-authored regression tests may
test fixed software behavior, but they are not evidence of real-world
language accuracy and do not count toward the requirements below.

## 3. Dataset requirements

### Sources and content

- Use only examples with documented permission and an appropriate consent or
  reuse basis. Prefer neutral, non-sensitive language examples; scam-themed
  content is unnecessary for this language-only evaluation.
- Do not collect private messages, scrape accounts, download message
  collections for this protocol, or retain unredacted originals. Do not
  solicit screenshots, attachments, credentials, codes, financial details,
  or identifying context.
- Keep synthetic, fictional, and manually constructed examples out of the
  real-world evaluation denominator. They may remain in separate software
  regression suites, clearly identified as such.
- Preserve naturally occurring spelling, punctuation, and script after
  privacy review. Do not transliterate or rewrite examples to fit a class.
- Include realistic variation in text length, sentence form, transliteration
  spelling, and code-switching. Do not force equal class sizes or alter the
  natural distribution to make a score look better.
- Maintain a separate, explicitly stratified challenge set for important
  edge cases. Report it separately from any prevalence-oriented sample so
  oversampling short, ambiguous, or collision cases does not distort
  prevalence-based summaries.

### Minimum evaluation size

For an initial descriptive evaluation, target at least **100 independently
sourced, adjudicated examples in each gold category** in the locked test set
(at least 500 total). This is a floor for per-class reporting, not a claim of
adequate power for every use or a guarantee of accuracy. With 100 independent
items, a proportion near 50% has a rough 95% margin of error of about 10
percentage points; subgroup estimates will be less precise.

If a decision depends on detecting a low false-English rate, a larger,
category-specific sample is necessary. For example, with zero observed
errors, roughly 300 independent negative examples in a relevant stratum are
needed for the rule-of-three upper 95% bound to be about 1%. Calculate the
required sample size from pre-registered error tolerances and the intended
claim; do not treat 100 examples as sufficient for a rare-error guarantee.
Related items from one person, conversation, source, or lineage are not fully
independent and must be grouped when estimating uncertainty.

Maintain a separate development set, with examples for all five categories
and the important risk slices, for reviewing and refining the detector. Its
size should reflect the number of variants being evaluated; it must never
include the locked test items or their near-duplicates. The final set must
remain untouched until the detector version, analysis plan, and acceptance
criteria are frozen.

## 4. Annotation instructions

Two qualified reviewers fluent in Telugu and English independently label
each candidate from the text as written, without seeing the detector output
or the other reviewer's decision where practical. For content in another
script or language, use a reviewer qualified to identify it or mark the item
unsupported/uncertain; do not guess.

Use the following rules:

1. Assign `english` only when English meaning is supported by context and
   meaningful Telugu is absent.
2. Assign `te` when Telugu content is primarily in Telugu script and English
   is absent or incidental.
3. Assign `romanized_te` when the Latin-script text expresses Telugu and
   meaningful English is absent. Latin letters alone are not evidence.
4. Assign `te_en` only when both Telugu and English contribute meaningful
   content. Script coexistence or one English name/borrowed term is not
   enough.
5. Assign gold `unknown` when the item itself is non-linguistic, unsupported,
   too short, or genuinely ambiguous even after review.
6. Record reviewer disagreement as **disputed**, not as gold `unknown`.
   Exclude unresolved disputed items from scored metrics and report their
   count and reasons. A third qualified bilingual adjudicator may resolve a
   disagreement; retain the initial labels and final adjudication.

Reviewer metadata should record qualifications, language/script decisions,
and agreement status without names or personal contact details in the
evaluation data. Report raw agreement and category-level disagreement; when
two reviewers annotate all items, also report nominal Cohen's kappa with its
limitations under class imbalance. Adjudication must not erase the original
independent labels.

## 5. Risk coverage

Plan and report separate counts and outcomes for:

- English sentences containing names or words that overlap with Romanized
  Telugu, including the Phase 8.35.1 example
  `Nenu and Ela are in class today.`
- Short, incomplete, or ambiguous English and English that the detector
  abstains on.
- Romanized Telugu with spelling variants, common English words, and
  uncertain Latin-script evidence.
- Telugu-script text containing incidental English versus meaningful English
  code-switching.
- Clear Telugu-English mixed text in both Telugu-script and Romanized forms.
- URL-, number-, punctuation-, emoji-only inputs and those symbols alongside
  meaningful text.
- Unsupported scripts/languages, multiple scripts, and code-switching
  involving unsupported languages.
- False English outputs, unnecessary `unknown` outputs, and other wrong
  supported-language outputs.

Use blinded examples that were not copied from the detector's implementation
vocabulary or existing tests wherever practical. Existing regression cases
remain useful software checks, but they are not independent evaluation
evidence.

## 6. Reviewer agreement, splitting, and leakage prevention

- Freeze annotation instructions and label definitions before annotation.
- Have both reviewers label independently before discussion. Use a third
  qualified adjudicator for disagreements; preserve unresolved cases as
  disputed and exclude them from scored results.
- Keep every contributor, conversation, source lineage, and related or
  near-duplicate family in exactly one split. Use non-identifying group keys.
- Run exact and near-duplicate checks before splitting and again across
  development and locked test sets. Inspect flagged pairs without exposing
  identifying source material.
- Separate development examples from the locked final test examples before
  detector tuning. Developers must not inspect test labels or tune rules,
  vocabulary, thresholds, or reporting choices against test results.
- Freeze and record the detector version, code hash, environment, split
  manifest, analysis script, metrics, and acceptance criteria before
  unblinding test outcomes.
- If an evaluation item is used to change the detector, it becomes
  development data and must not remain in the final test set.

## 7. Metrics and acceptance criteria

Report a five-by-five confusion matrix with rows for gold labels and columns
for predicted labels: `english`, `te`, `romanized_te`, `te_en`, and
`unknown`. Include the support count for every gold category.

At minimum, report:

- Per-class precision, recall, and F1, plus macro-F1. Show counts and
  uncertainty intervals; do not report a single aggregate score alone.
- The `unknown` prediction / abstention rate overall and separately for each
  gold category. Also report coverage (the share receiving a definitive
  supported-language output) and error among covered predictions.
- Gold-English false-unknown rate, other English misclassification rates,
  and false-English rates separately for gold `te`, `romanized_te`, `te_en`,
  and `unknown`.
- Mixed-language errors in both directions: gold `te_en` assigned another
  label, and non-mixed gold items assigned `te_en`.
- Results by the risk slices above, text-length band, script mode, source
  group, and naturalistic versus challenge-set sample. Mark small or
  underpowered slices explicitly.
- Reviewer agreement, unresolved-dispute count, exclusions, sample
  provenance, and the method used for uncertainty intervals. Use intervals
  that respect grouping by contributor/source when dependencies exist.

Before the locked test is opened, stakeholders must define use-specific
minimum precision/recall or F1, maximum false-English rates for each Telugu
category, acceptable abstention/coverage, minimum subgroup support, and
confidence-interval decision rules. The project documents do not establish
appropriate numeric acceptance thresholds; do not invent them after seeing
test results. A passing language evaluation would not establish scam
classification quality or authorize application integration.

## 8. Privacy and consent safeguards

- Obtain voluntary, informed permission for the specific evaluation
  purpose, intended retention, access, withdrawal process, and any release.
  Keep consent administration separate from text and reviewer records.
- Store only text already reviewed and anonymized before project storage.
  Remove names, contact details, account identifiers, URLs, precise locations,
  and other identifying details. Do not store originals, screenshots, or an
  identity-to-message key in the evaluation set.
- Minimize access and retention; use approved protected storage rather than
  committing contributed message text to the source repository by default.
  Document deletion and withdrawal handling before collection.
- Keep source and group metadata non-identifying. Do not publish raw examples
  or quote them in reports; use privacy-safe error summaries.
- Treat automated privacy checks as warnings only. A qualified human must
  review possible residual identifiers; no automated check proves that text
  is anonymous.
- If consent, source permission, anonymization, or withdrawal status is
  unclear, exclude the item until resolved.

## 9. Limitations and decision

The current detector is a deterministic heuristic, not a calibrated
probabilistic classifier. Its Romanized Telugu vocabulary is intentionally
narrow; its English contextual rules may miss valid English; mixed detection
uses a small English vocabulary; names, transliteration variants, and
code-switching can cause false positives, false negatives, and abstentions.
The absence of a unified five-way `detect_language()` function also means
these helper results do not yet constitute an end-to-end five-category
prediction. These risks require independent measurement, not inference from
passing hand-authored tests.

**Decision: NO-GO for claiming independent accuracy, production readiness,
or routing based on the current evidence. GO WITH CONDITIONS to prepare a
future evaluation only after** an evaluation-specific consent/data workflow
is approved, a properly annotated and leakage-controlled dataset meets the
minimum category requirements, acceptance criteria are pre-registered, and
the detector/API being evaluated is frozen. No data collection, download,
detector change, model training, or application integration is performed by
this protocol.
