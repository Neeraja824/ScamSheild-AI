# Evaluation Pilot Owner Decision Register

**Phase:** 8.46
**Status:** Partial owner decisions recorded. Collection remains NO-GO.

This register identifies project-owner decisions and operational evidence
required before the multilingual language-evaluation pilot can collect
samples. It records no decisions on the project owner's behalf. Every
decision below is a mandatory collection gate and starts as `PENDING`.

The register is for language detection evaluation only. It does not authorize
scam classification, model training, public release, or application
integration.

## How to use this register

- The **project owner** must make and document each decision. Keep the
  decision field blank until the owner records an explicit answer.
- Assign a responsible person for each operational task; leave that field
  blank until the assignment is confirmed.
- Add an evidence/reference only after the referenced approval, procedure,
  or verification exists and has been checked.
- `PENDING` is the initial status for every item. Update it only from
  evidence; creating this document, completing a test, or leaving a field
  blank is not approval.
- Preserve the separation between:
  1. **Owner decision** — the choice/authorization the project owner must
     make;
  2. **Operational task** — work a named responsible person must complete;
  3. **Evidence to verify** — the record the project owner or delegate must
     inspect before marking the item approved.

## Phase 8.46 confirmed owner decisions

The following decisions are approved by the project owner and are recorded
from Phase 8.46. These entries do not create operational approval or convert
an incomplete safeguard into an evidenced, executable requirement.

1. Written informed consent is required before any genuine-message collection.
2. Volunteers may withdraw.
3. Withdrawn messages must be deleted from the dataset; related evaluation
   records must also be removed where feasible.
4. Access to genuine evaluation material is restricted to the project owner
   and approved reviewers.
5. Genuine messages must not be publicly shared or uploaded to GitHub.
6. Original messages must be deleted within 30 days after evaluation completes.
7. Only necessary anonymized evaluation results may be retained.
8. The project owner is the Data Steward, responsible for consent records,
   access control, deletion requests, and retention.
9. Volunteers must be 18 years of age or older.
10. Participation is voluntary, with no penalty for refusing or withdrawing.
11. The preferred private storage path is
    `C:\ScamShield-Private-Evaluation`, outside OneDrive. Folder creation and
    security verification are still pending.

## Phase 8.46 pending conditions

- The identities and qualifications of the two Telugu-capable independent
  reviewers have not yet been independently verified. Their willingness to
  participate was confirmed in Phase 8.49.
- The locked-test custodian remains pending; one reviewer is only a proposal
  and is not confirmed.
- The consent-record retention duration is not finalized.
- Folder security and access controls have not been verified.
- No genuine-message collection is authorized.

These pending conditions do not waive any mandatory collection gate. They
must not be inferred as owner approvals.

## Phase 8.49 reviewer willingness confirmation

Two Telugu-capable independent reviewers have explicitly agreed to participate
in the multilingual evaluation pilot. No personal names or contact details are
recorded in this register.

This confirmation establishes willingness and availability only. It does not
independently verify reviewer identities, Telugu/English competence, language
and script qualifications, conflicts of interest, adjudication suitability,
or replacement arrangements. Those checks remain mandatory and pending.

## Phase 8.50 reviewer self-reported language capabilities

Both willing reviewers report that they understand Telugu script, Romanized
Telugu, Telugu-English mixed messages, and English. This is self-reported
capability only; it is not independent verification of language competency,
identity, or qualifications. Independent competency verification remains
pending.

## Decision register

### 1. Project-owner authorization to conduct the pilot

**Why required:** No collection may proceed without explicit project-owner
authority for this purpose.

**What must be confirmed:** Whether to authorize the bounded, language-only
pilot; its permitted purpose, sources, scope, and limits; and that it is not
scam classification, model training, or application integration.

**Operational task:** Record the authorization and communicate its boundaries
to the people who may prepare or conduct the work.

**Evidence to verify:** Dated, attributable project-owner authorization
identifying the approved scope and applicable document versions.

| Owner decision | Responsible person | Evidence/reference | Status | Mandatory collection gate |
|---|---|---|---|---|
|  |  |  | PENDING | YES |

### 2. Final consent wording and approval

**Why required:** Existing contributor consent covers a different collection
purpose and must not be assumed to cover language evaluation.

**What must be confirmed:** Final wording explicitly describes language
detection evaluation, voluntary participation, permitted data/metadata,
restricted locked-test use, who may access samples, retention, withdrawal,
and separate consent for any future purpose. Confirm the wording does not
promise unapproved benefits, security, deletion, or other outcomes.

**Operational task:** Review and approve the final
[pilot consent](./EVALUATION_PILOT_CONSENT.md) and the separate method for
recording affirmative consent.

**Evidence to verify:** Approved, versioned consent text and an approved
consent-recording procedure.

| Owner decision | Responsible person | Evidence/reference | Status | Mandatory collection gate |
|---|---|---|---|---|
| **PENDING:** Final consent wording and affirmative-consent procedure are not yet approved. Written informed consent is confirmed as a mandatory prerequisite in Phase 8.46. |  |  | PENDING | YES |

### 3. Withdrawal contact and process

**Why required:** Contributors need a usable way to decline or withdraw, and
the project must be able to locate and remove an eligible sample without
putting identifying information in the dataset.

**What must be confirmed:** The actual contact/route, responsible handler,
withdrawal cutoff and handling after test locking, how an opaque consent
reference is used, how derived copies and split records are handled, and how
the request is acknowledged. Do not invent a contact or promise removal from
backups unless verified.

**Operational task:** Publish the approved route in the consent material and
test the workflow without real message content.

**Evidence to verify:** Approved written withdrawal procedure and evidence
that the route is staffed and can map a valid request to a sample using
separately protected records.

| Owner decision | Responsible person | Evidence/reference | Status | Mandatory collection gate |
|---|---|---|---|---|
| **PARTIAL:** Volunteers may withdraw; withdrawn messages and related evaluation records must be removed where feasible. The withdrawal route and executable process remain pending. |  | Phase 8.46 confirmed owner decisions | PENDING | YES |

### 4. Authorized data-access roles

**Why required:** Access to message text, consent administration, and locked
labels must be limited to people with an approved need.

**What must be confirmed:** Which roles may access sanitized samples,
consent/withdrawal records, reviewer annotations, and locked-test labels;
which roles are excluded; how access is granted, reviewed, and revoked.

**Operational task:** Approve and apply a least-privilege access list. Keep
identity/consent records separate from evaluation text.

**Evidence to verify:** Approved role matrix and current access-control
records; no individual or role is assumed by this register.

| Owner decision | Responsible person | Evidence/reference | Status | Mandatory collection gate |
|---|---|---|---|---|
| **APPROVED:** Genuine evaluation material is restricted to the project owner and approved reviewers. Operational access roles and control records remain to be established. | Project owner | Phase 8.46 confirmed owner decisions | APPROVED | YES |

### 5. Storage location and security controls

**Why required:** The project must not collect text into an unapproved,
unprotected location or commit it to the repository.

**What must be confirmed:** Approved storage location, encryption and access
controls, handling of backups and exports, audit/logging safeguards, and
prohibition on raw text in routine logs. Confirm whether the location is
permitted for the approved sources and access roles.

**Operational task:** Configure and verify the approved location before
receiving samples; keep evaluation text out of source control and unapproved
services.

**Evidence to verify:** Written storage approval and a documented security
check demonstrating the approved controls are in place.

| Owner decision | Responsible person | Evidence/reference | Status | Mandatory collection gate |
|---|---|---|---|---|
| **PENDING:** `C:\ScamShield-Private-Evaluation` outside OneDrive is the preferred location, but the folder and its security/access controls remain unverified. |  | Phase 8.46 pending conditions | PENDING | YES |

### 6. Retention period and deletion procedure

**Why required:** Contributors must be told how long data is retained, and
the project needs a credible deletion process.

**What must be confirmed:** Retention duration and start/end event, deletion
owner, deletion of sample text and unnecessary derivatives, backup handling,
and what non-identifying aggregate results may remain. Do not infer a period
or guarantee deletion behavior.

**Operational task:** Write, approve, and test the schedule and deletion
procedure in the approved storage environment before collection.

**Evidence to verify:** Approved retention/deletion policy with a specific
period and accountable role, plus evidence that the procedure is executable.

| Owner decision | Responsible person | Evidence/reference | Status | Mandatory collection gate |
|---|---|---|---|---|
| **PARTIAL:** Original messages must be deleted within 30 days after evaluation completes; only necessary anonymized evaluation results may be retained. The consent-record retention duration remains pending. | Project owner / Data Steward | Phase 8.46 confirmed owner decisions | PENDING | YES |

#### Phase 8.80 separate approval: qualification-validation evidence retention

This approval applies only to practical language-sample qualification
validation evidence, not genuine-message samples or pilot consent records.
Delete validation evidence no later than 14 calendar days after the approved
validation purpose and any authorized review, correction, or withdrawal
process are complete. Count from completion of that purpose and process, not
from the evidence creation date. Any necessary temporary copies follow the
same deletion deadline. Retain only minimal, non-identifying evidence that
deletion occurred, and do not retain unnecessary reviewer identity details.

This separate approval does not change the 30-day original-message deletion
rule above or resolve the pending consent-record retention duration. It does
not authorize folder creation, permissions changes, access grants,
appointments, reviewer contact, evidence collection, or assessment
administration. Genuine-message collection remains NO-GO.

### 7. Data steward appointment

**Why required:** A named accountable role is needed to enforce consent,
privacy, access, withdrawal, and record-management controls.

**What must be confirmed:** The person appointed as data steward, their
authority, scope, backup/coverage arrangements, and separation from detector
tuning where required.

**Operational task:** Make and record the appointment; ensure the steward
understands the approved procedures and access boundaries.

**Evidence to verify:** Explicit appointment and acknowledgement of
responsibilities. The person's name remains blank here until assigned.

| Owner decision | Responsible person | Evidence/reference | Status | Mandatory collection gate |
|---|---|---|---|---|
| **APPROVED:** The project owner is the Data Steward, responsible for consent records, access control, deletion requests, and retention. | Project owner | Phase 8.46 confirmed owner decisions | APPROVED | YES |

### 8. Independent bilingual reviewer availability and competency

**Why required:** Every sample requires two independent labels, and language
judgments require appropriate Telugu/English and script competence.

**What must be confirmed:** Two reviewers are available for the proposed
period; each can apply the frozen rubric and assess assigned items; at least
one reviewer for each sample is competent in both Telugu and English. Define
when another qualified reviewer must replace or supplement an annotator.

**Operational task:** Confirm availability and assess/document reviewer
competency before assigning samples. Do not infer availability from the
written workflow.

**Evidence to verify:** Confirmed assignments and competency-check records
held separately from the sample CSV. Reviewer identities are not prefilled
here.

| Owner decision | Responsible person | Evidence/reference | Status | Mandatory collection gate |
|---|---|---|---|---|
| **PARTIAL:** Two Telugu-capable independent reviewers have explicitly agreed to participate. Both report understanding Telugu script, Romanized Telugu, Telugu-English mixed messages, and English; this is not independently verified. Reviewer identities and qualifications remain unverified, and appointments, competency evidence, conflicts, adjudication, and replacement coverage remain pending. |  | Phase 8.49 reviewer willingness confirmation; Phase 8.50 self-reported language capabilities | PENDING | YES |

### 9. Reviewer conflict-of-interest declarations

**Why required:** A contributor, source connection, or detector-tuning role
may compromise independent annotation or blinding.

**What must be confirmed:** Which conflicts require recusal, how declarations
are recorded, who decides whether a conflict is material, and how a
replacement reviewer is assigned.

**Operational task:** Collect declarations before access to samples and
resolve conflicts before assigning work; retain only necessary,
non-identifying conflict status in the audit trail.

**Evidence to verify:** Approved conflict/recusal rule and confirmation that
assigned reviewers completed the declaration and any required recusal.

| Owner decision | Responsible person | Evidence/reference | Status | Mandatory collection gate |
|---|---|---|---|---|
|  |  |  | PENDING | YES |

### 10. Disagreement adjudicator appointment

**Why required:** Disagreement must be resolved consistently or excluded;
reviewer disagreement must not be mislabeled as gold `unknown`.

**What must be confirmed:** Appointment of a qualified adjudicator, their
Telugu/English competency, independence, access limits, and decision process.

**Operational task:** Confirm availability and implement the frozen
adjudication steps, preserving both independent labels and excluding
unresolved disputes from scored results.

**Evidence to verify:** Appointment, competency confirmation, and approved
adjudication procedure.

| Owner decision | Responsible person | Evidence/reference | Status | Mandatory collection gate |
|---|---|---|---|---|
|  |  |  | PENDING | YES |

### 11. Locked-test custodian and access restrictions

**Why required:** Locked-test labels and outcomes must remain unavailable to
people tuning the detector until the evaluation plan and detector version
are frozen.

**What must be confirmed:** Appointment of a custodian independent of detector
tuning; which people may access test text, labels, and results; access timing;
and the process for freezing and unblinding.

**Operational task:** Establish restricted storage and access, maintain the
split manifest, and document freeze/unblinding events.

**Evidence to verify:** Custodian appointment, access-control evidence, and
written lock/unblinding procedure.

| Owner decision | Responsible person | Evidence/reference | Status | Mandatory collection gate |
|---|---|---|---|---|
| **PENDING:** One reviewer is only a proposed custodian role and is not confirmed. The custodian, access restrictions, and lock/unblinding procedure remain pending. |  | Phase 8.46 pending conditions | PENDING | YES |

### 12. Dataset source permissions and license verification

**Why required:** Consent or public availability alone does not establish
permission for evaluation, retention, human review, or any intended release.

**What must be confirmed:** Which source categories are allowed; what
permission applies to each; who verifies source/license terms; and what
attribution, use, retention, or sharing restrictions apply. Exclude sources
whose permissions are unclear.

**Operational task:** Verify and record source-specific permission before
accepting any item; keep license records separate from message data where
appropriate. Keep synthetic items separate and do not count them as
real-world evaluation evidence.

**Evidence to verify:** Source-by-source permission review and applicable
license/consent references, with no unsupported provenance claims.

| Owner decision | Responsible person | Evidence/reference | Status | Mandatory collection gate |
|---|---|---|---|---|
| **PARTIAL:** Genuine messages must not be publicly shared or uploaded to GitHub. Source-category permissions, public-sharing limits, and license verification remain to be approved and evidenced. |  | Phase 8.46 confirmed owner decisions | PENDING | YES |

### 13. Pilot scope and sample targets

**Why required:** A bounded, approved scope prevents the process pilot from
becoming an unreviewed benchmark or expanding into unrelated data use.

**What must be confirmed:** Permitted sources, whether the Phase 8.42
process-only target of approximately 20 candidate items per each of five
categories (about 100 total) is appropriate, how genuine ambiguous and
non-linguistic `unknown` cases are represented, the target's non-accuracy
purpose, and how natural distribution versus category coverage is described.

**Operational task:** Freeze the pilot plan, inclusion/exclusion rules, and
sample-count stopping point before invitations. Do not solicit sensitive
material or invent provenance to fill a category.

**Evidence to verify:** Approved, versioned pilot scope and sampling plan
consistent with consent and source permissions.

| Owner decision | Responsible person | Evidence/reference | Status | Mandatory collection gate |
|---|---|---|---|---|
| **PARTIAL:** Volunteers must be 18+, participation must be voluntary, and refusal or withdrawal may have no penalty. The final pilot scope, sources, sample targets, and collection authorization remain pending. |  | Phase 8.46 confirmed owner decisions | PENDING | YES |

### 14. Privacy review and incident-response procedure

**Why required:** Human review is needed to identify residual personal
information, and the project needs a defined response if text is submitted
inappropriately or exposed.

**What must be confirmed:** Privacy-review criteria and reviewer role;
quarantine/exclusion process; who receives an incident report; containment,
access suspension, deletion, notification/escalation, and documentation
responsibilities. Confirm requirements without claiming legal compliance.

**Operational task:** Approve and dry-run the privacy and incident-response
procedure without real message data. Ensure automated checks are treated
only as warnings.

**Evidence to verify:** Approved procedure, responsible roles, and record of
a safe tabletop/process check; no incident policy is presumed.

| Owner decision | Responsible person | Evidence/reference | Status | Mandatory collection gate |
|---|---|---|---|---|
|  |  |  | PENDING | YES |

### 15. Final approval to begin collection

**Why required:** Readiness documents and completed operational work do not
themselves authorize collection.

**What must be confirmed:** The project owner has reviewed this completed
register, verified every mandatory decision and operational task, approved
the exact document/template versions, and explicitly authorized the bounded
collection start.

**Operational task:** Record the final go/no-go outcome and communicate it to
the assigned data steward and reviewers before any invitation or submission.

**Evidence to verify:** Explicit, attributable, dated project-owner start
approval referencing the completed register and approved versions. No
automatic approval is permitted.

| Owner decision | Responsible person | Evidence/reference | Status | Mandatory collection gate |
|---|---|---|---|---|
| **PENDING:** No genuine-message collection is authorized. This register does not replace the separate final project-owner start decision. |  | Phase 8.46 pending conditions | PENDING | YES |

## Final pre-collection gate

**Mandatory collection gate: `NO-GO` until every owner-approved safeguard is
evidenced as operational, both Telugu-capable independent reviewers and the
custodian arrangements are confirmed, storage security and access controls
are verified, consent-record handling is finalized, and explicit final start
authorization is recorded. No genuine-message collection may begin while any
of these prerequisites remain unresolved.**

The only permitted outcomes are:

- **`NO-GO`** — Any mandatory decision is unresolved, not explicitly
  approved, or lacks verifiable evidence; any required operational task is
  incomplete; or the final start approval is absent. Collection must not
  begin.
- **`GO WITH CONDITIONS`** — May be considered only after every mandatory
  decision and safety gate is approved and evidenced. Conditions must be
  explicit, bounded, and must not waive or defer any mandatory consent,
  privacy, reviewer, source-permission, or security control. This outcome
  cannot authorize collection while a mandatory gate is incomplete. If a
  condition affects a mandatory control, the outcome is `NO-GO` until it is
  resolved.
- **`GO`** — Every mandatory decision is explicitly approved and evidenced,
  every required operational task is complete, the approved consent and
  storage/review procedures are ready, and the project owner has documented
  final authorization to begin the bounded collection.

**Current outcome: `NO-GO`.** Phase 8.46 recorded several owner-approved
privacy, consent, access, withdrawal, retention, and steward decisions, but
mandatory operational evidence remains incomplete. In particular, two
independent Telugu-capable reviewers, the locked-test custodian, the
consent-record retention duration, verified storage security, source
permissions, the final pilot scope, and the separate final start approval
remain unresolved. No genuine-message collection is authorized. Document
creation, a blank template, a successful test, or an assumption is never
automatic approval.

## Ordered safe next actions for the project owner

1. Decide whether to authorize the bounded, language-only pilot and confirm
   its purpose and limits; record the decision in item 1.
2. Confirm the pilot scope, eligible source categories, and process-only
   target in item 13. Confirm that no unrelated training or scam-classification
   use is included.
3. Appoint the data steward and locked-test custodian; assign responsible
   people and document their access boundaries in items 7 and 11.
4. Approve the consent wording and affirmative-consent record process. Decide
   and publish the withdrawal contact/process, retention period, and deletion
   procedure in items 2, 3, and 6. Do not invent missing contacts or periods.
5. Approve authorized roles, storage location, and security controls; verify
   access and incident-response procedures in items 4, 5, and 14.
6. Confirm reviewer availability and competency, collect conflict
   declarations, and appoint a qualified adjudicator in items 8, 9, and 10.
7. Approve source permissions and have each source/license basis verified
   before use in item 12.
8. Complete operational dry runs without real message text; validate the
   consent process, blank template, review workflow, duplicate/grouping
   controls, and locked-test access restrictions. Attach evidence references
   to the relevant items.
9. Review every mandatory item and update statuses only when the owner
   decision, responsible person, operational completion, and evidence are
   recorded. If any mandatory item remains unresolved, keep the outcome
   `NO-GO`.
10. Only after all mandatory gates pass, make and record the separate final
    start decision in item 15. Do not invite contributors or accept samples
    before that explicit approval.

## Basis documents

This register operationalizes the outstanding prerequisites identified in
the [Phase 8.43 readiness audit](./EVALUATION_PILOT_READINESS_AUDIT.md), the
[Phase 8.44 consent](./EVALUATION_PILOT_CONSENT.md),
[reviewer workflow](./EVALUATION_REVIEWER_WORKFLOW.md), and
[operational checklist](./EVALUATION_PILOT_OPERATIONAL_CHECKLIST.md), while
preserving the scope and safeguards in the
[Phase 8.42 preparation design](./EVALUATION_DATASET_PREPARATION_DESIGN.md)
and [independent evaluation protocol](./INDEPENDENT_LANGUAGE_EVALUATION_PROTOCOL.md).
