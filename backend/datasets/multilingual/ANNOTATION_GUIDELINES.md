# Telugu Message Annotation Guidelines

These guidelines are for voluntary, anonymized message contributions in Telugu
script, Romanized Telugu, Telugu-English, and English. They define how to assign
the project's `legitimate`, `spam`, and `scam` labels without treating every
non-scam message as legitimate.

The examples in this document are **synthetic illustrations only**. They were
written to explain the rules; they are not collected messages and must never be
added to a dataset.

## Label definitions

### `legitimate`

Use only when the available context supports that the communication is genuine
and expected, and it is not deceptive or unwanted promotional/bulk messaging.
Examples may include an expected service update or a personal message from a
known contact. A message is not legitimate merely because it has no obvious
scam cue.

### `spam`

Use for unsolicited or unwanted bulk promotional messages when there is no
adequate evidence of deception or fraudulent intent. Unwanted advertising can
be spam even when the offer itself is genuine.

### `scam`

Use when there is evidence of deception, impersonation, fraudulent payment,
credential or personal-information theft, or another dishonest attempt to gain
money or access. When deceptive intent is established, use `scam` rather than
`spam`, even if the message is also unsolicited.

### Needs review

`needs_review` is a review status, not a fourth training label. Use it when
context is missing, the message could fit more than one label, reviewers
disagree, or there is not enough evidence to distinguish legitimate
communication, unwanted promotion, and fraud. Leave `label` blank while
pending. Pending and unresolved messages must not enter the prepared training
dataset.

## Do not classify from a single cue

A link, payment request, offer, or urgent wording is not, on its own, proof of
a scam. Consider the message's context and evidence:

- Was the communication expected, and is the sender's claimed identity
  supported?
- Is the promotion unwanted or bulk, even if it is not fraudulent?
- Does the message make a false or deceptive claim, impersonate someone, or
  pressure the recipient to transfer money or reveal secrets?
- Is there enough safe, non-identifying context to answer those questions?

If a message contains a link or urgency but its authenticity and context cannot
be established, use `needs_review`; do not guess. Never ask a contributor to
send an unredacted message or sensitive supporting information.

## Language categories

Use exactly these `language` values:

- `te`: Telugu written in Telugu script.
- `romanized_te`: Telugu written with Latin/English letters, with no substantial
  English code-mixing.
- `te_en`: Telugu-English mixed text, whether Telugu is written in Telugu
  script or Latin letters.
- `english`: English text without substantial Telugu.

Classify the message as written. Do not transliterate it, rewrite spelling, or
change its script to make it fit a category. If it is unclear whether Latin
text is Telugu or English, ask a fluent reviewer; if unresolved, use
`needs_review`.

### Synthetic language illustrations (not collected data)

- `te`: `రేపు సమావేశానికి వస్తాను.`
- `romanized_te`: `Repu samavesaniki vastanu.`
- `te_en`: `Repu meeting ki vastanu.`
- `english`: `I'll come to the meeting tomorrow.`

These short examples illustrate script and language categories only. They are
not evidence of a label and are not dataset records.

## Source-label compatibility

Keep the original source files and their labels unchanged. Record any mapping
separately and preserve source, synthetic status, and review status.

| Source label | Current pipeline behavior | Annotation policy |
|---|---|---|
| UCI `ham` | Maps to `legitimate` with `review_status=source_labeled`. | The UCI source has no review-status or record-ID field; the pipeline assigns a stable row-number ID. This is a source label, not a separate scam assessment or a claim of manual review. |
| UCI `spam` | Maps to `spam` with `review_status=source_labeled`. | Keep it as spam; do not relabel it as scam without evidence of deception or fraud. |
| Synthetic source `safe` | Excluded; never mapped to `legitimate`. | `safe` alone does not establish that a message was expected or non-promotional. Its raw source labels remain unchanged and the exclusion is counted in the validation summary. |
| Synthetic source `scam` | Kept as `scam` only for `keep`/`flip` audit actions and a recognized, non-ambiguous `scam_type`. | Preserve both source labels, source record ID, scam type, and `is_synthetic=true`. `unreviewed`, missing-status, unknown scam-type, and privacy-warning records are excluded. These records are never real-world evaluation evidence. |
| BSIS label `0` | Not handled by the current preparation pipeline. | Means “safe until this round”; it can include an early turn in a scam conversation. Do not map it to `legitimate`. Keep it in a separate task or exclude it until a compatible policy is approved. |
| BSIS label `1` | Not handled by the current preparation pipeline. | Means “scam detectable at this round” in a multi-turn window. Preserve that meaning and synthetic provenance; do not silently treat it as an ordinary standalone-message label. |

The preparation pipeline preserves raw source labels separately from canonical
labels. When source meaning is ambiguous, do not force it into a canonical
label; exclude it from the training-ready export with a reason in the
validation summary. Never default an unknown or ambiguous label to
`legitimate`.

## Synthetic label illustrations (not collected data)

The following are descriptions of hypothetical cases, not message text:

- **Synthetic illustration — legitimate:** an expected, genuine appointment
  reminder, with context confirming it was expected.
- **Synthetic illustration — spam:** an unsolicited bulk promotion with no
  evidence that the offer is deceptive.
- **Synthetic illustration — scam:** a sender falsely impersonates an
  organization and uses a deceptive claim to obtain a payment or secret code.
- **Synthetic illustration — needs review:** a message contains an urgent
  delivery notice and a link, but there is no safe context to verify the sender
  or the claim.

The last case is not automatically a scam: urgency and a link are cues to
review, not a label by themselves.

## Safe annotation workflow

1. **Obtain voluntary consent.** Explain the purpose, intended research use,
   how redacted contributions may be retained, and how a contributor can
   withdraw a contribution. Do not solicit messages containing sensitive
   information.
2. **Submit only an anonymized version.** Contributors should redact before
   submission. Replace names, phone numbers, OTPs, payment IDs, account/card
   numbers, email addresses, addresses, and identifying URLs with neutral
   markers such as `[NAME]`, `[PHONE]`, `[OTP]`, `[PAYMENT_ID]`, `[ACCOUNT]`,
   `[EMAIL]`, `[ADDRESS]`, and `[LINK]`. Do not retain the unredacted original.
   If safe redaction is uncertain, discard the contribution.
3. **Record non-identifying provenance.** Use a batch/source identifier that
   does not reveal a contributor's identity. Preserve `is_synthetic`, language,
   source label/provenance, and any non-identifying conversation or campaign
   group. Never mix synthetic and non-synthetic records without retaining
   their origin.
4. **Primary review.** A fluent Telugu reviewer assigns a language category
   and proposed label using the definitions above. Record `review_status=reviewed`
   only when the label is supported. If context is missing or the label is
   uncertain, leave `label` blank and set `review_status=needs_review`.
5. **Independent second review.** A second qualified reviewer labels each
   record independently, without seeing the first label where practical.
   Compare both language and class decisions.
6. **Resolve disagreements.** Discuss the evidence without requesting
   identifying details. An agreed decision may be recorded as reviewed. If
   disagreement remains, leave the label blank with `needs_review` and exclude
   the record from training.
7. **Separate data splits by source and lineage.** Keep messages from the same
   contributor, conversation, campaign, or synthetic lineage in one split.
   Use non-identifying group IDs. The preparation pipeline groups by supplied
   group IDs and exact whitespace-normalized duplicates; it does not detect all
   near-duplicates. Do not claim that exact matching guarantees no leakage.
8. **Keep evaluation honest.** Maintain a held-out set of consented,
   non-synthetic messages for real-world evaluation. Report synthetic results
   separately and never describe them as real-world accuracy.

## Relation to the existing dataset workflow

The prepared schema is
`message,label,language,source,is_synthetic,split_group,review_status`.
The existing template uses blank `label` plus `review_status=needs_review` for
pending entries. Blank placeholders are skipped, and pending or unreviewed
manual records are excluded from the prepared dataset. Only complete manual
records marked `reviewed` are eligible for preparation.

See the [collection README](./README.md), [manual template](./manual_telugu_messages_template.csv),
[validation summary](./validation_summary.json), [preparation pipeline](../../ml/prepare_multilingual_dataset.py),
and [dataset tests](../../tests/test_multilingual_dataset.py) for the current
schema and behavior.
