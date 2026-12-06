# Evaluation Pilot Template Validation Audit

**Phase:** 8.47
**Audit date:** 2026-12-06
**Scope:** Documentation and template validation only.
**Collection decision:** NO-GO.

## Summary

The evaluation-language sample template is a header-only CSV. It contains no
sample records and no actual personal messages or identifying information.
The existing schema is aligned with the proposed evaluation fields in the
dataset preparation design and operational checklist. No template correction
is justified by this audit; adding records or changing the schema would require
separate owner approval and an operational validator.

Passing this audit or the existing validator tests does not authorize genuine
message collection or establish detector accuracy.

## Template validation

The file
[evaluation_language_samples_template.csv](./evaluation_language_samples_template.csv)
was parsed as UTF-8 CSV with:

- one header row;
- 17 fields;
- no duplicate field names;
- no data rows;
- no personal messages or identifiers.

The header fields are:

`sample_id,message,consent_status,consent_reference,source_category,source_license_confirmation,gold_language_label,annotator_1_label,annotator_2_label,adjudicated_label,reviewer_agreement,review_status,is_synthetic,contributor_group_id,split_group,split,privacy_review_status`

### Schema assessment

| Objective | Result | Finding |
|---|---|---|
| Header fields and types | PASS | Fields are present as a header-only CSV; values are expected to be text/status strings. |
| Five language categories | PASS WITH CONTROL | Documentation requires `english`, `te`, `romanized_te`, `te_en`, and `unknown`. The header-only template cannot itself enumerate categories. |
| Consent provenance | PASS WITH GAP | `consent_status` and `consent_reference` support evaluation-purpose provenance, but final consent wording and consent-record handling remain unresolved. |
| Withdrawal and deletion | GAP; separate records required | `withdrawn` is a documented review/consent status, but withdrawal requests and deletion execution must remain outside the message CSV. The template has no withdrawal/deletion audit fields, and none should be added while the workflow is unresolved. |
| Anonymization | PASS WITH GAP | `privacy_review_status` is present. It must be `passed` only after human review; automation is only heuristic. Final privacy procedure remains pending. |
| Genuine versus synthetic | PASS | `is_synthetic` distinguishes real and synthetic records. Synthetic material must remain outside real-world evaluation metrics. |
| Review state | PASS | `review_status` distinguishes workflow state. An approved, eligible record is not presumed by the blank template. |
| Annotation agreement | PASS WITH CONTROL | `reviewer_agreement` and separate annotator/adjudication fields support independent labels. Final controlled values come from the operational checklist. |
| Lineage | PASS WITH CONTROL | `contributor_group_id` and `split_group` support opaque grouping. Values must not encode identities or be reversible. |
| Split separation | PARTIAL | `split` is present, and the policy defines `development`, `locked_test`, and `challenge`. A dedicated validator and custodian are required to enforce values and prevent locked-test leakage. |
| Unsafe defaults | PASS | The template has no prefilled message or status value. |
| Invalid category values | GAP | No dedicated evaluation-template validator exists. Controlled values are documented but not executable in the CSV alone. |
| Duplicate IDs | NOT APPLICABLE NOW | No rows exist, so duplicate IDs cannot occur in the current file. A future validator must check opaque unique `sample_id` values. |

## Language and annotation consistency

The template fields are consistent with the approved policy documents:

- `gold_language_label` uses the five controlled language outcomes:
  `english`, `te`, `romanized_te`, `te_en`, and `unknown`.
- `annotator_1_label` and `annotator_2_label` preserve independent first-pass
  decisions.
- `adjudicated_label` records a resolved label only when adjudication occurs.
- `unknown` means genuine ambiguity or insufficient/unsupported evidence.
  Reviewer disagreement remains disputed and must not be relabeled as
  `unknown`.
- `reviewer_agreement` must not expose reviewer identity.
- `review_status=approved` is not presumed by a blank or structurally valid
  template.

No language category names in the template need changing.

## Existing validator scope

The existing `backend/ml/validate_telugu_collection.py` validator applies to
the separate scam/spam Telugu collection schema. It validates fields such as
`label`, `language`, `source_type`, `consent_confirmed`, and
`source_batch_id`.

It does **not** validate the evaluation template. Direct validation produced:

`ValueError: CSV schema mismatch`

This mismatch is an intentional workflow separation, not evidence that the
evaluation template is invalid. The existing validator must not be reused or
extended silently to bypass evaluation-specific consent, locked-test, and
review controls.

The existing 13 validator tests pass, but they test the separate Telugu
collection schema. They do not test:

- the five-way evaluation gold-label schema;
- evaluation-purpose consent;
- locked-test/development separation;
- withdrawal/deletion workflow;
- duplicate `sample_id` values;
- cross-split lineage and near-duplicate leakage;
- the Phase 8.46 collection gate.

## Privacy and safety findings

- The template contains no messages or identifying values.
- No real, personal, synthetic, or volunteer message examples were added.
- `consent_reference` must be opaque and must not be reversible to identity.
- Reviewer identities and consent-contact details must remain outside the CSV.
- Withdrawal details must remain separate from evaluation text.
- The deletion procedure is unresolved and must not be represented as verified.
- Human privacy review is required; heuristic/privacy checks are insufficient.
- Near-duplicate and lineage checks must be privacy-preserving and must not
  send text to an unapproved external service.
- The preferred private storage path is only a proposal; no folder creation or
  security claim is made in this phase.

## Pending owner dependencies

The following mandatory dependencies remain unresolved:

1. Two Telugu-capable independent reviewers.
2. A confirmed locked-test custodian.
3. A finalized consent-record retention duration.
4. Verified private-storage security and access controls.
5. Final consent wording and affirmative-consent recording.
6. The withdrawal contact and executable withdrawal/deletion workflow.
7. Final pilot scope and explicit collection authorization.

These items must remain pending. This audit does not infer approval.

## Recommended validation test plan

A future dedicated evaluation-validator test plan should cover:

1. exact header and duplicate-column detection;
2. no empty/placeholder data in the active collection;
3. unique opaque `sample_id` values;
4. all five allowed gold labels and no other language label;
5. separate locked controlled values for both annotator labels;
6. `unknown` only for genuinely ambiguous or insufficient evidence;
7. disagreement cannot populate gold `unknown`;
8. consent status and source/license combinations;
9. synthetic records excluded from real-world metrics;
10. human privacy status not inferred from automated checks;
11. opaque, non-reversible grouping IDs;
12. exact and privacy-preserving cross-split duplicate/leakage checks;
13. locked-test assignment and labels restricted by a confirmed custodian;
14. withdrawn and excluded records removed or quarantined as approved;
15. report output contains no message text or identifying values.

The existing validator tests do not replace this plan.
