# Synthetic Feature Test Cases

## Purpose and scope

This file is a synthetic, structured test fixture for feature-level detection
logic. It contains **abstract Boolean indicators only**. It contains no
message text, genuine user messages, personal information, URLs, or scam
scripts.

The test cases exercise abstract combinations, including isolated indicators,
expected and unsolicited communication, multiple warning signals, and
conflicting or ambiguous cases. These principles apply:

- Urgency alone does not prove a scam.
- A payment request alone does not prove a scam.
- Impersonation is a warning indicator, not automatic proof.
- A sensitive-information request needs context.
- Expected communication may still contain suspicious indicators.
- Ambiguous or conflicting cases should be reviewed by a human.
- Multiple indicators can increase concern, but do not establish certainty.

Isolated urgency, impersonation, payment-request, and
sensitive-information-request profiles are categorized as
`needs_human_review`; this is not an automatic scam decision.
`expected_test_category` describes a test scenario, not a reviewed message
label or a claim about a real communication.

## Counts

There are 93 rows, with 31 cases for each language metadata category:

| Language code | Cases |
|---|---:|
| `te` | 31 |
| `romanized_te` | 31 |
| `te_en` | 31 |

Test category counts are:

| Expected test category | Cases |
|---|---:|
| `expected_communication` | 18 |
| `unsolicited_promotion` | 18 |
| `suspicious_communication` | 9 |
| `potential_deception_or_fraud` | 18 |
| `needs_human_review` | 30 |

Every row has `is_synthetic=true` and `source_type=synthetic`.

Each language category includes an expected-communication-only case,
urgency-only, impersonation-only, payment-request-only,
sensitive-information-request-only, and unsolicited-promotion-only cases.
It also includes urgency plus payment, impersonation plus payment,
impersonation plus a sensitive-information request, combinations with
multiple indicators, and conflicting expected-communication/risk-indicator
profiles. The isolated risk-indicator cases are marked for human review, not
scam.

## Limitations

The language codes are metadata strata only. Since no text is present, this
file cannot test Telugu script, Romanized Telugu, code-mixing, language
identification, or Telugu language understanding. It cannot train an NLP text
classifier or demonstrate real-world scam detection accuracy.

The feature combinations and expected categories are hand-specified test
fixtures, not human-reviewed annotations, evidence of actual scams, or
consented examples. Some rows intentionally repeat an indicator profile
within the same category to provide repeated test cases with distinct IDs.
There are no duplicate complete rows or IDs, and no identical feature profile
is assigned conflicting categories. Repeated feature profiles are not
independent evidence. The schema has no human-review status field because
these are test cases, not collected or annotated messages.

The category `potential_deception_or_fraud` is not an automatic scam verdict.
The fixture does not define application rule outputs or prove how a detector
should decide a real case.

## Separation from project data

Keep this fixture separate from `telugu_collection_template.csv`, the UCI
English dataset, `multilingual_messages.csv`, and all model artifacts. It is
not wired into the multilingual preparation pipeline or any API, frontend,
or training workflow. Do not copy it into a genuine collection or use it for
model training or evaluation.

This file uses a feature-test schema, not the genuine collection schema. In
particular, its `source_type=synthetic` value is specific to this fixture and
is not the collection validator's `synthetic_generated` source type. The
genuine collection validator is not intended to validate this file.
