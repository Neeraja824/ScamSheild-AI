# Independent Language Detector Test Report

## Original false positive and root cause

An English sentence using `Nenu` and `Ela` as names is treated as Telugu
evidence because both tokens belong to separate Romanized Telugu indicator
groups. For example, `Nenu and Ela are in class today.` currently returns
`romanized_te`; it also returns `te_en` because `class` and `today` are in
the mixed detector's English evidence vocabulary. This conflicts with the
documented safeguards against treating names or incidental terms as
meaningful language evidence.

The prior Romanized rule required three distinct Latin tokens and indicators
from two groups. In the example, `Nenu` matched group 1 and `Ela` matched
group 2; ordinary English words supplied the remaining token count. The mixed
detector reused that Romanized result and separately found two English
vocabulary terms, so it inherited the false positive.

## Phase 8.35.1 correction

Romanized detection now requires all prior evidence plus at least one
action/state/preference indicator from the existing third Telugu indicator
group. Thus two name-like matches from groups 1 and 2 cannot independently
qualify. The previous token and group-count requirements remain in place; no
new vocabulary or language label was introduced. The mixed detector inherits
this stricter Telugu gate.

This rule is grounded in the existing positive regression examples, which
contain a token from the third group. It is still a lexical safeguard, not a
semantic guarantee. Romanized phrases without a recognized third-group token
may now remain `unknown`, and name collisions with a third-group token are
still possible.

## Scope and method

The audit uses a separately authored pytest matrix in
`backend/tests/test_language_detection_independent.py`. Inputs are short,
neutral examples; no classifier, dataset, application route, model, or
network service is used. The detector and both test files were changed only
for this approved false-positive correction and its regression coverage.

## Test matrix

| Category | Independent coverage |
|---|---|
| Telugu Unicode | Neutral Telugu script, digits/punctuation, canonical normalization, one-letter insufficiency, and Telugu mixed with Latin. |
| Romanized Telugu | Several neutral indicator combinations, spelling variants, one-indicator and short inputs, and English-only/name-like text. |
| Telugu-English mixed | Telugu-script and Romanized inputs with multiple English words, punctuation/digits, and insufficient Telugu or English evidence. |
| Unknown/unsupported | English-only text, Hindi, number/URL/emoji/punctuation-only input, empty/whitespace, short text, conflicting scripts, and invalid input types. |
| Determinism/safety | Repeated results, input preservation, no text in results, no console output, blocked file/network calls, and standard-library-only imports. |

The new matrix contains 53 pytest cases. It uses separately selected examples
and checks public result codes, status, explanation codes, and uncertainty
reasons where applicable.

## Test results

| Suite | Result |
|---|---:|
| Focused language detector tests | 104 passed |
| Independent detector audit | 53 passed |
| Multilingual dataset and synthetic-feature tests | 31 passed |
| Indicator rule-engine tests | 47 passed |
| Full backend suite | 279 passed |
| Python syntax checks | Passed |
| `git diff --check` | Passed |

The full suite also reports one Starlette `TestClient` deprecation warning.
The exact input `Nenu and Ela are in class today.` and two related neutral
English-name examples now return `unknown` from both the Romanized and mixed
detectors. Positive Romanized examples and both Telugu-script and
Romanized-English mixed examples continue to pass.

## Coverage assessment

The existing language tests cover the principal script thresholds,
Romanized indicator groups, mixed-language vocabulary threshold,
non-linguistic input, invalid types, privacy-safe results, and repeatability.
The independent matrix probes these boundaries with separate examples and
adds an English-name collision case absent from the existing suite. Existing
Phase 8.31–8.34 tests and relevant regression suites pass. The independent
false-positive assertions that failed before the correction now pass.

## False-positive and false-negative risks

- **Reduced, not eliminated, name collision risk:** Requiring a third-group
  action/state/preference term prevents the observed group-1/group-2 names
  from triggering the detector. A name or incidental token that overlaps
  with a third-group form could still create a false positive.
- **Possible Telugu-script false positives:** The `te` rule counts Telugu
  block letters and does not determine whether they form meaningful language
  content, a name, or a fragment. Its code is explicitly script evidence,
  not semantic identification.
- **Possible Romanized/mixed false negatives:** The reviewed-in-code token
  sets are narrow, and requiring third-group evidence increases the chance
  that a valid Telugu phrase without a listed action/state/preference token
  remains `unknown`. Valid spellings or English words outside the sets may
  also be missed.
- **Unresolved ambiguity:** Script coexistence and borrowed words do not show
  whether both languages contribute meaningfully. The fixed examples cannot
  settle this without fluent human review.

## Protected-file hashes and scope

Baseline and final SHA-256 hashes match for datasets, model artifacts, the
synthetic fixture, and rule engine. The detector and test hashes changed as
intended:

| File | Baseline SHA-256 | Final SHA-256 | Result |
|---|---|---|---|
| `backend/datasets/sms_spam_collection.csv` | `A2A516488914501DDAA84CCC9FAB65800803255089F318B55E94CD140E59C530` | `A2A516488914501DDAA84CCC9FAB65800803255089F318B55E94CD140E59C530` | Match |
| `backend/datasets/sms-spam-collection.zip` | `1587EA43E58E82B14FF1F5425C88E17F8496BFCDB67A583DBFF9EEFAF9963CE3` | `1587EA43E58E82B14FF1F5425C88E17F8496BFCDB67A583DBFF9EEFAF9963CE3` | Match |
| `backend/models/sms_spam_classifier.joblib` | `BFEE2406A3CB59DD7679F212FB980D8A13F7DDCCE876B071E465D1FFFC54280E` | `BFEE2406A3CB59DD7679F212FB980D8A13F7DDCCE876B071E465D1FFFC54280E` | Match |
| `backend/models/sms_tfidf_vectorizer.joblib` | `1DFC6CBCB0390BEF00AD6782A4CEEC1095D977841300BB7C7F1636FD672DB8C9` | `1DFC6CBCB0390BEF00AD6782A4CEEC1095D977841300BB7C7F1636FD672DB8C9` | Match |
| `backend/datasets/multilingual/synthetic_feature_test_cases.csv` | `964B724B125080B2217D4E96E81F417C021C66501B4958644B247F1D91D0757F` | `964B724B125080B2217D4E96E81F417C021C66501B4958644B247F1D91D0757F` | Match |
| `backend/ml/indicator_rule_engine.py` | `C7BF1A206CCF4A7C61A0D0D1EDC2F53A054502E65BA8BB4E0DC842EE6FCFA550` | `C7BF1A206CCF4A7C61A0D0D1EDC2F53A054502E65BA8BB4E0DC842EE6FCFA550` | Match |
| `backend/ml/language_detection.py` | `139EBFD17B0E2B450326F7780E01608E54B3AB189023315505A715B006A60230` | `855D5A4A4A4BE88497479C53C505B30430D763466C092BAF0FBFA0611B550DAD` | Expected change |
| `backend/tests/test_language_detection.py` | `9EFCCC9621638F1F09C9379C5644BB387FAD0AFF9EE2043F119D0143D842008B` | `DA8356CD2664FD9B8EA3FC6C9196DEF683C3265C532E2405F83B6292EEA04666` | Expected change |
| `backend/tests/test_language_detection_independent.py` | `2DCC15E70A3EC88CC1C076BD8BFCEBD5AA3B4E457AFA7E764A2B0E43DA2C8C3E` | `E83E60DC650B5340BB7614BF0F0B621F0F8BD689D28D9E2C6FEC13F7A16E3925` | Expected change |

The audit report was updated as requested. No existing unrelated changes
were overwritten.

Handwritten examples validate only fixed lexical and script boundaries. They
cannot establish language accuracy, transliteration coverage, or the meaning
of real code-switching. Human-reviewed, consented Telugu, Romanized Telugu,
English, mixed-language, and ambiguous examples are still required for
independent language-specific evaluation. The observed false positive should
remain covered by regression tests; this heuristic correction does not
establish real-world accuracy. The detector is experimental and not
production validated. No model training or application integration occurred.
