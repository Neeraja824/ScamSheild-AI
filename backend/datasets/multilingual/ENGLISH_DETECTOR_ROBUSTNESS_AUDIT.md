# English Detector Robustness Audit

**Phase:** 8.40
**Audit date:** 2026-12-02
**Scope:** Independent testing and documentation only. No detector, test,
classifier, model, route, dataset, or application code was changed.

## Executive summary

The experimental `detect_english` helper recognizes several clear sentences
and safely abstains for the tested Telugu, Romanized Telugu, non-linguistic,
and unsupported-script cases. However, neutral probes exposed substantial
false-unknown behavior on ordinary English outside the hand-selected
vocabulary and an overlap safeguard that rejects a complete English sentence
containing the name `Ela`. Two malformed English-looking sequences also
produce a positive result because the heuristic finds listed words without
establishing a coherent construction.

No human-labeled non-English Latin-script corpus was available, so this audit
cannot estimate a real false-English rate. The findings and manually authored
examples do not establish real-world language accuracy.

**Recommendation: NO-GO for classifier routing or production use.** Keep the
detector experimental and separate from the English classifier pending
independent, human-reviewed evaluation and correction of the observed
robustness gaps.

## Methodology

- Read the detector, both language test files, the approved English prototype
  plan and routing design, and the previous independent Telugu audit report.
- Captured Git status and SHA-256 baselines before running tests. The
  worktree was already dirty: the detector and focused test were modified,
  and the independent test and four multilingual planning/report documents
  were untracked. These pre-existing changes were preserved.
- Ran a separate, in-memory matrix of 29 neutral probes spanning English
  structure and length, contractions, spellings, names, URL/digit/emoji
  handling, Telugu script, Romanized Telugu, mixed evidence, and malformed
  constructions. The probe did not modify or persist examples or results.
- Reviewed whether the independent English test examples were distinct from
  the implementation's evidence vocabulary. No additional test files were
  created because this audit is restricted to the requested document and
  existing tests must not be modified.
- Ran all requested test suites, Python syntax compilation, and
  `git diff --check`. Tests are regression checks, not a representative
  language evaluation.

## Audit results

### Clear English detected

The following neutral examples returned `english` with
`english_context_detected`:

| Example | Observation |
|---|---|
| `The garden looks peaceful after rain.` | Detected. |
| `The room is quiet.` | Detected. |
| `Are you ready for lunch?` | Detected. |
| `I will visit a museum after lunch.` | Detected. |
| `The café opens at noon.` | Detected; decomposed-accent normalization also agrees with NFC input. |
| `The teacher reads a book by the window. After lunch, we walk through a quiet garden. The student visits the museum.` | Detected; a longer paragraph containing known cues is accepted. |

English evidence remained detectable when a clear sentence was accompanied
by digits, punctuation, a URL, and an emoji. URL-only, digit/punctuation/
emoji-only, and whitespace-only inputs remained `unknown`.

### False-negative findings

Several valid, ordinary English sentences returned `unknown` with
`insufficient_english_context`:

| Example | Why it matters |
|---|---|
| `We read.` | A short, complete English sentence is not recognized. |
| `Please pass the salt.` | A common imperative is not recognized. |
| `We walk to the library each Saturday.` | Ordinary vocabulary outside the small lists is not recognized. |
| `Children are playing outside.` | Plural and progressive forms are not covered by the available cues. |
| `I can't find my keys.` | The contraction is split into tokens that do not match a supported context. |
| `It's a beautiful evening.` | Contraction tokenization and unsupported noun context result in abstention. |
| `The blue bicycle rolled downhill.` | Common content words and inflections fall outside the evidence lists. |
| `Mira reads a novel every night.` | A valid sentence with a name and unsupported content nouns is not recognized. |

The name-overlap guard is broader than the design's contextual safeguard:
`Ela walks to school.` returns `unknown` with
`telugu_transliteration_overlap`, despite having an ordinary English
subject-verb construction. Any occurrence of a Romanized Telugu indicator
currently returns ambiguity before English context is considered. This avoids
some false English/name collisions but creates false unknowns for English
names or incidental uses of those tokens.

These are reproducible examples of narrow vocabulary and pattern dependence,
not estimates of the false-unknown rate. The detector's own tests also show
that accepted English positives heavily reuse its recognized words.

### False-positive and malformed-input findings

No false-English result was demonstrated on a human-labeled non-English
sample; such a reference set was not available. The following malformed
English-looking inputs nevertheless returned `english` with
`english_context_detected`:

| Example | Observation |
|---|---|
| `The bird open is.` | A noun and a listed verb are enough to pass although the sequence is not a coherent English predicate. |
| `I will the garden walk.` | The look-ahead finds a listed noun and verb in an invalid order and accepts the input. |

These are observed over-acceptances relative to the approved plan's
requirement for coherent contextual evidence. They are not a measured
cross-language false-positive rate: the samples are malformed English-word
sequences, not independently labeled messages in another language. The
bounded token look-ahead does not validate grammatical roles or reject
contradictory word order.

### Telugu collision and evidence-precedence findings

- The exact Phase 8.35.1 regression, `Nenu and Ela are in class today.`,
  remains `unknown` for English, Romanized Telugu, and mixed-language
  detection.
- `Nenu invites Ela to a music class.` and `Ela and Nenu read the book
  today.` remain `unknown` for the relevant Telugu detectors; the English
  helper abstains on the indicator overlap.
- Clear Romanized Telugu probes such as `meeru ela unnaru` and
  `nenu ela velthunnanu` do not become English. The English helper returns
  `unknown`; the established detector still returns `romanized_te`.
- `nenu class ki velthunnanu today` remains `unknown` for English and
  `te_en` for the existing mixed detector. The English-only helper does not
  override the mixed result.
- Telugu Unicode and unsupported-script examples return `unknown` from the
  English-only helper. Existing Telugu-script and mixed detectors retain
  their established evidence behavior.

No Telugu-overrides-English regression was observed in this probe set.
`detect_english` is a standalone English-or-unknown helper, not the
five-language orchestrator; these observations do not validate combined
language resolution or routing.

### Result and robustness checks

Existing focused tests and runtime probes covered deterministic results,
stable explanation and uncertainty codes, the frozen result structure,
safe `TypeError` handling for non-string inputs, NFC equivalence, and
non-linguistic-only handling. URLs, digits, punctuation, and emojis did not
independently trigger English; meaningful English around them remained
detectable. Unsupported scripts and Telugu evidence caused abstention rather
than an English result.

### Independent-test quality

The independent test file is separate from the implementation, but its five
positive English examples are not lexically independent. They repeat
implementation cues such as `teacher`, `reads`, `book`, `window`, `student`,
`walks`, `garden`, `visit`, `museum`, `ready`, `lesson`, `timetable`, and
`available`. The test therefore verifies expected behavior for selected
patterns but does not independently establish generalization beyond those
patterns. The name-overlap and short-input negatives provide useful boundary
checks, but there are no human-reviewed labels, broader Latin-script language
negatives, varied contraction/spelling positives, or independent
out-of-vocabulary English positives.

## Test and verification results

Commands were run from `backend` using `python -m pytest`:

| Suite | Result |
|---|---:|
| English-specific focused tests (`test_language_detection.py -k english`) | 50 passed, 90 deselected |
| Existing language detector suite | 140 passed |
| Independent language detector suite | 72 passed |
| Related multilingual, synthetic-feature, and rule-engine suites | 78 passed |
| Full backend suite | 334 passed, 1 warning |
| Python syntax compilation of the detector and both test files | Passed |
| `git diff --check` | Passed for the tracked diff; the new audit document separately passed a trailing-whitespace check |

The full backend run emitted one existing `StarletteDeprecationWarning`:
using `httpx` with `starlette.testclient` is deprecated. No test failures
occurred. The focused count is a subset of the full language suite and should
not be added to the other suite counts.

## Known limitations and recommended follow-up

1. The lexical and grammatical evidence lists are too narrow for ordinary
   English recall; contractions, inflections, common vocabulary, and short
   complete sentences frequently abstain.
2. The global transliteration-token veto suppresses contextual English
   sentences containing overlapping names. Future correction should retain
   the Phase 8.35.1 Telugu false-positive guard while allowing independently
   strong English context to be evaluated.
3. Token co-occurrence can accept malformed constructions. Future tests
   should include the two reproduced examples and require coherent evidence,
   not merely listed terms appearing in a bounded window.
4. The independent positive cases reuse implementation vocabulary. Add
   separately authored, out-of-vocabulary English and negative examples
   only under a separately approved test change, and do not tune against a
   locked evaluation set.
5. Before any routing decision, obtain consented, anonymized,
   human-reviewed English, Telugu-script, Romanized Telugu, mixed, and
   ambiguous examples. Predefine acceptance criteria and report the
   five-category confusion matrix, English precision/recall, false-English
   rates by Telugu category, English false-unknown rate, and abstention.
6. Manually written examples and passing regression suites are not
   production accuracy evidence. Keep the existing English classifier,
   its inputs, and application routes unchanged until independent evaluation
   and compatibility review pass.

## Protected-file hash comparison

The following 15 protected files were hashed before testing and again after
the audit. All hashes match. The new audit document is not a protected
baseline file.

| Protected file | Baseline SHA-256 | Final SHA-256 | Result |
|---|---|---|---|
| `backend/ml/language_detection.py` | `08B6A67613E3A1D74F1F5B8573C4EA81594312FB846FD8A2B694AB5AD50FE106` | `08B6A67613E3A1D74F1F5B8573C4EA81594312FB846FD8A2B694AB5AD50FE106` | Match |
| `backend/tests/test_language_detection.py` | `EE36D237C6961B8E8B1CE051B2D7C0B8A980014A0A6F96202B005E7BC6CC140F` | `EE36D237C6961B8E8B1CE051B2D7C0B8A980014A0A6F96202B005E7BC6CC140F` | Match |
| `backend/tests/test_language_detection_independent.py` | `DEB99C94C8005D12940505E16A8DD870056D488352F4EDC574F4E8619DB7CA66` | `DEB99C94C8005D12940505E16A8DD870056D488352F4EDC574F4E8619DB7CA66` | Match |
| `backend/datasets/multilingual/ENGLISH_DETECTION_PROTOTYPE_PLAN.md` | `F45D468267FF4F62C14F8F6D182F995B73B8738584081B1FCEEB8238BC49B796` | `F45D468267FF4F62C14F8F6D182F995B73B8738584081B1FCEEB8238BC49B796` | Match |
| `backend/datasets/multilingual/ENGLISH_DETECTION_AND_ROUTING_DESIGN.md` | `C82175A21B6E0565E79317B51BC05F8CB0BEE70C7323B711CA6088DADB9F3BCD` | `C82175A21B6E0565E79317B51BC05F8CB0BEE70C7323B711CA6088DADB9F3BCD` | Match |
| `backend/datasets/multilingual/INDEPENDENT_LANGUAGE_DETECTION_TEST_REPORT.md` | `5446672017F86F8999E80824D2CED1BB38A48F7C7FD81681E9E39E7705BE4FD8` | `5446672017F86F8999E80824D2CED1BB38A48F7C7FD81681E9E39E7705BE4FD8` | Match |
| `backend/ml/predict.py` | `36ACD13EFAB76287A084F55674BB6B48A4BDFED328C9B0EE68894337E21CFB12` | `36ACD13EFAB76287A084F55674BB6B48A4BDFED328C9B0EE68894337E21CFB12` | Match |
| `backend/ml/indicator_rule_engine.py` | `C7BF1A206CCF4A7C61A0D0D1EDC2F53A054502E65BA8BB4E0DC842EE6FCFA550` | `C7BF1A206CCF4A7C61A0D0D1EDC2F53A054502E65BA8BB4E0DC842EE6FCFA550` | Match |
| `backend/main.py` | `F85D8A8ED26811512C1738D15CA2A2A4F3A8B72172A4F1D13B8B3BD60998B1BC` | `F85D8A8ED26811512C1738D15CA2A2A4F3A8B72172A4F1D13B8B3BD60998B1BC` | Match |
| `backend/scan_history.py` | `E76B1BE36B4CA022ECFEDBF80EDEF6DB7E3A2AC111AA8D8EB9788DF37CC39871` | `E76B1BE36B4CA022ECFEDBF80EDEF6DB7E3A2AC111AA8D8EB9788DF37CC39871` | Match |
| `backend/datasets/sms_spam_collection.csv` | `A2A516488914501DDAA84CCC9FAB65800803255089F318B55E94CD140E59C530` | `A2A516488914501DDAA84CCC9FAB65800803255089F318B55E94CD140E59C530` | Match |
| `backend/datasets/sms-spam-collection.zip` | `1587EA43E58E82B14FF1F5425C88E17F8496BFCDB67A583DBFF9EEFAF9963CE3` | `1587EA43E58E82B14FF1F5425C88E17F8496BFCDB67A583DBFF9EEFAF9963CE3` | Match |
| `backend/models/sms_spam_classifier.joblib` | `BFEE2406A3CB59DD7679F212FB980D8A13F7DDCCE876B071E465D1FFFC54280E` | `BFEE2406A3CB59DD7679F212FB980D8A13F7DDCCE876B071E465D1FFFC54280E` | Match |
| `backend/models/sms_tfidf_vectorizer.joblib` | `1DFC6CBCB0390BEF00AD6782A4CEEC1095D977841300BB7C7F1636FD672DB8C9` | `1DFC6CBCB0390BEF00AD6782A4CEEC1095D977841300BB7C7F1636FD672DB8C9` | Match |
| `backend/datasets/multilingual/synthetic_feature_test_cases.csv` | `964B724B125080B2217D4E96E81F417C021C66501B4958644B247F1D91D0757F` | `964B724B125080B2217D4E96E81F417C021C66501B4958644B247F1D91D0757F` | Match |

## Final status

Only `backend/datasets/multilingual/ENGLISH_DETECTOR_ROBUSTNESS_AUDIT.md`
was created for Phase 8.40. The pre-existing modified and untracked files
listed in the baseline status remain preserved. No implementation correction,
model training, classifier routing, or application integration was performed.
