# Evaluation Pilot Readiness Audit

**Phase:** 8.43
**Audit date:** 2026-12-03
**Scope:** Readiness to begin a small, consent-based language-evaluation
collection pilot. Documentation audit only.

## Audit summary

The project has a sound planning basis for a future independent language
evaluation, including five gold outcomes, human review, privacy principles, a
proposed schema, grouping and leakage controls, and a process-pilot target.
However, those are not yet an operationally approved collection workflow.
The existing contributor consent is broad and directed at message/scam
research and possible model development; it does not explicitly authorize
independent language-detector evaluation or define evaluation-specific
retention, access, and sharing. No qualified bilingual reviewers or
adjudicator are identified as available, no approved protected storage and
deletion process is evidenced, and neither existing template supports the
five-label evaluation schema. The existing validator checks exact duplicates
but does not perform near-duplicate detection.

**Decision: NO-GO to begin collecting pilot data now.** Seek approval for the
prerequisites listed below first. This decision does not reject the Phase 8.42
design; it distinguishes an approved plan from an operationally ready
collection.

No real data was collected, downloaded, generated, imported, or reviewed in
this phase. Existing fictional illustrations and hand-authored detector tests
are not collected evaluation data.

## Evidence and status by audit area

| # | Audit area | Status | Evidence and finding |
|---|---|---|---|
| 1 | Consent clarity and language-evaluation purpose | **FAIL** | [CONTRIBUTOR_CONSENT.md](./CONTRIBUTOR_CONSENT.md) describes studying Telugu/English messages, scam/spam research, and possible research or model development, but does not specifically request permission for independent language-detector evaluation. It gives no fixed retention period or defined access/sharing terms. Withdrawal is described as possible before finalization, but locating a contribution may be difficult and no public project contact is specified. The Phase 8.42 design explicitly says existing consent does not automatically cover this purpose. |
| 2 | Contributor guide and safe sample submission | **PARTIAL** | [CONTRIBUTOR_GUIDE.md](./CONTRIBUTOR_GUIDE.md) requires permission, voluntary participation, redaction before submission, no unauthorized private conversations/screenshots, and separation from training data; it also warns that validation does not prove consent or anonymization. Its workflow is for the existing scam/spam collection and only lists four language categories. The suggested pilot of up to 60 in each of three Telugu categories is not the evaluation process pilot and has no `unknown` or evaluation-specific consent workflow. |
| 3 | Annotation guidance for all five outcomes | **PARTIAL** | [EVALUATION_DATASET_PREPARATION_DESIGN.md](./EVALUATION_DATASET_PREPARATION_DESIGN.md) defines `english`, `te`, `romanized_te`, `te_en`, and gold `unknown`, and separates genuine unknowns from unresolved disputes. In contrast, [ANNOTATION_GUIDELINES.md](./ANNOTATION_GUIDELINES.md) lists only four language values; it uses `needs_review` as a workflow status for uncertainty and disagreement, not as gold `unknown`. The evaluation rules have not been made the operational annotation form or frozen collection instructions. |
| 4 | Independent bilingual reviewers and adjudication | **FAIL** | The Phase 8.42 design specifies independent first and second reviewers fluent in Telugu and English, plus a qualified adjudicator when needed, but no available reviewers, qualifications, assignment, or schedule are evidenced in the inspected materials. The existing [COLLECTION_CHECKLIST.md](./COLLECTION_CHECKLIST.md) asks for a second review but does not establish independent blinded language annotation for every candidate or a staffed adjudication process. |
| 5 | Privacy, anonymization, withdrawal, retention, and access | **PARTIAL** | The contributor guidance and checklist require redaction before storage, prohibit retaining originals, and require human privacy review; the evaluation design further proposes access restriction, separate consent records, withdrawal handling, and deletion. These controls are procedural proposals, not evidence of an approved storage location, named data steward, access list, retention duration, deletion owner, or working withdrawal lookup/deletion process. Automated checks are explicitly not proof of consent or anonymization. |
| 6 | Evaluation schema and existing blank templates | **PARTIAL** | The evaluation design proposes fields for sample ID, text, five-way gold label, consent, synthetic status, two annotations, agreement/adjudication, review/privacy status, grouping, and split. It also says the schema is a proposal and needs approval. The blank [telugu_collection_template.csv](./telugu_collection_template.csv) has a training-collection schema with four language categories and no `unknown`, two independent language labels, or locked-test status. The blank [manual_telugu_messages_template.csv](./manual_telugu_messages_template.csv) is even smaller and is not an evaluation manifest. Neither template is suitable for the pilot; no data was entered into them. |
| 7 | Exact and near-duplicate controls | **PARTIAL** | The [COLLECTION_CHECKLIST.md](./COLLECTION_CHECKLIST.md) and contributor guide describe exact-duplicate checks. The guide states that the current validator does not detect all near-duplicates; [ANNOTATION_GUIDELINES.md](./ANNOTATION_GUIDELINES.md) also cautions that exact matching is insufficient. The Phase 8.42 design calls for conservative exact checks, privacy-protective near-duplicate review, and cross-split audits, but there is no evidenced operational procedure, accountable reviewer, or completed audit for a pilot. |
| 8 | Contributor overlap and locked-test leakage | **PARTIAL** | Existing collection guidance says to keep contributors and related conversations together with non-identifying split groups. The evaluation design adds grouping by source, template, and duplicate lineage, a separate test custodian, restricted labels, and no tuning on locked-test items. The current templates do not record the full proposed grouping/split metadata, and the materials do not identify a custodian or demonstrate access controls and an implemented lock. This is a process requirement, not a control presently demonstrated. |
| 9 | Pilot scope, achievable target, and minimum acceptance criteria | **PARTIAL** | The evaluation design proposes a process-only pilot of approximately 20 candidates per category (about 100), including meaningful ambiguous and non-linguistic `unknown` cases. It is explicitly not an accuracy benchmark. It also sets a later descriptive target of at least 100 independent locked-test examples per category. Before evaluation, it requires pre-registration of agreement and performance thresholds, but no numeric agreement threshold, responsible approver, or finalized acceptance plan is supplied. The older contributor-guide pilot target is for a different collection task. |
| 10 | Detector limitations and claims pilot data can support | **PASS** | The [INDEPENDENT_LANGUAGE_EVALUATION_PROTOCOL.md](./INDEPENDENT_LANGUAGE_EVALUATION_PROTOCOL.md) and evaluation design state that the current module has separate experimental helpers and no unified public five-way `detect_language()` orchestrator. [language_detection.py](../../ml/language_detection.py) implements separate English, Telugu-script, Romanized Telugu, and mixed-language helpers; its Romanized evidence and English/mixed lexical evidence are intentionally limited heuristics. The [independent tests](../../tests/test_language_detection_independent.py) are hand-authored regression checks, not independent human-reviewed samples. The design correctly limits the process pilot to workflow feasibility and does not permit it to establish real-world accuracy, production readiness, scam performance, or integration readiness. A later evaluation must specify exactly which helper/interface is scored. |

## Missing prerequisites before any collection

1. **Evaluation-specific consent:** Approve consent language that explicitly
   names independent language-detector evaluation, permitted uses, access,
   any sharing, retention, and withdrawal. State clearly that participation
   is voluntary and that declining has no consequence. Do not rely on consent
   for the existing scam/spam collection.
2. **Operational privacy and data handling:** Name a data steward; approve
   protected storage and its access list; set the retention/deletion period
   and owner; define how withdrawal requests are received, matched, and
   actioned without putting identity data in the evaluation file. Confirm
   human privacy review before storage and exclude unsafe or ambiguous cases.
3. **Qualified, available reviewers:** Identify and confirm availability of
   two independent Telugu-English fluent annotators and a qualified
   adjudicator. Define a way to lock first-pass labels independently and
   record qualifications without putting reviewer identities in the dataset.
4. **Approved evaluation instructions and schema:** Freeze the five-label
   annotation policy, including genuine `unknown` versus disputed status,
   and approve a dedicated evaluation form/schema. Do not repurpose either
   existing collection template or enter evaluation data into them.
5. **Pilot acceptance rules:** Predefine what the process pilot must
   demonstrate (consent capture, privacy handling, reviewer independence,
   adjudication, withdrawal/deletion, and split checks). Set a minimum
   reviewer-agreement rule before reviewing any pilot outcomes; do not
   interpret the process pilot as a detector-performance test.
6. **Leakage procedure and ownership:** Assign responsibility for exact and
   privacy-safe near-duplicate review, contributor/source/template grouping,
   split assignment, and locked-label custody. Define how duplicates,
   uncertain lineage, and withdrawals affect the split manifest.
7. **Scope and sourcing approval:** Confirm allowed sources and the distinction
   between volunteer-written text, consented contributions, verified public
   sources, and synthetic material. Keep synthetic examples separate and
   never use them to claim real-world accuracy.

## Safe next actions

- Obtain project-owner approval to address the prerequisites above; until then,
  do not invite contributors or accept messages.
- Prepare and review evaluation-specific consent, storage/retention/
  withdrawal procedures, bilingual annotation instructions, and the
  dedicated schema as separate operational materials before any submission.
- Confirm reviewer availability and agree on independent annotation and
  adjudication procedures before opening access to candidate text.
- Establish and dry-run privacy, duplicate, grouping, split, and withdrawal
  controls without using real messages. Keep all existing templates and
  datasets unchanged.
- Only after those checks pass, request explicit authorization to start the
  bounded process pilot described in the Phase 8.42 design. Keep its results
  limited to workflow feasibility; seek separate approval before any
  evaluation or model use.

## Final decision

**NO-GO — a small language-evaluation data collection pilot cannot safely
begin under the currently evidenced operational materials.** The evaluation
design is a useful basis for a future pilot, but purpose-specific consent,
verified reviewer availability, operational privacy/storage/withdrawal
controls, an approved evaluation schema, and an executable leakage process
are still prerequisites. No real data has been collected or reviewed in this
phase.
