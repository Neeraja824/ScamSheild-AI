# English Detection Prototype Plan

**Status: Planning only. No detector, tests, or classifier routing are implemented.**

## 1. Current limitations and implementation observations

[`language_detection.py`](../../ml/language_detection.py) currently exposes
`detect_telugu_script`, `detect_romanized_telugu`, and
`detect_telugu_english_mixed`. It has no English-only detector, no
`LanguageCode.ENGLISH`, and no combined five-language orchestrator.
English-only input is `unknown` to these individual language-evidence
functions.

The current result type is `LanguageDetectionResult` with
`language_code`, `detection_status`, `explanation_code`, `script_evidence`,
and `uncertainty_reason`. It intentionally has no language-confidence
percentage. `DetectionStatus` provides `detected` and `unknown`.

Relevant helpers and rules:

- `_letter_script_counts` uses Unicode letter categories and character
  names to count Telugu, Latin, and other-script letters.
- The detectors create an NFC analysis copy, remove common URL forms using
  `_URL_PATTERN`, and leave the caller's text unchanged.
- `_ROMANIZED_TELUGU_TOKEN_PATTERN` tokenizes ASCII lowercase alphabetic
  runs. Romanized detection uses three fixed lexical groups and requires at
  least three distinct tokens, matches in at least two groups, and at least
  one action/state/preference indicator from the third group.
- Mixed detection uses a fixed English evidence vocabulary and requires at
  least two distinct matching English terms, plus Telugu evidence. For
  Latin-only input it first calls `detect_romanized_telugu`; it does not
  currently detect English-only text.
- `_result` is not a generic positive-result constructor: when there is no
  uncertainty it hardcodes `LanguageCode.TELUGU_SCRIPT`. A future English
  implementation must not use it to construct a positive English result.
  Construct results with an explicit language code, or introduce a
  carefully reviewed generic helper while retaining existing outputs.
- Phase 8.35.1 requires action/state/preference evidence to reduce the
  English-name collision. It lowers one observed false-positive risk but
  does not prove that the Romanized Telugu vocabulary is collision-free.

The current tests use neutral, fixed examples and validate result codes,
reason fields, determinism, input preservation, and safety boundaries. The
independent matrix adds the exact `Nenu and Ela are in class today.` case,
related name overlaps, and no-side-effect checks. Neither test file
establishes real-world language accuracy. The audit report records the
remaining false-positive and false-negative risks; the feature-only
synthetic fixture contains no text and cannot validate language detection.

## 2. Proposed detector design

### Public functions and result type

After separate implementation approval, add these functions in the existing
standalone module:

```python
def detect_english(text: str) -> LanguageDetectionResult:
    """Return English evidence or an explicit unknown result."""

def detect_language(text: str) -> LanguageDetectionResult:
    """Return one of english, te, romanized_te, te_en, or unknown."""
```

`detect_english` should be a focused, independently testable evidence
function. It returns `english` only when reviewed English evidence is
sufficient; otherwise it returns `unknown`. It must not infer another
language. `detect_language` is the public orchestration function. Extend
`LanguageCode` with `ENGLISH` and add stable explanation/reason codes such
as `english_context_detected`, `insufficient_english_evidence`, and
`ambiguous_language_evidence`. Use the existing result fields and status
enum; do not add a numeric confidence or return matched text.

Invalid non-string input should preserve the current `TypeError` behavior
without including the value in the error. Empty and whitespace-only input
should preserve the current detector behavior: `unknown` with the safe
`empty_input` explanation/reason. The API's existing request validation is
a separate layer and rejects empty/whitespace input.

### Evidence strategy

Use Python standard-library Unicode and text-processing tools only. Treat
English as a positive evidence decision, not a default when other language
rules do not match.

The English helper should evaluate a reviewed, versioned set of contextual
evidence types together rather than count vocabulary hits. Candidates for
review and evaluation include:

1. **Function-word relationships:** English function words appearing in
   reviewed grammatical sequences or roles, not isolated words such as
   articles, pronouns, or conjunctions.
2. **Contextual constructions:** Short, human-reviewed English phrase or
   grammar patterns whose surrounding context supports English. Record
   variants and known ambiguities; do not make a phrase list a proxy for
   scam detection or message intent.
3. **Content-word support:** Reviewed informative English vocabulary used in
   context. Mark generic, borrowed, name-like, and English/Romanized Telugu
   overlap terms as ambiguous rather than independent proof.
4. **Conflict and script checks:** Consider Telugu-script evidence,
   Romanized Telugu indicator groups, mixed-language evidence, and
   unsupported scripts before accepting English.

An English decision should require coherent support from independent
evidence types over informative text. Repetition of one cue, several words
from one list, Latin letters, or a single English-looking word is not
sufficient. A minimum informative-text requirement may be necessary, but it
must be established from reviewed evaluation results; do not choose a
character or token threshold by intuition.

URLs, domains, paths, numbers, punctuation, and emojis contribute no
English evidence. Remove or mask them only in a temporary detector view.
Surrounding informative language may still support a result. Do not use
URL-derived text, OCR metadata, or language-model predictions as language
evidence. Preserve the original input and do not pass a detector-normalized
copy to any downstream classifier.

A compact character n-gram profile may be compared later as an optional
candidate if a permitted, representative, human-reviewed corpus is
available. It would require separate development and locked test data and
must remain deterministic and local. It is not selected in this plan and
must not be treated as calibrated confidence. No model is trained in this
phase or implied by this proposal.

## 3. Telugu collision and evidence safeguards

The combined detector must preserve all existing positive and negative
behavior:

- Do not change the current Telugu Unicode, Romanized Telugu, or
  mixed-language functions merely to create English positives.
- Keep the Phase 8.35.1 action/state/preference requirement and the exact
  English-name regressions. `Nenu` and `Ela`, by themselves or alongside
  incidental English-looking words, must not establish
  `romanized_te` or `te_en`.
- Do not treat Latin script, the absence of a Telugu token, or common
  English words as proof of English.
- If Telugu script is positively detected, English evidence must not
  override it. Return `te` when existing script evidence supports it;
  return `te_en` only when independent English evidence supports a
  meaningful English contribution. If the role of Latin text is unclear,
  return `unknown`.
- If Romanized Telugu is positively detected, do not relabel it `english`
  based on script. Return `te_en` only when independent, contextual English
  evidence supports meaningful mixing; otherwise preserve
  `romanized_te`.
- If Telugu signals are weak or conflict with English cues, do not let an
  English rule silently win. Use `unknown` unless a reviewed contextual
  rule resolves the ambiguity.
- Treat names, acronyms, short forms, borrowed terms, and English-looking
  Telugu transliterations as ambiguous evidence. The exact Phase 8.35.1
  sentence `Nenu and Ela are in class today.` remains `unknown` in the
  combined detector unless qualified reviewers and independent evaluation
  establish a defensible, repeatable English context rule. It must never
  regress to `romanized_te` or `te_en`.

## 4. Five-language orchestration and dependency structure

`detect_language` should coordinate the existing functions without creating
circular calls. Keep all detection helpers in `language_detection.py`:

1. Validate input once and build a temporary, non-mutating analysis view.
2. Evaluate Telugu-script evidence and the existing mixed detector.
3. Preserve a clear `te_en` result when the mixed detector establishes both
   languages. Preserve a clear `te` result from the Telugu-script detector.
4. Evaluate the existing Romanized Telugu function. If it is positive,
   return `te_en` only when independent English evidence also supports
   meaningful mixing; otherwise return `romanized_te`.
5. Evaluate English only if no stronger Telugu result exists and no
   unresolved Telugu/script conflict requires `unknown`.
6. If evidence is insufficient, contradictory, unsupported, or ambiguous,
   return `unknown` with a safe reason code.

The exact precedence and treatment of mixed-script-but-not-mixed-language
cases must be covered by tests. Existing `detect_telugu_english_mixed`
already calls `detect_romanized_telugu`; the orchestrator may call it, but
the English helper must not call `detect_language` or the mixed detector.
Keep the call graph one-way: the public orchestrator calls focused
detectors/evidence helpers; focused helpers do not call the orchestrator.
If shared tokenization is extracted, preserve the current public functions'
outputs with regression tests.

### Five-language outcome policy

| Evidence | Combined result |
|---|---|
| Reviewed English context; no substantial Telugu evidence or unresolved conflict | `english` |
| Existing positive Telugu-script evidence and no meaningful English contribution | `te` |
| Existing positive Romanized Telugu evidence and no meaningful English contribution | `romanized_te` |
| Independent meaningful Telugu and English evidence in one input | `te_en` |
| Empty/short/ambiguous, non-linguistic-only, unsupported, conflicting, or insufficient evidence | `unknown` |

Never resolve ties by arbitrary vocabulary count or by preferring English.
No result proves a message is fraudulent, legitimate, or safe.

## 5. Test plan

Add focused tests for the new English helper and combined `detect_language`
without weakening tests for existing functions. Use harmless, neutral text
only. Semantic expected labels should be approved by fluent reviewers;
examples with unresolved interpretations should expect `unknown`.

| Category | Neutral examples / coverage | Proposed expected outcome |
|---|---|---|
| Clear ordinary English, positive | “The library opens at nine every morning.” | Positive `english` example after human review. |
| English SMS-style, positive | “Are you free for lunch later?”; “The meeting starts at three.” | Positive only where the reviewed context evidence is sufficient. |
| Medium English, positive | “The reading room closes at six, and the library opens again tomorrow morning.” | Positive `english`; tests coherent context rather than a lone cue. |
| Short/common English | “Good morning.”; “Thank you.”; a single common word | `unknown` when the required informative context is absent. |
| English plus digits and URL | “The schedule for 2028 is at https://example.com/schedule; the office opens at nine.” | Digits and URL alone contribute nothing; classify from remaining English context. |
| English-name overlap | `Nenu and Ela are in class today.` plus the two related cases already in the independent test file | Preserve `unknown` unless reviewed context justifies English; never return `romanized_te` or `te_en` from overlap alone. |
| English with incidental overlapping terms | English sentences containing one or more reviewed Telugu-overlap terms as names or incidental words | English only if independent English context is sufficient; otherwise `unknown`. Never infer Telugu from names alone. |
| Pure Telugu script | Existing neutral Unicode Telugu examples, including normalization and punctuation/digit variants | Preserve existing `te` behavior and Unicode regression cases. |
| Romanized Telugu | Existing positive neutral phrases and spelling variants, including `nenu college ki velthunnanu` | Preserve `romanized_te`; English detector must not override it based on Latin script. |
| Telugu-script plus English | Existing Telugu-script mixed cases with sufficient and insufficient English evidence | `te_en` only for independent evidence of both; insufficient cases remain `unknown`. |
| Romanized Telugu plus English | Existing mixed positives and one-English-word/insufficient cases | Preserve `te_en` positives; insufficient or ambiguous mixing remains `unknown`. |
| Ambiguous short Latin text | `nenu`, `ela`, `hello`, `you are`, names, and shared terms in short fragments | `unknown`; no single indicator or English word is sufficient. |
| Non-linguistic-only | Empty/whitespace, numbers-only, URL-only, punctuation-only, emoji-only | Detector returns `unknown`; no linguistic evidence from symbols or URL contents. |
| Unsupported script | Existing neutral Hindi fixture and another unsupported-script case | `unknown`; never map to `english` or Telugu. |
| Invalid input | `None`, number, list, dict, bytes; direct detector and API-boundary validation | Direct detector raises safe `TypeError`; API rejects malformed/non-string input without classification. |
| Determinism/privacy | Repeated calls, input equality, safe results/reasons, no logging/network/file/model calls | Identical result for same input; do not expose or persist input text. |

The exact Phase 8.35.1 regressions must remain in the test suite:

- `Nenu and Ela are in class today.`
- `Nenu invites Ela to a music class.`
- `Ela and Nenu read the book today.`
- Positive neutral Romanized Telugu such as `nenu ela velthunnanu`.
- Positive mixed Telugu-English such as `nenu ela velthunnanu book today`.
- Insufficient Romanized evidence such as `nenu ela friend`.

Also retain the Phase 8.31–8.34 Telugu-script, mixed-language,
normalization, unsupported-script, invalid-type, non-linguistic, and
ambiguity cases. Positive English examples are required; the suite must not
avoid false positives by making every English input `unknown`.

## 6. Evaluation methodology

### Reviewed data and split discipline

- Obtain consented, anonymized English and Telugu examples with fluent
  human-reviewed language labels, including Telugu script, Romanized Telugu,
  mixed Telugu-English, English, and ambiguous/unsupported cases.
- Include neutral English of varied lengths and styles, plus reviewed
  name/overlap, URL/digit, punctuation, and short-text cases. Do not solicit
  unredacted private messages or create scam templates.
- Have qualified reviewers label independently; record disagreement and
  adjudicate using a documented process. Preserve genuinely ambiguous cases
  as `unknown`.
- Separate related speakers, conversations, sources, and near-duplicate
  phrases across development and locked test sets. Do not use the test set
  to choose words, grammar rules, or thresholds.
- The synthetic feature fixture is not language data and must not be used
  to estimate any language-detection metric.

### Metrics

Report a five-by-five confusion matrix and category-level precision and
recall on the independent test set. For the English category, define:

- **English precision:** true English predictions divided by all predictions
  labeled `english`.
- **English recall:** true English predictions divided by all gold English
  examples.
- **False-English classification rate for Telugu:** gold `te` examples
  incorrectly labeled `english`, reported as a rate over all gold `te`
  examples.
- **False-English classification rate for Romanized Telugu:** gold
  `romanized_te` examples incorrectly labeled `english`, reported
  separately over all gold `romanized_te` examples.
- **False-unknown rate for English:** gold English examples labeled
  `unknown`, divided by all gold English examples. Also report other
  incorrect labels separately rather than hiding them in this measure.
- **Mixed-language errors:** report gold `te_en` assigned to `english`,
  `te`, `romanized_te`, or `unknown`, and non-mixed inputs assigned `te_en`.
- **Coverage and abstention:** report the share assigned each definitive
  label versus `unknown`, by category and informative-text length.

Report sample counts, reviewer disagreement, error examples in privacy-safe
form, and uncertainty intervals. Predefine acceptance criteria before
opening the locked test results; do not invent a target rate or confidence
percentage in this plan. Because `unknown` is an intended abstention, show
both overall error/coverage and performance among accepted predictions.

Test English detection separately from English SMS spam classification.
Passing language metrics does not establish classifier accuracy, and model
predictions must not be used as language ground truth.

## 7. Risks and limitations

- English function words and grammar patterns can occur in mixed-language
  text, quotations, lists, and fragments; hand-written rules can still
  produce false positives and false negatives.
- The Romanized Telugu vocabulary is incomplete and spelling-sensitive.
  More evidence requirements may reduce false positives but increase
  `unknown` results for genuine Telugu.
- Names and incidental terms can overlap with both vocabularies. The Phase
  8.35.1 correction does not eliminate all collisions.
- URLs and punctuation are difficult to segment perfectly; exclude them
  conservatively, without erasing nearby language context.
- Short text may be genuinely English but still lack enough evidence for a
  safe positive result. Report that as abstention, not success.
- Telugu-script presence is not semantic language identification, and
  romanized token matches do not establish meaning.
- A small standard-library implementation may be lightweight, but resource
  simplicity does not establish accuracy.
- Human-reviewed neutral samples cannot by themselves establish scam
  classification performance or prove production readiness.

## 8. Ordered future implementation stages

No stage below is started in this planning phase.

1. **English evidence and annotation design**
   - Approve evidence families, ambiguity handling, token/sequence
     provenance, privacy policy, and evaluation split plan.
   - **Acceptance:** Each cue is reviewer-approved or explicitly marked
     ambiguous; names and Romanized overlaps cannot independently establish
     English; owners define measurable go/no-go criteria before test access.
2. **Standalone English evidence helper**
   - Implement `detect_english(text: str) -> LanguageDetectionResult` using
     standard-library processing and explicit result construction.
   - **Acceptance:** Includes positive English tests and short/ambiguous
     negative tests; safe invalid-input behavior; no mutation, logging,
     network, model loading, or raw text in outputs; all existing detector
     results remain unchanged.
3. **Combined five-language orchestrator**
   - Implement `detect_language(text: str) -> LanguageDetectionResult` with
     one-way calls to the existing Telugu helpers and English evidence
     helper.
   - **Acceptance:** Returns only the five specified codes; preserves
     Telugu/mixed positives and Phase 8.35.1 regressions; resolves
     meaningful mixed evidence separately; conflicting or insufficient
     cases remain `unknown`; no circular detector calls.
4. **Independent English and combined-detector tests**
   - Add separately designed tests with positive English examples and the
     full regression/ambiguity matrix.
   - **Acceptance:** All public result/reason fields, deterministic output,
     privacy boundaries, and regressions are checked; examples are neutral
     and reviewer-approved; no tests are weakened to force positives.
5. **Full language regression and behavior audit**
   - Run focused language tests, independent detector tests, relevant
     multilingual regressions, syntax checks, and diff review.
   - **Acceptance:** Existing Phases 8.31–8.35.1 remain intact; no model,
     dataset, API, frontend, or application changes occur during the
     detector-only stage.
6. **Independent evaluation and readiness decision**
   - Evaluate against consented, anonymized, human-reviewed, locked data.
   - **Acceptance:** Publish the five-class confusion matrix, English
     precision/recall, Telugu and Romanized-Telugu false-English rates,
     English false-unknown rate, mixed errors, unknown/coverage rates, and
     limitations. Proceed only if preapproved criteria are met.

## 9. Go/no-go criteria

### Current decision: **NO-GO for implementation and classifier routing**

The detector currently has no English output, no reviewed English evidence
resource, and no independent English evaluation. The existing tests are
handwritten boundary examples, not evidence that English can be distinguished
reliably from Romanized Telugu. The current `/api/analyze-message` route is
not language-aware and this phase does not authorize changing it.

### Go criteria for a separately authorized detector prototype

Begin implementation only after:

- The English evidence and ambiguity policy has qualified reviewer approval.
- Consented, anonymized, human-reviewed examples include positive English
  cases and all relevant Telugu, mixed, overlap, short, and unsupported
  categories.
- Independent development and locked evaluation sets are available, with
  data governance and privacy protections approved.
- Acceptance measures and error tolerances are set before locked evaluation.
- Regression tests are planned to preserve existing Telugu behaviors and
  the Phase 8.35.1 fix.

### Go criteria before any production routing

Production routing requires all prototype gates plus:

- Independent results meet the preapproved English precision/recall,
  Telugu and Romanized Telugu false-English, English false-unknown, and
  `te_en` error criteria.
- Unknown/abstention and coverage tradeoffs are reviewed and accepted.
- A separate API/frontend design can represent unsupported and uncertain
  results without fabricating a classifier label or probability.
- Classifier isolation, API compatibility, and privacy tests prove that
  only eligible English reaches the existing English classifier.
- Production integration is authorized in a later phase; it is not part of
  this plan.

The detector remains experimental until these gates are satisfied. No
language accuracy, production readiness, or scam-detection claim is made by
this document.
