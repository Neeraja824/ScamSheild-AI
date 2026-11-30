# Telugu Message Collection Checklist

This is a manual collection and review aid. The
`telugu_collection_template.csv` is separate from the existing
`manual_telugu_messages_template.csv` and is **not read by the preparation
pipeline**. Do not copy records into the prepared dataset or train a model as
part of this workflow.

The CSV currently contains only its header and one fully blank placeholder row.
It contains no messages. A blank row is a template placeholder, not a record.

Run `python -m ml.validate_telugu_collection` from `backend` to check a filled
copy. The validator reports row numbers and issue codes, never message text; it
does not edit, redact, or delete records. Its pattern checks are heuristic:
they can miss names and other identifiers, and no warning does not prove that a
message is anonymized. A person must still inspect every contribution for
residual identifiers before marking review complete.

## 1. Before accepting a contribution

- Invite only voluntary participation. Explain the research purpose, intended
  use, storage/retention, and how a contributor may withdraw a contribution.
- Do not ask anyone to forward a private conversation, screenshot, attachment,
  or message containing sensitive information. Ask only for a text-only,
  already-anonymized excerpt that the contributor has permission to share.
- Confirm consent before entering a genuine voluntary contribution. If consent
  is declined, unclear, or withdrawn, do not store or use the contribution.
- Keep any consent administration separate from the dataset. Do not put
  contributor names, contact details, signatures, or consent-form identifiers
  in this CSV.
- For public datasets, verify the license/access terms separately. Public
  availability alone is not permission. For synthetic sources, verify their
  source and generation terms. Record that review in `source_terms_confirmed`.

## 2. Anonymize before storage

Only enter text after checking and removing identifying details. Do not store
screenshots or original private conversations in this folder, in notes, or in
temporary project files.

Remove or replace, as applicable:

- names and usernames;
- phone numbers;
- email addresses;
- OTPs and other verification codes;
- bank, account, card, or other identifying numbers;
- payment handles/IDs and QR codes;
- URLs, domains, and tracking links;
- addresses and precise locations; and
- other details that could identify a person or account.

Use neutral markers such as `[NAME]`, `[PHONE]`, `[EMAIL]`, `[OTP]`,
`[ACCOUNT]`, `[PAYMENT_ID]`, `[LINK]`, and `[ADDRESS]`. Do not retain an
unredacted copy in the project. If an identifier cannot be removed safely
without retaining sensitive information, discard the contribution.

## 3. Assign labels

Use the definitions in [ANNOTATION_GUIDELINES.md](./ANNOTATION_GUIDELINES.md):

- `legitimate`: expected, genuine communication with no deceptive or unwanted
  promotional intent.
- `spam`: unsolicited or unwanted bulk promotion without established
  fraudulent intent.
- `scam`: evidence of deception, impersonation, fraudulent payment, theft of
  credentials/personal information, or other dishonest gain.
- Unclear or disputed: leave `label` blank and set
  `review_status=needs_review`.

A link, offer, payment request, or urgent wording alone does not establish a
scam. Review the safe context and evidence. Do not infer `legitimate` simply
because a message is not clearly a scam.

## 4. Assign language and source fields

Use only these `language` values:

- `te`: Telugu script.
- `romanized_te`: Telugu written with Latin/English letters, without substantial
  English mixing.
- `te_en`: Telugu-English mixed text, in either Telugu script or Latin letters.
- `english`: English without substantial Telugu.

Preserve the submitted script and spelling; do not transliterate or rewrite a
message to make it fit a category. If Romanized Telugu or code-mixing is
unclear, ask a fluent reviewer. If unresolved, mark it `needs_review`.

Use only these `source_type` values:

- `voluntary_contribution`
- `licensed_public_dataset`
- `synthetic_generated`

Set `is_synthetic` to `false` for genuine/non-synthetic records and `true` for
generated records. Do not represent synthetic material as genuine. Use a
non-identifying `source_batch_id`; never put a person's name or contact detail
there. Use `source_terms_confirmed` to record whether reuse terms for a public
or synthetic source were checked. It is not a substitute for checking those
terms.

## 5. Review and resolve disagreements

1. A fluent primary reviewer independently assigns the language category and
   proposed label and checks for residual identifying details.
2. A second qualified reviewer independently checks both decisions, without
   seeing the first decision where practical, and also checks privacy.
3. If both agree, set `reviewer_agreement=agreed`. Set
   `review_status=reviewed` only after all required validation checks pass.
4. If they disagree, set `reviewer_agreement=disagreed`,
   `review_status=needs_review`, and leave `label` blank until adjudication.
5. If an adjudicator resolves the disagreement, set
   `reviewer_agreement=adjudicated`, record the supported label, and mark the
   final record `reviewed`.
6. If context is insufficient or disagreement remains, keep the label blank
   with `review_status=needs_review` and exclude the record from training.

Do not include reviewer names or other personal identifiers in
`reviewer_agreement`.

## 6. CSV fields and allowed values

The template columns are:

`message,label,language,source_type,consent_confirmed,is_synthetic,review_status,reviewer_agreement,source_batch_id,split_group,source_terms_confirmed`

| Field | Allowed values and checks |
|---|---|
| `message` | Required for a record; anonymized text only. Reject identifiers, screenshots, and unredacted source material. |
| `label` | `legitimate`, `spam`, or `scam`; may be blank only while `review_status=needs_review`. |
| `language` | Exactly `te`, `romanized_te`, `te_en`, or `english`. A fluent reviewer confirms language, especially Latin-script Telugu. |
| `source_type` | `voluntary_contribution`, `licensed_public_dataset`, or `synthetic_generated`. |
| `consent_confirmed` | `yes`, `no`, or `not_applicable`. Genuine voluntary contributions require `yes`; `no` means do not retain the row. Use `not_applicable` only when there is no individual contributor consent process, such as a licensed public source or generated record. |
| `is_synthetic` | `true` or `false`. Must agree with `source_type`; generated records are always `true`. |
| `review_status` | `needs_review` or `reviewed`. A new candidate starts as `needs_review`; only a fully checked, agreed/adjudicated record can be `reviewed`. |
| `reviewer_agreement` | `pending`, `agreed`, `disagreed`, or `adjudicated`. A reviewed record requires `agreed` or `adjudicated`. |
| `source_batch_id` | Required, non-identifying source or collection batch code. |
| `split_group` | Non-identifying grouping key for a contributor, conversation, campaign, or related source lineage. Required for voluntary contributions so related records can be kept together in splits. |
| `source_terms_confirmed` | `yes`, `no`, or `not_applicable`. Public or synthetic source terms must be confirmed as `yes` before use; `no` means exclude. For voluntary contributions, use `not_applicable`; consent is recorded separately. |

### Validation and exclusion rules

- Skip the fully blank placeholder row; never count it as a message.
- Reject missing required fields, unsupported category/status values, and
  inconsistent source, consent, synthetic, or review fields. Flag them for
  correction; do not silently default values.
- A genuine voluntary contribution is eligible for review only with
  `consent_confirmed=yes`, `is_synthetic=false`, and a non-identifying
  `source_batch_id` and `split_group`.
- A public-source record requires `source_terms_confirmed=yes`, a traceable
  non-identifying source/batch, and the original source label/provenance
  retained separately. Do not assume its license grants every use.
- A synthetic record requires `is_synthetic=true` and verified source terms.
  Keep it distinct from genuine contributions and never use it as
  real-world evaluation data.
- For `needs_review`, `label` must be blank and the record must not enter
  training. For `reviewed`, require an allowed label, completed second review,
  reviewer agreement `agreed` or `adjudicated`, and all consent/privacy/source
  checks above.
- Check exact duplicates and conflicting labels/provenance. Flag conflicts
  for review rather than silently selecting a label.
- Run the validator after data entry. Possible phone numbers, emails/payment
  IDs, OTP-like codes, account-number sequences, URLs, and name-context
  patterns are warnings for manual review, not automatic edits or deletions.
  Redact the source safely, re-run validation, and do not train on a record
  while a privacy warning remains.
- Account-number checks are heuristic and may also flag date-shaped
  eight-digit sequences or long transaction references. Verify these manually;
  a warning is not proof that a number is personal information.
- Keep all messages from one contributor together using the same
  non-identifying `split_group`. Also keep conversation turns, campaign
  variants, and linked/near-duplicate messages together. If grouping cannot
  prevent leakage, split by source or keep that source out of evaluation.

## 7. Keep this workflow separate

This template is not an input to
`prepare_multilingual_dataset.py`. That script continues to use only the
existing UCI source, pinned synthetic source, and
`manual_telugu_messages_template.csv`. No records should be imported from this
collection template until a separately approved integration change defines how
its consent, source-term, label, and review checks will be enforced.
