# Synthetic Reviewer Assessment Owner Decision Register

**Phase:** 8.57

**Status:** All decisions pending. Synthetic assessment administration remains
NO-GO.

**Scope:** Synthetic reviewer competency assessment administration only.

This register is a decision aid for the project owner. It records no approvals
on the owner's behalf. A blank evidence field is not evidence of approval.
Completing this register does not authorize genuine-message collection.

## Scope and boundaries

This register concerns administration of the existing 17-item synthetic
language competency assessment to willing reviewers and the handling of their
assessment responses. It does not cover collecting or evaluating genuine
messages, detector evaluation, scam classification, training, or deployment.

The separate [pilot owner decision register](./EVALUATION_PILOT_OWNER_DECISION_REGISTER.md)
and [authorization gate audit](./EVALUATION_PILOT_AUTHORIZATION_GATE_AUDIT.md)
govern genuine-message collection. Their decisions neither authorize nor
automatically prohibit this separate synthetic assessment. Assessment
responses still require their own owner-approved handling and safeguards.

No reviewer has been contacted for this phase. The assessment has not been
distributed or administered, and no responses have been collected.

## Baseline

Initial `git status --short --untracked-files=all` was clean; there were no
pre-existing modified or untracked files at the start of this phase.

The seven inspected source documents and baseline SHA-256 hashes:

| Source document | SHA-256 |
|---|---|
| [REVIEWER_COMPETENCY_ASSESSMENT.md](./REVIEWER_COMPETENCY_ASSESSMENT.md) | `A13C5AE0D8C26EC98F34ED3CB1FA397F7A601551B0F19CEB2B2CE45054504919` |
| [REVIEWER_COMPETENCY_ANSWER_KEY.md](./REVIEWER_COMPETENCY_ANSWER_KEY.md) | `DE354D40A8A7A5E62FC217A5043000ACE4C21764D0391C591C06EA1438C280E3` |
| [REVIEWER_COMPETENCY_ASSESSMENT_PROTOCOL.md](./REVIEWER_COMPETENCY_ASSESSMENT_PROTOCOL.md) | `CF29F530CF3A4140395D90B72D7997318E0B7E0F894A8BA55837468D504C52E0` |
| [EVALUATION_REVIEWER_WORKFLOW.md](./EVALUATION_REVIEWER_WORKFLOW.md) | `824E1B9D369B332CFD1F922B87E193B60EC499F9E208C66E0308CEF8703EFFAA` |
| [EVALUATION_PILOT_OWNER_DECISION_REGISTER.md](./EVALUATION_PILOT_OWNER_DECISION_REGISTER.md) | `863AB5FB7698F1929220376B9B84575597D8CB8B9B58A0F62B67E87BDEC938D3` |
| [EVALUATION_PILOT_AUTHORIZATION_GATE_AUDIT.md](./EVALUATION_PILOT_AUTHORIZATION_GATE_AUDIT.md) | `6CB330B7C81E74DA49176B9A10671311FB25C9DDB00621A9C9CD0B0E16B2303B` |
| [REVIEWER_ASSESSMENT_ADMINISTRATION_READINESS_AUDIT.md](./REVIEWER_ASSESSMENT_ADMINISTRATION_READINESS_AUDIT.md) | `D5DB09FC54CBE27BB137ADD8A5E441F10D858DE02C7993E29177069552995DCE` |

## Decision items

For each item, the owner decision must be recorded explicitly. Do not infer
approval from reviewer willingness, self-reported capability, a proposed
protocol, or completion of this register.

### 1. Purpose and narrow scope

**Decision/question:** Is the assessment's purpose limited to a formative,
descriptive check of reviewer application of the five-way language rubric to
the 17 fictional prompts?

**Options:** Approve that narrow purpose; revise the stated purpose and scope;
or decline the assessment.

**Current evidence:** The assessment and protocol limit the material to
synthetic language assessment and disclaim detector accuracy, scam
classification, professional translation quality, broad proficiency, and
automatic appointment.

**Risk/implication:** A broader purpose could turn this small, unvalidated
pack into unsupported evidence of competency or accuracy.

**Owner decision:** `PENDING`

**Evidence/approval record:**

**Required follow-up action:** Define the allowed purpose, audience, uses,
limits, and exact assessment/protocol versions in an attributable owner
decision.

### 2. Explicit authorization to administer

**Decision/question:** Does the project owner explicitly authorize
administration of the identified synthetic assessment version?

**Options:** Authorize the bounded synthetic assessment after prerequisites
are met; decline; or defer pending specified safeguards.

**Current evidence:** No assessment-specific owner authorization is recorded.
The pilot register's collection authorization is separate and remains
pending.

**Risk/implication:** Reviewer willingness and a written protocol do not
authorize administration.

**Owner decision:** `PENDING`

**Evidence/approval record:**

**Required follow-up action:** Record an attributable owner decision naming
the scope, version, permitted purpose, and any preconditions. No assessment
may be administered before explicit authorization.

### 3. Coordinator appointment and responsibilities

**Decision/question:** Who, if anyone, is authorized to coordinate this
assessment, and what are their responsibilities?

**Options:** Appoint an authorized coordinator with defined duties; assign
the project owner to those duties; or appoint no coordinator and do not
administer.

**Current evidence:** The protocol requires a project-owner-authorized
coordinator but does not identify or appoint one.

**Risk/implication:** Unassigned coordination can expose the key, compromise
independence, or leave responses and access uncontrolled.

**Owner decision:** `PENDING`

**Evidence/approval record:**

**Required follow-up action:** Record the authorized person/role, scope,
authority, access limits, and responsibility for version control, delivery,
submission locking, and response handling.

### 4. Each reviewer's agreement to complete this assessment

**Decision/question:** Has each reviewer separately agreed to complete this
specific synthetic competency assessment?

**Options:** Confirm assessment-specific agreement from each reviewer before
invitation; do not proceed for a reviewer who has not agreed; or decline the
assessment.

**Current evidence:** The pilot register records that two reviewers agreed
to participate in the language-evaluation pilot and self-report language
familiarity. It does not record their agreement to complete this assessment.

**Risk/implication:** Treating prior pilot willingness as assessment-specific
agreement would assume consent that is not documented.

**Owner decision:** `PENDING`

**Evidence/approval record:**

**Required follow-up action:** Before any invitation or distribution, obtain
and record each reviewer's explicit, voluntary agreement to this assessment
and its bounded handling process. Do not infer it from prior willingness.

### 5. Assessment delivery and independent response process

**Decision/question:** What approved process will deliver the same assessment
version separately and ensure independent completion?

**Options:** Approve a defined channel and process that prevents collaboration
and access to another response; select another owner-approved process; or
defer administration.

**Current evidence:** The protocol calls for separate issuance, independent
completion, no discussion, version/order recording, and no access to the
other response. No channel or operational process is approved.

**Risk/implication:** Shared access, discussion, or inconsistent versions can
invalidate the independence and comparability of responses.

**Owner decision:** `PENDING`

**Evidence/approval record:**

**Required follow-up action:** Specify the delivery and return method,
version identification, independence instructions, and coordinator checks
before distribution.

### 6. Answer-key separation and access restrictions

**Decision/question:** How will access to the separate answer key be
restricted until the authorized time?

**Options:** Approve a verified access-control arrangement that withholds the
key from reviewers; approve another verified arrangement; or do not
administer.

**Current evidence:** The key is a separate document, but the protocol warns
that file separation does not enforce access control and repository access
must not be assumed restricted. No control is evidenced.

**Risk/implication:** Premature key access undermines independent responses
and makes the assessment uninterpretable.

**Owner decision:** `PENDING`

**Evidence/approval record:**

**Required follow-up action:** Approve, implement, and verify who may access
the key, where it is available, and when access may be granted. Do not claim
security based on file separation alone.

### 7. Response locking and submission deadline/process

**Decision/question:** What is the submission deadline and how will each
response be locked before any comparison or answer-key access?

**Options:** Approve a specific deadline, late-submission rule, lock event,
and record of lock status; or defer administration until these are defined.

**Current evidence:** The protocol requires both submissions to be complete
and locked before comparison or key access, but defines no deadline or
operational lock mechanism.

**Risk/implication:** Unclear completion or post-submission changes can
compromise independence and reveal answers prematurely.

**Owner decision:** `PENDING`

**Evidence/approval record:**

**Required follow-up action:** Define the deadline, how receipt/completion is
confirmed, how edits are prevented after lock, and the event that permits
comparison or key access.

### 8. Response storage location and access permissions

**Decision/question:** Where may assessment responses be stored, and which
roles may access them?

**Options:** Approve a specified location and least-privilege role list after
verification; choose another documented arrangement; or do not collect
responses.

**Current evidence:** The protocol does not establish secure storage or
authorize response collection. No assessment-response location or access
permissions are recorded. The private path in the collection register is
preferred for genuine evaluation material and is not evidence of a verified
assessment-response store.

**Risk/implication:** Responses or any associated identifiers could be
exposed, retained in an unapproved location, or accessible to unauthorized
people.

**Owner decision:** `PENDING`

**Evidence/approval record:**

**Required follow-up action:** Approve the response location and access
permissions, verify them before use, and document who can view, export,
change, and delete responses. Do not create a folder or claim controls exist
through this register.

### 9. Reviewer identity linkage and privacy safeguards

**Decision/question:** Will responses be linked to reviewer identities, and
if so, why is linkage necessary and how will it be protected?

**Options:** Do not link identities and use only approved opaque codes; or
approve a justified, separately protected linkage with restricted access and
a defined deletion point. If neither is approved, do not collect responses.

**Current evidence:** The assessment says to use a non-identifying reviewer
code if one is assigned. The protocol says any administrative linkage, if
required, must be handled separately under an approved process and does not
authorize collecting such records.

**Risk/implication:** Unnecessary identity linkage increases privacy risk;
an undocumented mapping prevents reliable access and deletion controls.

**Owner decision:** `PENDING`

**Evidence/approval record:**

**Required follow-up action:** Decide whether linkage is necessary, record
the justification and minimum data, and approve separate access, retention,
and deletion safeguards for any mapping. Do not place names or contact
details on assessment responses.

### 10. Response retention and deletion schedule

**Decision/question:** How long will assessment responses and any separate
identity mapping be retained, and what triggers deletion?

**Options:** Approve a specific period and deletion process for each record
type; approve no retention beyond a defined immediate use; or do not collect
responses until a schedule is approved.

**Current evidence:** No assessment-response retention or deletion schedule
is documented. The collection register's rules for genuine messages and
consent records do not decide retention for assessment responses.

**Risk/implication:** Responses may be retained longer than necessary or
deleted without a defined owner, including copies or identity mappings.

**Owner decision:** `PENDING`

**Evidence/approval record:**

**Required follow-up action:** Set the retention trigger and period, deletion
responsibility, treatment of backups/exports, and separate schedule for any
linkage. Do not infer a period from the collection register.

### 11. Assessor identity, qualifications, independence, and conflicts

**Decision/question:** Who may compare responses, what qualifications and
independence are required, and how will conflicts be declared and handled?

**Options:** Appoint an assessor only after verifying relevant qualifications
and independence and approving conflict/recusal handling; or defer
comparison and competency conclusions.

**Current evidence:** The protocol says assessor identity, independence, and
language competency must be established before competency determinations.
No assessor, qualification evidence, or assessor conflict declaration is
recorded.

**Risk/implication:** An unqualified or conflicted assessor could misread
language evidence or make unsupported competency conclusions.

**Owner decision:** `PENDING`

**Evidence/approval record:**

**Required follow-up action:** Define qualifications, independence and
conflict criteria; appoint an assessor; verify and document the criteria
before comparing responses. Do not assume either reviewer or the coordinator
is qualified to assess the other.

### 12. Qualitative competency criteria and allowed conclusions

**Decision/question:** Which qualitative criteria and conclusions may be
used, and what claims are expressly out of scope?

**Options:** Approve bounded descriptive criteria/outcomes before reviewing
responses; allow item-level descriptive observations only and leave
competency unverified; or defer assessment.

**Current evidence:** The protocol defines possible descriptive outcomes,
bars numerical pass thresholds, and requires owner approval of criteria
before responses are reviewed. No approval is recorded.

**Risk/implication:** Unapproved criteria or invented cutoffs could turn
subjective observations into unsupported qualification or appointment
decisions.

**Owner decision:** `PENDING`

**Evidence/approval record:**

**Required follow-up action:** Approve criteria and permitted conclusions
before response review. Prohibit numerical thresholds, automatic
appointments, claims of broad proficiency, and claims of verified competency
that the approved process does not support.

### 13. Unknown, ambiguous, disputed, and disagreement cases

**Decision/question:** How will item-level uncertainty, disputed answers,
disagreement with the key, and unresolved cases be handled?

**Options:** Adopt the protocol's distinction and appoint qualified review
for unclear cases; revise/exclude unclear items before use; or leave affected
results inconclusive.

**Current evidence:** The assessment and workflow distinguish item-level
`unknown` from reviewer disagreement (`disputed`). The protocol says a
differing answer alone is not incompetence and an unclear item/key needs
qualified review or revision/exclusion. No assessment-specific reviewer for
key disputes is appointed.

**Risk/implication:** Converting disagreement to `unknown`, forcing
agreement, or scoring an ambiguous key as reviewer error would produce
misleading results.

**Owner decision:** `PENDING`

**Evidence/approval record:**

**Required follow-up action:** Approve a written procedure preserving both
responses, using qualified review for key concerns, and leaving unresolved
cases disputed/inconclusive. Keep the existing five labels and the
`unknown`/`disputed` distinction.

### 14. Native-speaker review of Telugu examples

**Decision/question:** Must the Telugu-script, Romanized Telugu, and
Telugu-English examples and intended answers receive qualified native-speaker
or equivalent Telugu-English review before use?

**Options:** Require qualified review and corrections before administration;
permit only a clearly limited formative use with the unvalidated status
disclosed; or defer use pending review.

**Current evidence:** The answer key states that Telugu and Romanized Telugu
examples were manually authored and have not been validated by a native
speaker. No such review is documented. A08 and A10 are intentionally
under-informative; A08 has a possible Telugu reading and A10 is a short
script fragment.

**Risk/implication:** Unnatural, inaccurate, or ambiguous language content
could assess item construction rather than reviewer understanding. No
validation claim is supported.

**Owner decision:** `PENDING`

**Evidence/approval record:**

**Required follow-up action:** Decide whether review is required for this
use. If required, obtain qualified review of all Telugu-script, Romanized
Telugu, and mixed items and their key; record any corrections and retain the
no-validation caveat until review is completed.

### 15. Suitability of 17 items for a formative descriptive pilot only

**Decision/question:** Is the current 17-item set suitable for a narrowly
formative descriptive pilot, without statistical validity or broad
competency claims?

**Options:** Approve only that bounded use; revise/review the set first; or
do not use it.

**Current evidence:** The pack covers five labels with 4 `english`, 3 `te`,
3 `romanized_te`, 4 `te_en`, and 3 `unknown` items. The protocol describes
the assessment as small, manually authored, and not proof of broad language
proficiency, accuracy, or reviewer readiness for every sample.

**Risk/implication:** Treating 17 prompts as a validated or statistically
representative test could support conclusions the materials cannot establish.

**Owner decision:** `PENDING`

**Evidence/approval record:**

**Required follow-up action:** Decide whether the item set is adequate for
the limited descriptive purpose in item 1, subject to the language-review
decision in item 14. Explicitly exclude statistical validity, prevalence,
real-world accuracy, and automatic qualification claims.

### 16. Reviewer feedback and withdrawal procedure

**Decision/question:** What feedback may reviewers provide, how can they
withdraw from the assessment, and what happens to a response already
submitted?

**Options:** Approve a clear voluntary stop/withdrawal and feedback process,
including response deletion or permitted retention; or do not request or
retain responses until a process is approved.

**Current evidence:** The assessment asks reviewers to complete independently
and allows a non-identifying code if assigned. The collection register has
general volunteer withdrawal decisions for genuine-message collection, but
does not define withdrawal or feedback for competency-assessment responses.

**Risk/implication:** Without an assessment-specific process, reviewers may
not know whether participation is voluntary, how to stop, or how a submitted
response will be handled.

**Owner decision:** `PENDING`

**Evidence/approval record:**

**Required follow-up action:** Define voluntary participation, a feedback
route, withdrawal timing, response deletion/retention consequences, and
handling of any identity linkage. Communicate the approved terms before
seeking assessment-specific agreement.

### 17. Final administration authorization gate

**Decision/question:** What evidence must be complete before the project
owner may authorize administration, and who records that final decision?

**Options:** Authorize only after all applicable prior decisions and
operational safeguards are evidenced; defer while any item is pending; or
decline administration.

**Current evidence:** No assessment-specific final administration approval
is recorded. The readiness audit recommends NO-GO. Genuine-message
collection has a separate NO-GO gate.

**Risk/implication:** A completed register or proposed process could be
misread as authorization unless the final gate is explicit.

**Owner decision:** `PENDING`

**Evidence/approval record:**

**Required follow-up action:** Define the final evidence checklist and
require an attributable, dated project-owner GO/NO-GO decision identifying
the approved versions and scope. No invitation, distribution, administration,
or response collection may occur before explicit GO.

## Separate collection boundary

This register does not revise or complete any decision in the [genuine-message
collection register](./EVALUATION_PILOT_OWNER_DECISION_REGISTER.md). The
collection register remains subject to its own pending consent, source,
storage, reviewer, adjudicator, custodian, scope, and final-start gates.
Approval to administer a synthetic assessment, if later granted, would not
authorize genuine-message collection. Assessment administration also remains
NO-GO unless the separate decisions in this register are explicitly resolved.

