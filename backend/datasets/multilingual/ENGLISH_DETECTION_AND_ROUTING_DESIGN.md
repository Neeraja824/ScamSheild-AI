# English Detection and Safe Classifier Routing Design

**Status: Design only — no detector or routing integration is implemented.**

## 1. Current detector limitations

[`language_detection.py`](../../ml/language_detection.py) is a standalone
prototype with three public functions: `detect_telugu_script`,
`detect_romanized_telugu`, and `detect_telugu_english_mixed`. It does not
provide a single five-language detector and has no `english` result.
English-only Latin input is currently `unknown` to its language-oriented
functions.

The current result fields are `language_code`, `detection_status`,
`explanation_code`, `script_evidence`, and `uncertainty_reason`. They describe
limited script/language evidence; there is no language confidence score.
These fields must not be reinterpreted as classifier output or scam
probability.

Current behavior and limits:

- Telugu script detection is a coarse Unicode-block check (U+0C00–U+0C7F)
  over letters, with a two-letter minimum and no Latin or other-script
  letters. It does not establish semantic Telugu language understanding.
- Romanized Telugu detection uses a narrow, fixed set of Telugu indicators.
  It requires at least three distinct tokens, matches in at least two
  indicator groups, and an action/state/preference indicator from the third
  group. This is the Phase 8.35.1 false-positive safeguard; it reduces but
  does not eliminate name and incidental-word collisions.
- Mixed detection requires both Telugu and English evidence. For Telugu
  script it requires at least two Telugu letters, Latin text, and two
  distinct terms from its small English evidence set. For Latin-only input,
  it first requires the Romanized Telugu detector to pass, then requires
  English evidence. This finite vocabulary can miss valid mixtures and may
  accept ambiguous or borrowed terms.
- The standalone detector does not load the English classifier, access
  application routes, or persist input text. Its existing tests cover
  selected handwritten examples, not population-level language accuracy.

The detector therefore cannot yet route English messages safely. In
particular, English cannot be inferred merely because Telugu indicators were
not found, because the input uses Latin letters, or because the English
classifier can produce a prediction for it.

## 2. Conservative English detection design

### Design principle

Add a future top-level language decision that can return exactly one of
`english`, `te`, `romanized_te`, `te_en`, or `unknown`. Treat `unknown` as a
valid abstention, not as English, a negative prediction, or a request to
fall back to the existing model.

The detector should be deterministic, local, explainable, and implemented
with Python standard-library facilities if a future implementation is
approved. No numeric language confidence or unvalidated character/token
threshold should be invented. A language code is not an assessment of
message intent or safety.

### Candidate decision cascade

1. **Validate without changing the submitted message.** Require a string,
   reject empty/whitespace-only and over-limit input explicitly, and do not
   silently truncate. At an API boundary, retain the current 1–5,000
   character limit. Keep the original value for any later classifier call.
2. **Create a detector-only analysis view.** Use standard-library Unicode
   categories and conservative tokenization. Exclude URL contents, digits,
   punctuation, and emoji from language evidence. Do not mutate or replace
   the original text. Do not infer language from a domain, URL path, or
   script alone.
3. **Resolve Telugu and mixed evidence first.** Preserve the existing
   Telugu-script, Romanized Telugu, and mixed-language functions and their
   Phase 8.31–8.35.1 behavior. Their positive evidence must not be weakened
   to make English detection easier. A clear Telugu-script result remains
   `te`; a supported Romanized result remains `romanized_te`; a validated
   contribution from both languages is `te_en`. Mixed script without
   independent evidence for both languages remains `unknown`.
4. **Consider English only when Telugu evidence does not establish a
   supported Telugu category.** A positive English decision must come from
   informative English content and context, not Latin-letter presence or
   the absence of a Telugu match.
5. **Abstain on weak, conflicting, or unsupported evidence.** Short phrases,
   single words, common names, abbreviations, shared English/Romanized
   Telugu vocabulary, unsupported scripts, and unresolved combinations
   return `unknown` unless reviewed context justifies a category.

### English evidence to evaluate

Do not classify English by a simple count of words from a vocabulary list.
Counts can be inflated by repeated terms, names, quotations, links, or
Romanized Telugu overlaps. Instead, evaluate a small, versioned set of
reviewed evidence types and their context, for example:

- English function-word and grammatical-sequence evidence in informative
  text, rather than isolated common tokens.
- Contextual sequences or short phrases reviewed as English evidence, with
  variants and ambiguity documented.
- Content-word evidence from a reviewed English lexicon, treating generic,
  borrowed, and shared English/Romanized Telugu words as ambiguous unless
  context supports their English role.
- Contradiction checks against Telugu-script evidence, reviewed Romanized
  Telugu indicators, mixed-language evidence, and unsupported scripts.

The decision should require coherent support from independent evidence
types, not merely several tokens from one list. The exact evidence rules,
minimum informative-text requirements, and any thresholds must be selected
and tested using human-reviewed data; this design does not prescribe
unvalidated numeric cutoffs.

A compact character n-gram profile or other local statistical method may be
compared as a separate candidate only if enough approved, representative,
human-reviewed examples exist. Such a method needs its own training/dev/test
separation and validation; it is not selected here, and it must not be
presented as confidence without calibration. Large models, network services,
and new dependencies are not needed for this design.

### Names, incidental vocabulary, and English/Telugu overlap

Keep the Phase 8.35.1 regressions, including `Nenu and Ela are in class
today.` The existing Telugu-specific detector functions must continue to
return `unknown` for their English-name collision cases. The new combined
detector must not turn those overlaps alone into `romanized_te` or `te_en`.
For the combined output, use `unknown` unless a separately reviewed English
context rule can distinguish a full English sentence from incidental names
and overlapping terms. Do not assume names or one English cue establish
English.

Likewise, a Romanized Telugu positive must not become `english` just because
its tokens use Latin letters. If both languages contribute meaningfully,
return `te_en` only when both sides have independently sufficient evidence;
otherwise preserve the stronger supported single-language result or return
`unknown` according to the reviewed decision policy.

### Safe result metadata

The future language result should retain the existing safe-result principles:
language code, status, stable explanation/reason code, and optional script
evidence. It must not include original text, matched tokens, private spans,
URLs, or a numeric language-confidence value. Do not add a scam/safety
classification field to the language result.

## 3. Five-language routing decision table

The routing wrapper must make language identification and message
classification separate decisions.

| Language result | Existing English SMS classifier | Required future route behavior |
|---|---|---|
| `english` | Eligible only after the English detector passes the go/no-go criteria in Section 9. | Call the existing classifier with the same validated message used by the legacy route. Return its existing classification result, clearly labeled as the SMS model's output. |
| `te` | Unsupported. | Do not call the English classifier. Return an explicit unsupported-language status with no model label or model probability. |
| `romanized_te` | Unsupported. | Do not call the English classifier. Return an explicit unsupported-language status with no model label or model probability. |
| `te_en` | Unsupported by default; English words within a mixed message do not make the entire input suitable. | Do not call the English classifier. Return an explicit unsupported-language status with no model label or model probability. |
| `unknown` | Unsupported or uncertain. | Do not call the English classifier. Return an explicit uncertain/needs-review status with no model label or model probability. Never coerce `unknown` to English. |

No unsupported or uncertain result may be converted into `spam`,
`legitimate`, `safe`, or a zero-risk assessment. The language detector
itself must not emit a scam probability. The existing model's selected-class
probability, when classification is actually run, is not a language score or
a verified probability of scam/safety.

## 4. Classifier isolation and backward compatibility

[`predict.py`](../../ml/predict.py) accepts strings, strips surrounding
whitespace, rejects empty and over-5,000-character messages, and requires
classifier/vectorizer injection as a pair. It lazily loads the existing
joblib artifacts, transforms the validated message, predicts `spam` or
`legitimate`, and returns the selected class's model probability.
`clean_message` is defined in that module but is not called by
`predict_message`; the current model input path must not be changed as part
of language detection.

Any future routing wrapper must:

- Validate type, whitespace, and length before language routing.
- Run language detection before `predict_message`, and return an
  unsupported/uncertain result without calling `predict_message` for
  `te`, `romanized_te`, `te_en`, or `unknown`.
- For eligible `english`, call the existing `predict_message` with the same
  validated text the current route would pass. Do not use the detector's
  normalized analysis view as classifier input.
- Leave the classifier, vectorizer, artifact loading, feature transform,
  model labels, and model probability calculation unchanged.
- Keep detector errors explicit. Do not fall back to the English model when
  detection fails, is unavailable, or returns `unknown`.

The current [`/api/analyze-message`](../../main.py) route is
language-unaware: it calls `_analyze_message_text` and the English classifier
for every valid submitted message. For backward compatibility, keep this
route's request and response behavior unchanged until a separately approved
migration/deprecation decision. It must be documented as English-model
behavior, not as a language-aware path.

Prefer a separately versioned endpoint and response contract for safe
routing, for example `/api/v2/analyze-message`. Update the frontend to use
that endpoint only after the new contract and UI are approved. Do not
automatically fall back to the legacy endpoint if v2 errors or reports
unsupported/unknown input; that would bypass the routing guard.

## 5. API response design considerations

The current message response has six fields:
`predicted_label`, `risk_level`, `model_probability`, `explanation`,
`warning_signs`, and `recommendations`. The frontend
[`App.tsx`](../../../frontend/src/App.tsx) validates `predicted_label` as
`spam` or `legitimate`, `risk_level` as `elevated` or `unconfirmed`, and
requires a finite `model_probability` from 0 to 1. Its result UI always
renders the binary prediction and model confidence. This schema cannot
represent a classifier that was intentionally not run.

A future versioned response could use a discriminated structure such as:

```json
{
  "language": {
    "code": "unknown",
    "status": "unknown",
    "reason_code": "insufficient_or_ambiguous_evidence"
  },
  "classification_status": "needs_review",
  "classification": null
}
```

For an eligible English result, `classification_status` may be `classified`
and `classification` may contain the current six model-response fields.
For `te`, `romanized_te`, and `te_en`, use
`classification_status="unsupported_language"` and `classification: null`.
For `unknown`, use `classification_status="needs_review"` and
`classification: null`. Use constrained status and reason enums; never
populate model fields with fabricated labels or probabilities.

The future UI must render language status separately from classifier output
and must have explicit unsupported and uncertain states. Do not reuse
`unconfirmed` to mean "model not run": in the current API it follows a
`legitimate` model prediction. The current scan-history risk-level schema
does not include a language or `needs_review` value; a future API/history
change must define safe storage separately rather than inserting a false
`legitimate` class or misusing `risk_level`.

Request validation should retain the 1–5,000-character backend bound and
return a clear validation error for missing, non-string, empty/whitespace,
or oversized input. A syntactically valid but ambiguous message should
receive a structured `unknown` result, not be treated as malformed. Keep
error responses free of submitted text and never return a success-shaped
classifier result after detector or model failures.

## 6. Test matrix

Future tests should add a combined detector and routing tests without
weakening or rewriting the existing public detector behavior. Use harmless,
neutral examples only. Expected language labels for semantic examples must
be reviewed by fluent speakers; unresolved examples should explicitly expect
`unknown`.

| Category | Neutral test material | Expected behavior |
|---|---|---|
| Ordinary English | “The library opens at nine every morning.” | `english` only if reviewed English-context evidence is sufficient; otherwise `unknown`. |
| Neutral English SMS-style | “Are you free for lunch later?”; “The meeting starts at three.” | Exercise clear English without scam or social-engineering content. Short or overly generic forms may remain `unknown`. |
| Short English phrase | “Good morning.”; “Thank you.” | Test abstention; do not force `english` from a short/common phrase without approved evidence. |
| English with digits and URL | “The timetable for 2028 is at https://example.com/schedule.” | Digits and URL contribute no English evidence; classify only from remaining linguistic context. |
| English names overlapping with Telugu indicators | `Nenu and Ela are in class today.` and related neutral name sentences. | Never `romanized_te` or `te_en` from the names/overlaps alone. Keep the exact audit case `unknown` unless reviewers approve stronger contextual English evidence. |
| Pure Telugu script | Existing neutral Telugu-script fixtures, with punctuation/digits variations. | Preserve existing `te` script-evidence behavior; non-linguistic additions do not alter it. |
| Romanized Telugu | Existing neutral examples such as `nenu college ki velthunnanu`. | Preserve `romanized_te` for reviewed positive cases; ambiguous/insufficient cases remain `unknown`. |
| Telugu-English mixed | Existing Telugu-script and Romanized Telugu examples with English words. | `te_en` only when both components pass independent evidence; never route to the English-only classifier. |
| Ambiguous and short Latin text | Common words, shared indicators, names, abbreviations, and short fragments. | `unknown` unless reviewed context supplies sufficient evidence. |
| Non-linguistic content | Empty/whitespace, numbers-only, punctuation-only, URL-only, emoji-only. | Detector returns `unknown`; API rejects empty/whitespace under request validation and does not create a classification. |
| Unsupported script | Neutral Hindi or another unsupported script. | `unknown`; do not map to English or Telugu. |
| Invalid API values | Missing, null, non-string, malformed, empty, whitespace, and over-limit bodies. | Explicit validation failure; no predictor call and no success-shaped response. |
| Routing safety | Monkeypatch/spy on `predict_message` for each language result. | Called only for eligible validated `english`; never called for `te`, `romanized_te`, `te_en`, or `unknown`. |
| Model isolation | Fixed existing English model inputs and classifier artifacts. | Existing predictions, preprocessing, response values, and error behavior remain unchanged for v1. |
| Privacy/determinism | Repeat cases; inspect results, errors, and history payloads. | Stable reason codes; no input text or matched spans in language output, logs, or new metadata. |

Regression coverage must retain all Phase 8.31–8.35.1 cases, including
Telugu Unicode and normalization, Romanized spelling variants and predicate
evidence, mixed-language positives and insufficient-evidence cases, invalid
inputs, URLs/numbers/emojis, and the English-name false-positive correction.
The existing individual Telugu/mixed functions must keep their current
contracts; English-only cases that they currently report as `unknown` must
not be reinterpreted inside those functions merely to add a combined
English result.

## 7. Evaluation methodology

### Data and annotation

- Assemble consented, anonymized, human-reviewed examples in each target
  category: English, Telugu script, Romanized Telugu, Telugu-English mixed,
  and unknown/unsupported. Include English names and incidental vocabulary
  overlaps, short text, URLs, numbers, punctuation, and realistic spelling
  variation without retaining identifiers or unredacted private messages.
- Have qualified English and Telugu reviewers label language/script
  contribution independently. Record disagreement and adjudicate using a
  documented process; unresolved examples remain `unknown` or an explicit
  ambiguity stratum.
- Keep examples from related authors, conversations, templates, or sources
  in only one split. Use a development set for rule refinement and a locked,
  independent test set for final evaluation. Do not tune against the final
  test set.
- The synthetic feature fixture is metadata-only and contains no language
  examples. It must not be used as evidence of detection accuracy.

### Metrics and routing-specific evidence

Report a confusion matrix across all five labels and per-category
precision/recall. For English one-vs-rest evaluation, report:

- **English false-positive rate:** non-English examples labeled `english`,
  divided by all gold non-English examples.
- **English false-negative rate:** gold English examples not labeled
  `english`, divided by all gold English examples. Report the `unknown`
  abstention portion separately so conservatism is visible.
- **Coverage/abstention:** fraction assigned a definitive supported language
  versus `unknown`; include rates by language, text length, and script
  profile.
- **False-English-routing rate:** gold non-English inputs that would reach
  the English classifier under the proposed gate. This is a primary routing
  safety measure, distinct from the English detector's overall accuracy.
- **Selective performance:** precision/recall among cases the detector
  labels definitively, alongside coverage. Do not hide abstentions by
  reporting only accuracy among accepted cases.

Set acceptance thresholds, including the maximum tolerable false-English
routing rate, before examining the locked evaluation results. The project
owners and reviewers must define those limits; this design invents no target
percentages or confidence values. Report uncertainty intervals and sample
counts where appropriate, plus errors and reviewer disagreements by
category.

Evaluate the English SMS classifier separately on an approved English SMS
test set. Language detector results do not prove classifier quality, and
classifier accuracy cannot be used to validate language labels. Preserve
golden v1 predictions and exact API response tests before and after any
future routing work.

## 8. Risks and limitations

- No English detector or five-way public detector currently exists.
- English and Romanized Telugu both use Latin letters; shared words,
  borrowings, spelling variation, names, short text, and code-switching can
  remain ambiguous even with reviewed rules.
- The existing Romanized Telugu lexicon is narrow. Its Phase 8.35.1
  predicate safeguard reduces the known name collision but can miss valid
  Romanized variants and does not prove broad language accuracy.
- The mixed detector uses a small English vocabulary and cannot reliably
  establish all meaningful mixed-language contributions.
- A conservative detector may return `unknown` often. That reduces unsafe
  routing but lowers classifier coverage; the tradeoff must be measured and
  approved.
- English SMS classifier behavior has not been validated for Telugu,
  Romanized Telugu, or `te_en`; it must not be used on those inputs.
- Handwritten neutral examples and feature-only synthetic fixtures do not
  establish production language accuracy or real-world false-positive and
  false-negative rates.
- The current screenshot OCR is English-only. This design does not add
  Telugu OCR or authorize routing OCR output as reliable language evidence.
- The existing endpoint remains language-unaware until a future versioned
  route is approved and deployed; the legacy endpoint limitation must be
  communicated to users and API consumers.

## 9. Go/no-go criteria

### Current decision: **NO-GO for English-gated classifier routing**

The detector cannot emit `english`, has no independent English evaluation,
and the existing route/UI cannot represent a no-classification result. It
would be unsafe to route by Latin script, absence of Telugu matches, or an
English model prediction.

### Go criteria for a separately approved implementation

Proceed only when all of the following are satisfied:

1. The five-label definitions and conservative abstention policy are
   approved, including what counts as meaningful English in mixed text.
2. A consented, anonymized, human-reviewed evaluation set covers each
   category and the known name/overlap, short-text, and unsupported-script
   cases; an independent held-out set is locked.
3. The English decision rules or evaluated lightweight alternative are
   deterministic, explainable, versioned, and shown to meet preapproved
   per-category and false-English-routing acceptance criteria.
4. Human review, disagreements, false positives, false negatives,
   abstention, and coverage are reported; `unknown` remains available.
5. English model regression tests establish unchanged model artifacts,
   preprocessing, predictions, probabilities, and legacy API behavior.
6. A versioned API and frontend contract represent `unsupported_language`
   and `needs_review` without inventing a model label, risk level, or
   confidence score.
7. Privacy review approves data collection, logging, result explanations,
   history metadata, and retention. No submitted text or matched private
   spans are stored for language detection.
8. Routing tests prove the English classifier is never called for `te`,
   `romanized_te`, `te_en`, `unknown`, or detector errors.

## 10. Recommended future implementation phases

These are future phases only; none is authorized or performed here.

1. **Define annotations and acceptance policy.** Approve label definitions,
   reviewer qualifications, consent/anonymization, ambiguity handling,
   data splits, and target false-English-routing and abstention criteria.
2. **Prepare the reviewed evaluation set.** Collect and adjudicate
   privacy-safe examples across English, Telugu script, Romanized Telugu,
   mixed-language, and unknown/unsupported categories.
3. **Compare standard-library English evidence candidates.** Evaluate
   reviewed contextual rules and, only if justified by data, a compact local
   character n-gram alternative. Do not select thresholds from intuition or
   simple word counts.
4. **Implement a combined detector in isolation.** Only after separate
   authorization, add the `english`/five-label decision while preserving
   the existing Telugu-specific functions, outputs, and false-positive
   regressions.
5. **Run independent evaluation and lock the decision policy.** Report
   confusion, false-positive/negative rates, routing risk, coverage,
   abstention, uncertainty, and limitations; proceed only if all approved
   criteria pass.
6. **Design and implement the versioned route separately.** Add strict
   validation and an explicit language/classification response union.
   Ensure unsupported/unknown inputs cannot call the English model.
7. **Update the frontend and verify compatibility.** Add explicit
   unsupported/uncertain presentation; keep v1 behavior stable and avoid
   silent fallback.
8. **Complete privacy, regression, and rollout review.** Recheck model
   artifact hashes, classifier outputs, API schemas, history behavior,
   error paths, logging, and URL/OCR independence before a staged release.

No code, tests, routes, frontend behavior, database schema, model artifact,
or configuration is changed by this design.
