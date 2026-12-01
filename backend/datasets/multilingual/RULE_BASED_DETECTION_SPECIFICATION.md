# Rule-Based Detection Specification

## Status and scope

This document proposes safety and explainability requirements for a future
rule-based communication review system. It does not implement rules or define
an automatic Boolean-feature classifier. The six indicators below are
abstract cues, not verified facts, message labels, or proof of fraud. Decisions
about real communications require relevant context and evidence beyond these
indicators.

The proposed outcomes are `legitimate`, `spam`, `scam`, and `needs_review`.
`needs_review` means that evidence is insufficient, missing, ambiguous, or
conflicting; it must not be treated as a fourth training label or silently
converted to another outcome. When the evidence does not meet the stated
requirements for an outcome, use `needs_review`.

## Indicator meanings and limitations

An indicator records that a cue was detected or reported; its presence does
not establish that the cue was interpreted correctly or that a communication
is harmful. Indicator extraction must be evaluated separately from decision
rules.

| Indicator | Intended meaning | Limitations and context needed |
|---|---|---|
| `urgency_indicator` | Urgent, time-sensitive, or pressure-inducing language may be present. | Genuine notices can be urgent. Urgency alone must never establish a scam; consider the claimed event, sender authenticity, and independently verifiable context. |
| `impersonation_indicator` | The communication may claim or imitate an identity or organization. | A detected resemblance or claim is a warning, not proof of false identity or intent. Verify identity using a trusted channel independent of the communication. |
| `payment_request_indicator` | The communication may request money, a transfer, or another payment action. | Legitimate services and transactions request payment. Payment alone must never establish a scam; assess whether the request is expected, authorized, and accurately represented. |
| `sensitive_information_request_indicator` | The communication may request credentials, codes, personal information, or other sensitive data. | Some legitimate workflows request information in an appropriate, secure context. Determine what is requested, why, through which channel, and whether the request is authorized. Do not solicit or expose sensitive data during review. |
| `unsolicited_promotion_indicator` | The communication may be promotional and not requested by the recipient. | Unwanted or bulk promotion may be spam, but an unsolicited offer is not necessarily deceptive or fraudulent. Consider recipient preference and evidence of deception separately. |
| `expected_communication_indicator` | The recipient may have been expecting a communication of this general kind. | Expectation is not sender authentication and does not guarantee safety. An expected interaction can still be impersonated, compromised, deceptive, or inappropriate. Verify the actual sender and request independently where needed. |

The fixture currently stores indicators as `true` or `false`. A future
implementation must also represent unavailable, unassessed, or indeterminate
values explicitly (for example, as unknown/null with provenance). Unknown
must not be coerced to false, counted as absence of risk, or used to justify
`legitimate`. Record how and when each indicator was assessed.

## Safe decision principles

1. Urgency alone never establishes that a communication is a scam.
2. A payment request alone never establishes that a communication is a scam.
3. Impersonation is a warning indicator, not proof of impersonation or fraud.
4. Sensitive-information requests require context, including purpose,
   authorization, and channel.
5. Unsolicited promotion may indicate spam, but does not by itself establish
   fraud.
6. Expected communication does not automatically guarantee safety or verify
   the sender.
7. Multiple indicators may increase concern and motivate verification, but
   do not prove fraud or substitute for evidence.
8. Conflicting or ambiguous indicators, or insufficient context, require
   human review.
9. Missing, unknown, or unassessed indicators remain unknown; they must not be
   silently treated as false.
10. Keep `legitimate`, `spam`, `scam`, and `needs_review` distinct. Do not map
    a review state, a suspicious profile, or an abstract fixture category to
    a scam verdict.

No automatic rule may declare `scam` solely from any Boolean feature
combination. In particular, adding indicators or counting them is not a
replacement for evidence of deception or fraudulent intent.

## Proposed decision framework

These are evidence requirements for a future system or reviewer, not executable
conditions. Apply them to the communication and its safe, relevant context,
not to a Boolean profile alone. If evidence is insufficient or indicators
conflict, choose `needs_review`.

### `legitimate`

- **Meaning:** Available evidence supports that the communication is genuine,
  appropriately expected or authorized, and neither deceptive nor unwanted
  promotional/bulk messaging.
- **Evidence required:** Context sufficient to support the sender's identity
  and the communication's purpose or authorization. Where a cue raises a
  concern, resolve it using reliable evidence independent of the message.
- **Must not trigger it:** Merely having no detected warning indicators,
  having an expected-communication indicator, or having unknown indicators.
  Absence of a cue is not proof of authenticity.
- **Limitations:** Authenticity and expectation may not be verifiable from
  the communication alone. A legitimate decision is limited to the evidence
  reviewed and should be revisited if context changes.

### `spam`

- **Meaning:** Available evidence supports unwanted or unsolicited
  promotional/bulk communication, without adequate evidence of deception or
  fraudulent intent.
- **Evidence required:** Evidence that the communication is unwanted or
  promotional/bulk, plus enough context to distinguish it from a deceptive
  attempt. If fraud evidence is established, use `scam`, not `spam`.
- **Must not trigger it:** An unsolicited-promotion indicator alone, a
  payment request, urgency, or an offer without evidence that it is unwanted
  promotion. Do not call a communication spam solely because it is
  unfamiliar.
- **Limitations:** Recipient preferences and campaign context may be unknown.
  When unwantedness or deceptive intent cannot be distinguished, use
  `needs_review`.

### `scam`

- **Meaning:** Reliable evidence supports deception or fraudulent intent, such
  as a materially false identity or claim used to obtain money, access, or
  sensitive information.
- **Evidence required:** Specific, explainable evidence of deception or
  fraudulent intent, supported by relevant context or verification beyond
  the six abstract indicators. Reviewers should be able to state what is
  deceptive and why the evidence supports that conclusion.
- **Must not trigger it:** Any single indicator, any count or combination of
  Boolean indicators by itself, the fixture's `suspicious_communication` or
  `potential_deception_or_fraud` categories, missing indicators, or an
  unverified suspicion.
- **Limitations:** Intent and authenticity can be difficult to establish.
  Indicators can prioritize safe verification but are not a substitute for
  it. If the evidence does not meet the required standard, use
  `needs_review`, not a guessed scam verdict.

### `needs_review`

- **Meaning:** A human must assess the communication because evidence is
  insufficient, missing, unknown, ambiguous, or conflicting.
- **Evidence required:** This is the safe outcome when the requirements for
  `legitimate`, `spam`, or `scam` have not been met; no positive proof of
  wrongdoing is required.
- **Must not trigger it:** A rule must not silently resolve uncertainty by
  treating unknown values as false or by forcing the case into another
  outcome. Conversely, the presence of a warning indicator does not establish
  that a person has already reviewed the case.
- **Limitations:** Review is a status, not a finding that the communication is
  harmful. Explain what context is missing or what evidence conflicts, and
  request only safe, non-sensitive information if more context is necessary.

## Explainability requirements

A future result should provide a concise, evidence-bounded explanation that:

- Lists which indicators were detected, which were not detected, and which
  were unknown or not assessed. It should distinguish those states and avoid
  presenting an unknown as a negative finding.
- Describes why the outcome was selected and identifies the relevant
  contextual evidence. If indicators only increased concern, say that they
  prompted review or verification rather than proving fraud.
- States that urgency, payment requests, impersonation, sensitive-information
  requests, unsolicited promotion, and expected communication are not proof
  by themselves, as relevant to the case.
- Clearly identifies when human review is required, including missing
  context, unknown indicators, conflicting signals, and insufficient evidence.
- Avoids unsupported certainty, invented facts, and instructions to disclose
  credentials, codes, payment details, or other sensitive information.

Explanations must not reproduce realistic scam messages or expose private
content. A future interface should provide a safe way to verify a sender
independently rather than encouraging the user to engage with a suspicious
communication.

## Testing strategy

The existing 93-row
[`synthetic_feature_test_cases.csv`](./synthetic_feature_test_cases.csv)
contains abstract Boolean feature profiles in three language-metadata strata.
Its `expected_test_category` values describe fixture scenarios, not reviewed
message labels or rule outputs. The fixture has no message text and is
synthetic; it cannot establish language understanding or real-world
performance.

Use the fixture in distinct testing activities:

1. **Feature fixture validation:** Continue checking the CSV schema, row
   counts, allowed values, unique IDs, synthetic provenance, and presence of
   intended isolated, combined, and conflicting profiles. This checks fixture
   integrity and coverage only; it does not test decision behavior.
2. **Rule behavior testing:** Only after separately approving and implementing
   a rule engine, test its output and explanation against explicit expected
   outcomes. Include cases showing that isolated urgency, payment,
   impersonation, or sensitive-information indicators do not produce a scam
   verdict; expected communication does not suppress other concerns;
   promotion alone does not establish fraud; unknown values are preserved;
   and ambiguous or conflicting evidence yields `needs_review`. Do not treat
   `potential_deception_or_fraud` as an expected `scam` output or derive
   runtime decisions mechanically from these fixture categories. The fixture
   contains no `scam` category and cannot by itself validate evidence-based
   scam determinations.
3. **NLP language understanding evaluation:** This requires a separate,
   appropriately governed corpus of text and language-specific annotations
   with suitable Telugu-script, Romanized Telugu, and code-mixed coverage.
   The abstract fixture has no message text, so its language values cannot
   test Telugu understanding, script handling, or language identification.
4. **Real-world accuracy evaluation:** This requires a separate, representative
   and safely collected evaluation set with trustworthy labels and an
   appropriate review process. Report its scope and limitations. Results on
   the synthetic feature fixture are not real-world accuracy, prevalence, or
   evidence that the system is safe in deployment.

These activities answer different questions and must be reported separately.
The 93 cases are suitable only as a small future input for abstract feature
rule tests, not as NLP training data or real-world evaluation evidence.

## Non-integration and restrictions

This specification creates no detection code, API or frontend behavior, and
does not change any dataset, test, model, or existing functionality. The
synthetic fixture remains separate from collection data, the English UCI
dataset, and model training or evaluation workflows.
