# Telugu Data Collection Readiness Audit

**Conclusion: READY WITH CONDITIONS**

> This report captures the Phase 8.13 baseline. Phase 8.14 remediation and
> verification are recorded in the update at the end of this file.

Genuine Telugu contributions may be collected only in the dedicated
`telugu_collection_template.csv`, following the consent, anonymization, and
human-review procedures below. Do not copy its records into the existing
manual template or use them for training. The current multilingual preparation
path has unresolved review-status and label-mapping issues, and it does not
consume the dedicated collection CSV.

## Audit scope

This audit reviewed the collection schemas and policy, validator behavior,
preparation pipeline, relevant tests, source metadata, and the current blank
collection templates. It did not collect or create dataset messages, download
data, train a model, or change pipeline behavior. Tests use temporary fixtures
and local source files.

## Passed checks

- The dedicated collection CSV has the documented 11 columns, in the listed
  order: `message`, `label`, `language`, `source_type`, `consent_confirmed`,
  `is_synthetic`, `review_status`, `reviewer_agreement`, `source_batch_id`,
  `split_group`, and `source_terms_confirmed`.
- Its allowed language and label values match the annotation policy. The
  validator checks the category values and source/review/consent consistency;
  it does not infer a message's language or label.
- Genuine voluntary rows require `consent_confirmed=yes` and
  `is_synthetic=false`. Public and synthetic sources require their respective
  source terms to be confirmed. Batch and split identifiers are intended to be
  non-identifying; the validator checks that required fields are present but
  cannot establish that their contents are non-identifying.
- The label definitions distinguish `legitimate`, `spam`, and `scam`.
  Uncertain records use a blank label and `needs_review`; spam is not
  automatically scam. A link, offer, payment request, or urgency alone is not
  evidence of fraud. Reviewer disagreement is not automatically adjudicated.
- The checklist and annotation guidelines require consent before genuine
  contributions, anonymization before storage, and no storage of original
  private conversations or screenshots. Consent administration is kept
  separate from the dataset; the CSV has a consent status, not contributor
  contact details or a consent-form identifier.
- Privacy detection is explicitly heuristic. Warnings require manual review,
  do not redact or alter messages, and prevent validator training eligibility
  until the warning is removed by a safe correction and revalidation.
- The validator checks the CSV schema and duplicate headers, required and
  allowed fields, cross-field rules, blank rows, and exact-message duplicates.
  Duplicate and provenance/label conflicts are reported without changing
  message content or labels. Its report contains row numbers and issue codes,
  not message text or detected identifiers. Validation opens the CSV read-only.
- The collection CSV and the manual preparation template are separate. The
  preparation script reads the UCI source, the pinned synthetic source, and
  `manual_telugu_messages_template.csv`; it does not read
  `telugu_collection_template.csv`.
- In the current `train_model.py`, the trainer reads the prepared UCI dataset,
  not `multilingual_messages.csv`. BSIS labels are not mapped by the inspected
  preparation script.
- The two collection templates currently contain only their blank
  placeholders. The dedicated template's placeholder is skipped by its
  validator; the three language placeholders in the manual template are
  skipped by the preparation path.
- Both CSV files are currently UTF-8 without a BOM. The validator reads
  `utf-8-sig`, which accepts UTF-8 with or without a BOM. The schema/order is
  listed in the documentation, but the encoding convention is not explicitly
  documented.

## Failed checks and unresolved risks

1. **Do not treat the multilingual export as training-ready.** The
   preparation pipeline accepts `unreviewed`, `keep`, and `flip` as valid
   statuses without excluding the unreviewed synthetic rows. The checked-in
   validation summary records 341 `unreviewed` rows, including 106 Telugu-
   English rows. The existing dataset test confirms those rows are present in
   the prepared multilingual export, despite documentation saying not to use
   them for training. The current `train_model.py` does not read that export,
   but a later consumer could.
2. **Synthetic `safe` is mapped to `legitimate`.** The preparation script maps
   `safe` to `legitimate` without requiring annotation against the project's
   `legitimate` definition. The annotation policy itself says `safe` does not
   prove a message was expected or non-promotional and should be excluded from
   three-class training unless reviewed. This mapping must not be used as
   reviewed legitimate ground truth.
3. **Some lineage can be lost in preparation.** The output preserves a source
   string and synthetic flag, but synthetic `split_group` is blank and the
   canonicalization does not retain source row identifiers or other raw
   lineage fields. Exact duplicate handling compares label, language,
   synthetic flag, and review status, but not source or split group; identical
   text with otherwise matching fields can therefore be dropped without
   flagging a source/lineage conflict.
4. **The collection CSV is not an import format for the existing pipeline.**
   The older manual template has only seven columns and lacks explicit consent,
   source terms, source type, and reviewer agreement. Its reader excludes
   `needs_review` and other non-`reviewed` manual rows, but it does not run the
   dedicated collection validator or enforce consent/privacy checks. Do not
   transfer genuine contributions to that template until a separately
   approved integration validates and preserves the collection safeguards.
5. **Encoding documentation is incomplete.** Column order is listed, but the
   UTF-8 convention is not explicitly stated. Keep files UTF-8 (with or without
   BOM) and document this before multiple contributors or tools edit them.
6. **Automated checks cannot certify consent or anonymization.** Consent
   confirmation is a declared status, source/split identifiers are not checked
   for personal information, and privacy patterns can miss identifiers or
   raise false alarms. Consent must be administered separately, identifiers
   reviewed by people, and warnings resolved before any future training use.

## Conditions before and during collection

- Use only `telugu_collection_template.csv` for genuine contributions. Do not
  enter them into `manual_telugu_messages_template.csv` or copy them into the
  prepared multilingual export.
- Obtain and retain consent evidence through a separate, privacy-conscious
  process; put no contributor identity or consent-form identifier in project
  data. Record only the allowed consent status and non-identifying batch/group
  values in the collection CSV.
- Store only already-anonymized text. Never retain original private messages,
  screenshots, or identifying working copies in the repository.
- Require qualified Telugu review, independent second review, and explicit
  adjudication for disagreements. Keep unresolved records blank-labeled and
  `needs_review`.
- Run the dedicated validator on a copy or the collection file after entry.
  Treat every privacy warning as unresolved until a human reviews it; never
  rely on the heuristic as proof of anonymization.
- Do not train on or integrate collected rows until a separate change defines
  how consent, privacy clearance, source terms, reviewer agreement, labels,
  and lineage are enforced end-to-end. That change must also exclude
  unreviewed synthetic records, resolve the `safe` mapping, and detect
  provenance/split conflicts before the multilingual export is used for
  training.

## Files inspected

- `backend/datasets/multilingual/telugu_collection_template.csv`
- `backend/datasets/multilingual/manual_telugu_messages_template.csv`
- `backend/datasets/multilingual/ANNOTATION_GUIDELINES.md`
- `backend/datasets/multilingual/COLLECTION_CHECKLIST.md`
- `backend/datasets/multilingual/README.md`
- `backend/datasets/multilingual/validation_summary.json`
- `backend/datasets/multilingual/raw/indian_scam_sms_synthetic_audited.csv`
  (header only)
- `backend/ml/validate_telugu_collection.py`
- `backend/ml/prepare_multilingual_dataset.py`
- `backend/ml/train_model.py` (to verify the current training input)
- `backend/tests/test_telugu_collection_validation.py`
- `backend/tests/test_multilingual_dataset.py`

## Tests and verification

- `python -m pytest tests\test_telugu_collection_validation.py tests\test_multilingual_dataset.py -q`
  from `backend`: **17 passed**.
- `python -m ml.validate_telugu_collection` from `backend`: **0 records
  checked, 1 blank placeholder skipped, 0 invalid records, 0 training-eligible
  records**.
- Both real collection templates remain unchanged and contain only their
  original blank placeholders. No model was trained and no external dataset
  was downloaded.

## Phase 8.14 remediation update

The preparation path now excludes missing/invalid labels, unresolved privacy
warnings, `needs_review`, `unreviewed`, and records without valid source record
IDs. UCI rows receive stable row-number IDs and the distinct
`source_labeled` status; a missing source review field is not represented as
`reviewed`. Synthetic `audit_action` is retained separately and is never
promoted to `review_status`. Synthetic `safe` is excluded rather than mapped to
`legitimate`; a synthetic `scam` requires a recognized scam type and an
explicit reviewed status.

The prepared schema now preserves source labels, record IDs, source language,
script mode, synthetic status, and source grouping metadata. Exact normalized
duplicates are preserved and grouped; conflicting labels and source-record-ID
collisions are excluded. Supplied lineage groups and exact duplicates receive
one deterministic train/validation/test assignment. Approximate
near-duplicate detection remains incomplete and is stated in the summary.
The source `audit_action` is retained separately; the synthetic source has no
explicit `review_status`, so all 387 in-scope synthetic candidates are
excluded. This includes 341 `unreviewed` audit actions and 199 `safe` source
labels; exclusion reasons can overlap. The refreshed export contains 4,396
UCI `source_labeled` English records, no synthetic/Telugu rows, and no `scam`
class. Its split counts are 3,510 train, 440 validation, and 446 test records.
All 4,396 use a per-record fallback group because the UCI source provides no
lineage group; the summary records this and warns that near-duplicate
detection is incomplete. Original raw sources and the English trainer/artifacts
were not changed.
