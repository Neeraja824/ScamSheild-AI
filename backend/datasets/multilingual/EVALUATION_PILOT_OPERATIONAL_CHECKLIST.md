# Evaluation Pilot Operational Checklist

**Status: Not approved to collect.** Complete every required gate and obtain
explicit project-owner authorization before inviting contributors, receiving,
or storing any sample text.

This checklist is for the independent language-evaluation pilot only. It
does not authorize scam classification, model training, or application
integration.

## Pre-collection gates

- [ ] **Project-owner approval:** The project owner has reviewed and approved
  this workflow, the purpose, permitted sources, evaluation scope, and the
  specific date/version of the consent, reviewer workflow, and CSV schema.
- [ ] **Consent wording:** The final [pilot consent](./EVALUATION_PILOT_CONSENT.md)
  explicitly covers language detection evaluation and restricted locked-test
  use. Contributors can affirmatively consent or decline without pressure.
  Consent for the existing scam/spam collection is not reused as evaluation
  consent.
- [ ] **Withdrawal route:** A real, project-approved withdrawal route and
  responsible owner are communicated before consent. The policy explains how
  a sample can be located without placing contributor identity in the sample
  file, what happens to derived copies and split records, and whether
  withdrawal remains possible after test locking.
- [ ] **Privacy and retention decisions:** The project owner has approved the
  human privacy-review process, identifier-removal rules, retention period,
  deletion date/owner, and handling of backups. No original private messages
  or identity-to-message key are stored with evaluation text. Automated
  checks are treated only as warnings.
- [ ] **Reviewer availability and competency:** Two independent reviewers
  have explicitly agreed to participate for every sample; qualifications to
  assess the language/script evidence are checked and documented separately.
  At least one reviewer per sample is competent in Telugu and English. A
  qualified adjudicator and replacement reviewers are identified for
  disagreements, conflicts, and unsupported script/language cases. This
  checklist does not assert that any reviewer is currently available.
- [ ] **Conflict and blinding process:** Reviewers have a conflict-of-interest
  check and recusal path. Both labels are submitted independently before
  comparison. Reviewers cannot see detector predictions or evaluation
  results, and locked labels are hidden from detector developers.
- [ ] **Secure access and storage:** The project owner has named the approved
  data steward and authorized access roles, confirmed protected storage and
  access controls, and separated consent/withdrawal administration from
  sample text. No sample is stored in this repository or an unapproved
  location.
- [ ] **Template/schema validation:** The header in
  [evaluation_language_samples_template.csv](./evaluation_language_samples_template.csv)
  is approved; controlled values and blank/pending rules are documented;
  sample IDs and group IDs are opaque and non-identifying; all required
  fields are checked before any future import. Confirm each record has
  evaluation-purpose consent or an approved, verified public-source basis.
- [ ] **Schema compatibility:** This is a separate evaluation schema based on
  the Phase 8.42 proposal, not an extension of
  `telugu_collection_template.csv` or
  `manual_telugu_messages_template.csv`. It uses `message` and
  `is_synthetic` to align with existing column conventions, plus
  evaluation-specific labels and metadata. The existing Telugu collection
  validator does not validate this schema; do not treat its result as
  approval or use its collection workflow for evaluation.
- [ ] **Label and status rules:** Only `english`, `te`, `romanized_te`,
  `te_en`, and `unknown` are permitted language labels. Gold `unknown` means
  genuinely ambiguous/insufficient, unsupported, or non-linguistic content;
  a reviewer disagreement remains disputed. Synthetic examples are excluded
  from real-world evaluation metrics.
- [ ] **Duplicate and leakage prevention:** The project owner has assigned
  responsibility for exact and privacy-protective near-duplicate checks,
  contributor/source/template grouping, split assignment, and cross-split
  audit. Keep contributors and all related lineages in one split. Do not send
  text to unapproved external services.
- [ ] **Locked-test separation:** A custodian not tuning the detector controls
  locked-test assignment and labels. Test data and labels are access
  restricted; detector/interface version, analysis plan, and acceptance
  criteria are frozen before unblinding. Test examples are never used for
  tuning.
- [ ] **Pilot boundaries:** The process-only pilot target and inclusion rules
  are confirmed against the Phase 8.42 design. Its purpose is workflow
  feasibility, not a detector accuracy claim. Any later evaluation use
  requires its own readiness review and authorization.
- [ ] **Explicit start authorization:** After all preceding items are
  complete, the project owner gives explicit, recorded approval to begin
  collection. Until then, do not invite, accept, generate, download, or
  import examples.

## Proposed CSV values to validate

These are proposed controlled values for the dedicated evaluation template.
The project owner must approve them before the template is used. Blank label
fields are allowed only while a record is pending review or disputed; blank
does not mean `unknown`.

| Field | Proposed values/rule |
|---|---|
| `consent_status` | `confirmed`, `not_applicable_verified`, `pending`, `withdrawn`, `not_confirmed`. Contributed samples require `confirmed`; a public source requires verified applicable reuse permission. |
| `source_category` | `volunteer_written`, `consented_contribution`, `licensed_public_dataset`, `synthetic_generated`. Preserve truthful source category; synthetic samples are not real-world evaluation evidence. |
| `source_license_confirmation` | `confirmed`, `not_applicable`, `pending`, `not_confirmed`. Public/synthetic source terms must be reviewed as applicable before use. |
| `gold_language_label`, `annotator_1_label`, `annotator_2_label`, `adjudicated_label` | One of `english`, `te`, `romanized_te`, `te_en`, `unknown`, or blank while pending/disputed. Reviewer disagreement is not a gold `unknown`. |
| `reviewer_agreement` | `pending`, `agree`, `disagree`, `adjudicated`, `unresolved`. |
| `review_status` | `pending`, `privacy_hold`, `disputed`, `adjudicated`, `approved`, `excluded`, `withdrawn`. Only an approved, eligible row can be assigned to an evaluation split. |
| `is_synthetic` | `true` or `false`. |
| `split` | `development`, `locked_test`, `challenge`, or blank until assigned by the approved custodian after grouping and leakage checks. |
| `privacy_review_status` | `pending`, `passed`, `excluded`. `passed` requires human review; it is not an automated-verification result. |
| `consent_reference`, `sample_id`, `contributor_group_id`, `split_group` | Opaque non-identifying values only; never names, contact details, consent-form identifiers, or reversible personal information. |

## Collection remains NO-GO while any gate is unchecked

The current unresolved owner decisions include the final consent approval,
approved access roles and storage, retention period and deletion owner,
withdrawal contact/process (including after test locking), reviewer
availability, and designated data steward/locked-test custodian. This
checklist documents prerequisites; it does not resolve them or grant
collection approval.
