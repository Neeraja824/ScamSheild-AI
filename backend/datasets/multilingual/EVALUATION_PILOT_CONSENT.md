# Language Evaluation Pilot Consent

**Status: Draft for project-owner approval. Collection is not open.**

Do not submit any text until the project owner has confirmed the access,
storage, retention, deletion, and withdrawal details identified below and has
approved the final consent process. This document is specific to language
detection evaluation. It does not grant permission for other uses.

## Purpose and scope

The proposed pilot would assess how well language-evidence helpers distinguish
English, Telugu script, Romanized Telugu, Telugu-English mixed text, and
unknown or insufficient language evidence. The purpose is language detection
evaluation only. It is not scam or spam classification, a judgment about
message intent or safety, model training, or application integration.

The pilot may include independently reviewed examples in a restricted
development or locked evaluation set. A locked set is held apart from detector
tuning and its labels are not shared with people tuning the detector until the
evaluation plan and detector version have been frozen. A pilot is not a
promise of accuracy, benefit, or future deployment.

## What may be submitted

Only submit a short text example that you wrote yourself, or text you are
authorized to share, after removing personal and sensitive information. Do
not forward private conversations involving other people without their
authorization. Do not submit screenshots, attachments, unredacted originals,
or context that identifies a person or account.

Do not submit passwords, OTPs or verification codes, account or card numbers,
phone numbers, addresses, payment details, names, email addresses, usernames,
precise locations, identifying URLs, or any other personal or sensitive
information. If safe removal is uncertain, do not submit the text. Do not
change the language or transliterate the text to make it fit a category.

The evaluation record may contain only:

- the sanitized message text;
- a randomly assigned sample ID and non-identifying grouping IDs;
- a source category and real/synthetic provenance status;
- an opaque consent reference and consent status, held separately from any
  identity or contact record;
- language labels from independent reviewers and, if needed, an adjudicated
  label;
- review, privacy, duplicate-group, and dataset-split statuses; and
- source/license confirmation where relevant.

Do not put your name, contact details, signature, consent-form details, or
withdrawal information in the message CSV. An opaque consent reference must
not encode your identity and must not enable an unauthorized person to look up
your identity.

## Review, access, and locked evaluation use

Each accepted sample is intended to receive two independent language reviews.
Only the project-owner-approved data steward and reviewers assigned to the
sample should access its sanitized text. A separate qualified adjudicator may
see disputed labels when necessary. People tuning the detector must not see
locked-test labels or results before unblinding.

The actual data steward, approved reviewer list, storage location, and access
controls have not yet been confirmed. The project owner must approve and
communicate those details before collecting any text.

By agreeing below, you explicitly permit the sanitized sample to be considered
for inclusion in a restricted locked language-evaluation set for this stated
purpose. If you do not agree to locked-set use, do not submit the sample for
this evaluation pilot.

## Privacy, retention, and withdrawal

You must anonymize the text before submission. A human reviewer will check
for remaining identifiers; automated checks, if used, cannot prove that text
is anonymous or that consent has been verified. No unredacted original or
identity-to-message key should be kept with the evaluation dataset.

The project has not set a retention period, approved a storage/deletion
process, or supplied a withdrawal contact or route. Those are unresolved
project-owner decisions. **Do not submit until the project owner has set and
communicated a retention period, who can access the data, how and when a
sample can be withdrawn (including after test-set locking), and the approved
withdrawal route.** The approved process must remove withdrawn text and
unnecessary derived copies where feasible, update the split record, and keep
withdrawal details separate from the dataset. No retention period, deletion
capability, or withdrawal route is promised by this draft.

You may decline without giving a reason. To withdraw after submission, use
the project-approved route that will be provided before collection begins.
That route has not yet been selected; do not submit until it is available.

## Voluntary participation and future uses

Participation is voluntary. There is no guaranteed benefit or compensation.
You may stop before submitting. Choosing not to participate will not affect
you.

This consent covers only the language detection evaluation described here,
including a restricted locked evaluation set. It does not grant permission
for model training, scam/spam classification, public release of raw text,
application integration, or any other future purpose. Any use beyond this
evaluation requires a separate explanation and separate explicit consent
before the sample is used for that purpose.

## Consent confirmation

Only use this statement after the project owner has resolved and communicated
the open decisions above and approved a method for recording affirmative
consent separately from the sample data.

I have read and understood the purpose and limits above. I am participating
voluntarily, have permission to share the sanitized text, have removed
personal and sensitive information, and explicitly agree that the sample may
be reviewed and considered for the restricted locked language-evaluation set
described above.

Consent record method, retention, and withdrawal route: **unresolved; project
owner must approve and provide before collection.**
