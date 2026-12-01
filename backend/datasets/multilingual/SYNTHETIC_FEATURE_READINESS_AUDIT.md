# Synthetic Feature Dataset Integration Readiness Audit

## 1. Audit scope

Reviewed:

- `synthetic_feature_test_cases.csv`
- `SYNTHETIC_FEATURE_TEST_README.md`
- `test_synthetic_feature_dataset.py`
- `ANNOTATION_GUIDELINES.md`
- The multilingual preparation pipeline and the existing UCI preparation and
  model training paths
- References in backend preparation/training/API code and frontend source

This report was refreshed during Phase 8.21 after expanding abstract feature
scenarios and their tests. No application logic, training path, API, frontend,
or model was changed.

## 2. Dataset summary

The fixture has 93 rows: 31 for each language metadata value (`te`,
`romanized_te`, and `te_en`). Category counts are 18
`expected_communication`, 18 `unsolicited_promotion`, 9
`suspicious_communication`, 18 `potential_deception_or_fraud`, and 30
`needs_human_review`. Rows contain only Boolean indicators, categorical
metadata, and synthetic test-case IDs. All rows have `is_synthetic=true` and
`source_type=synthetic`.

There are 27 distinct indicator profiles per language out of 64 possible
Boolean combinations. The remaining 37 profiles per language are not
represented; some combinations may not be meaningful, and the fixture is not
an exhaustive truth table. Repeated profiles do not have duplicate complete
rows or conflicting expected categories.

## 3. Feature coverage

| Area | Finding |
|---|---|
| Expected communication | Covered alone and with urgency and/or payment-request indicators. |
| Unsolicited promotion | Covered alone and combined with urgency and/or payment request. |
| Urgency alone | Present once per language and categorized as `needs_human_review`, not as a scam verdict. |
| Impersonation alone | Present once per language and categorized as `needs_human_review`, not as automatic proof. |
| Payment request alone | Present once per language and categorized as `needs_human_review`, not as a scam verdict. |
| Sensitive-information request alone | Present once per language and categorized as `needs_human_review`; the indicator still requires context. |
| Multiple indicators together | Covered, including urgency plus payment, impersonation plus payment, impersonation plus a sensitive-information request, and combinations of three or more indicators. |
| Ambiguous combinations | Covered under `needs_human_review`, including signals with insufficient or conflicting context. |
| Conflicting indicators | Covered, including expected communication together with impersonation or sensitive-information indicators. |
| Single indicators versus a scam decision | The fixture contains no `scam` test category and marks isolated risk indicators for human review. It does not execute a rule engine or prove runtime behavior. |

`expected_test_category` is an abstract fixture category, not one of the
project's message labels. In particular, `suspicious_communication` must not
be treated as equivalent to `scam`.

## 4. Missing test scenarios

- Only 27 of 64 possible Boolean profiles are represented for each language
  value. The other 37 profiles per language are absent; some combinations may
  not be semantically useful.
- The test suite verifies that isolated and combined profiles exist and have
  the documented abstract categories. It does not invoke a rule engine or
  assert actual runtime decisions.
- `needs_human_review` is fixture metadata, not an implemented application
  action. There is no explicit rule-output schema such as “not scam,”
  “spam-only,” or “defer.”
- There is no confidence, evidence, sender-verification, frequency, or
  detailed context field. The fixture cannot express every distinction in
  the annotation guidelines.

## 5. Language limitations

The three language values are metadata labels only. The CSV has no
message/text/content field and contains no Telugu script or Romanized Telugu
message text. Its IDs and categorical values are not language samples.

Consequently, the fixture cannot measure script handling, language
identification, code-mixing, Telugu language understanding, or real-world
Telugu scam detection accuracy.

## 6. Integration status

No application integration was found:

- The multilingual preparation pipeline reads explicit UCI, pinned synthetic
  source, and manual-template paths; it does not read this fixture.
- The existing model trainer reads the prepared UCI dataset and requires
  `message` and `label` columns. This fixture has neither.
- No evaluation script or backend API references this CSV or its
  `expected_test_category` field.
- No frontend source references the fixture.

The only project references found are the fixture itself, its README, and its
structural test. It is not integrated into data preparation, model training
or evaluation, backend APIs, or frontend behavior.

## 7. Risks and limitations

- Test categories could be misread as message labels or as calibrated model
  outcomes; they are neither.
- Isolated urgency, impersonation, payment, and sensitive-information
  indicators are tagged `needs_human_review`; this metadata does not make the
  application defer or prevent a scam classification.
- `potential_deception_or_fraud` describes an abstract test profile, not a
  verified fraud conclusion.
- Metadata strata do not demonstrate language-specific behavior.
- The fixture is synthetic and hand-specified. Its repeated profiles and
  limited feature matrix are not independent evidence about fraud prevalence
  or detector performance.
- The fixture is not approval for NLP training, dataset integration, or
  real-world accuracy claims.

## 8. Recommended next steps

1. Define rule outputs separately from these descriptive categories,
   including whether isolated risk indicators defer to human review.
2. When rule logic is separately approved and implemented, add rule-level
   tests that assert single cues do not by themselves produce a scam decision
   and that conflicting or insufficient context can result in review.
3. Add only additional abstract Boolean cases needed for those rule
   boundaries; keep the fixture out of the NLP pipeline.
4. Preserve separation between this fixture and any future consented Telugu
   message collection.

## 9. Final readiness decision

**READY WITH CONDITIONS**

The fixture now contains explicit isolated, combined, ambiguous, and
conflicting abstract scenarios, including isolated risk indicators tagged for
human review. It is suitable as a small input set for future feature-level
rule tests, conditional on rule-output semantics being defined. It is not
connected to a rule engine, and the tests do not verify application behavior.
No single indicator should be treated as proof of a scam. This decision is not
approval for NLP training, genuine-data evaluation, or real-world Telugu
scam-detection accuracy claims.

## Verification

- `python -m pytest tests/test_synthetic_feature_dataset.py -q` from
  `backend`: **17 passed**.
- `python -m pytest tests/test_multilingual_dataset.py -q` from `backend`:
  **14 passed**.
- `python -m pytest tests -q` from `backend`: **75 passed**, with one
  third-party Starlette deprecation warning.
- `git diff --check`: passed.
- Protected UCI files, raw synthetic source, prepared multilingual export,
  English model artifacts, and both collection templates had unchanged
  SHA-256 hashes during the audit.
