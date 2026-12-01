# ScamShield AI Contributor Guide

This guide explains how to offer safe, genuine message examples for the
separate Telugu collection workflow. Do not add examples from this guide to a
collection CSV: the examples below are fictional illustrations only.

## What can be contributed

Only offer a message that you have permission to share and have anonymized
before submission. Useful categories include:

- Telugu written in Telugu script (`te`).
- Telugu written with Latin letters and without substantial English mixing
  (`romanized_te`).
- Telugu-English mixed text, in Telugu script or Latin letters (`te_en`).
- English without substantial Telugu (`english`).

Do not translate, transliterate, or rewrite a message to fit a category.
Preserve the submitted wording and script after removing identifying details.
If the language category is uncertain, ask a fluent reviewer; keep it pending
if it cannot be resolved.

Contributions may describe:

- **Legitimate** messages: expected, genuine communication.
- **Spam**: unsolicited or unwanted bulk promotional communication without
  adequate evidence of deception or fraud.
- **Scam**: communication with evidence of deception intended to steal money
  or credentials, obtain personal information, or gain another dishonest
  benefit.

`needs_review` is a review status, not a class label. Use it when the context
is missing, language or intent is unclear, or reviewers disagree. Leave the
label blank while it is pending. Do not force an uncertain message into
`legitimate`, `spam`, or `scam`.

Urgency, payment requests, links, or attractive offers alone do not prove a
message is a scam. Consider only safe, non-identifying context. If intent or
authenticity cannot be established, leave it for review.

## Fictional format illustrations — never submit these as real messages

These are invented examples to explain the kinds of distinctions reviewers
make. They are not collected messages, evidence, or suitable dataset rows.

- **Fictional `te` illustration:** `[fictional Telugu-script text about an expected appointment]` — could be legitimate only if the communication is known to be expected and genuine.
- **Fictional `romanized_te` illustration:** `[fictional Romanized Telugu text about an ordinary plan]` — keep the original Latin-script Telugu; do not transliterate it.
- **Fictional `te_en` illustration:** `[fictional Telugu-English mixed text about a routine update]` — use this category when both languages are meaningfully mixed.
- **Fictional spam illustration:** `[fictional unsolicited bulk promotion]` — spam if unwanted and there is no adequate evidence of fraud.
- **Fictional scam illustration:** `[fictional impersonation with a deceptive request for money]` — scam only when deceptive intent is supported.
- **Fictional needs-review illustration:** `[fictional urgent message with a link and unknown sender]` — urgency and a link alone are not enough to decide; leave it pending.

The bracketed descriptions above are placeholders, not message content. Never
copy them into either collection template or a training dataset.

## Recommended small pilot

For an initial collection pilot, aim for **up to 60 reviewed, anonymized
contributions in each of the three Telugu language categories**:

| Category | Pilot target | Aspirational balance |
|---|---:|---|
| Telugu script (`te`) | 60 | About 20 legitimate, 20 spam, 20 scam |
| Romanized Telugu (`romanized_te`) | 60 | About 20 legitimate, 20 spam, 20 scam |
| Telugu-English mixed (`te_en`) | 60 | About 20 legitimate, 20 spam, 20 scam |

These are planning targets, not quotas, a data-quality threshold, or a promise
of model reliability. Collect only genuine contributions that meet the
permission and privacy rules. Genuine scam messages may be difficult to obtain
safely; do not solicit risky messages, retain sensitive material, relabel
uncertain items, or invent examples to fill a class. Keep class counts as
collected and report any imbalance. An `english` contribution may be recorded
only through the same safe workflow; it does not change or replace the
existing English baseline.

## Required collection process

1. **Obtain voluntary consent.** Give the contributor the
   [consent instructions](./CONTRIBUTOR_CONSENT.md). Participation must be
   voluntary; keep consent administration separate from the dataset.
2. **Receive a permitted message.** Accept only text the contributor has
   permission to share. Do not access private accounts or devices, scrape
   private conversations, or request unredacted messages, screenshots, or
   attachments.
3. **Remove personal information before storage.** The contributor must
   redact names, phone numbers, email addresses, passwords, OTPs, verification
   codes, financial details, payment IDs, addresses, identifying links, and
   other personal information. Do not retain an unredacted original. If safe
   redaction is uncertain, do not accept the contribution.
4. **Assign language and script.** A reviewer confirms `te`,
   `romanized_te`, `te_en`, or `english` from the text as written. Do not
   rewrite or transliterate it.
5. **Assign a provisional label.** Apply the label definitions above. Use a
   blank label with `review_status=needs_review` if the evidence is uncertain.
6. **Conduct human review.** A qualified reviewer checks language, label,
   provenance, and residual privacy risks. A second qualified reviewer should
   independently review the decision where practical. Only mark a record
   `reviewed` after the required checks and reviewer agreement are complete.
7. **Keep disagreements pending.** For unresolved disagreement or inadequate
   context, leave the label blank, set `review_status=needs_review`, and set
   reviewer agreement to `pending` or `disagreed` as appropriate. Do not use
   such a row as an approved training example.
8. **Record non-identifying metadata.** Use a non-identifying batch code and
   group key; do not put contributor names, contact details, consent records,
   or identifying information in any CSV field. Keep messages from one
   contributor and related conversations together under a consistent
   non-identifying `split_group`. For a genuine voluntary contribution, use
   `source_type=voluntary_contribution`, `consent_confirmed=yes`,
   `is_synthetic=false`, and `source_terms_confirmed=not_applicable`.
9. **Run the validator.** From the `backend` directory, run:

   ```text
   python -m ml.validate_telugu_collection --input datasets/multilingual/telugu_collection_template.csv
   ```

   Review the report's errors and warnings. The validator does not display
   message contents and does not edit or redact the CSV. A zero exit status
   does not mean there are no warnings; inspect the report and resolve every
   privacy warning through safe review before considering a row further.
10. **Keep eligible data separate.** Keep contributions in
    `telugu_collection_template.csv`. Do not copy them into
    `manual_telugu_messages_template.csv` or
    `multilingual_messages.csv`, and do not train a model with them. A later,
    separately reviewed integration phase must define how all consent,
    privacy, provenance, review, and split safeguards are enforced.

## Current CSV fields

The dedicated collection template uses this exact column order:

`message,label,language,source_type,consent_confirmed,is_synthetic,review_status,reviewer_agreement,source_batch_id,split_group,source_terms_confirmed`

For allowed values and validation details, see the
[collection checklist](./COLLECTION_CHECKLIST.md) and
[annotation guidelines](./ANNOTATION_GUIDELINES.md). Keep the CSV UTF-8
encoded. A validator report is a structural and heuristic check, not proof
that consent was obtained, identifiers were removed, or a language or label
decision is correct.

## Validator capabilities and limits

The existing validator checks the CSV columns, allowed values, required
fields, consistency of consent/source/synthetic/review fields, blank rows,
exact duplicates, and heuristic privacy patterns. It identifies review
agreement using the `reviewer_agreement` field.

It cannot verify that consent was actually obtained, that a source/group/batch
identifier is non-identifying, that every personal detail was removed, or
that a human assigned the correct language and label. It does not perform
semantic or near-duplicate detection. A record reported as training-eligible
by the validator is not automatically approved for inclusion in any dataset;
the manual safeguards and separate integration review still apply.
