# Evaluation Dataset Preparation Design

**Status:** Planning only. No evaluation examples have been collected, imported,
or reviewed for this document. This design does not authorize collection or use
of a dataset.

## 1. Purpose and scope

Prepare a future, independent, human-reviewed dataset to evaluate language
evidence for the five detector outcomes below. This is a language-identification
evaluation only; it does not assess scam, spam, legitimacy, intent, or safety.
It does not approve detector changes, model training, or application
integration.

The current detector module exposes separate experimental helpers rather than
a unified five-way `detect_language()` decision. A future evaluation must name
the exact detector interface and version being evaluated; it must not present
separate helper outputs as a combined production classifier. See the
[independent evaluation protocol](./INDEPENDENT_LANGUAGE_EVALUATION_PROTOCOL.md)
and [language detection design](./LANGUAGE_DETECTION_DESIGN.md).

## 2. Dataset scope and gold labels

Use exactly these gold language labels:

| Label | Gold-label definition |
|---|---|
| `english` | Informative English content with no meaningful Telugu. Latin script alone, names, acronyms, or isolated shared words are insufficient. |
| `te` | Informative Telugu content primarily written in Telugu script. Incidental English, names, numbers, and symbols do not by themselves make it mixed. |
| `romanized_te` | Telugu expressed in Latin letters, without a meaningful English contribution. Latin letters or an isolated possible Telugu token are insufficient. |
| `te_en` | Telugu and English both make meaningful contributions, whether Telugu is in Telugu script or Latin letters. Script coexistence or an isolated English name/borrowed term is insufficient. |
| `unknown` | Genuinely ambiguous or insufficient language evidence, unsupported language/script, too little linguistic content, or non-linguistic content. It must include real ambiguous cases and non-linguistic examples, not just random meaningless strings. Examples of useful kinds include short fragments with plausible competing readings, unsupported-language text, and inputs consisting only of numbers, punctuation, URLs, or emojis. These are categories, not examples to populate a dataset. |

Use `unknown` for the item’s defensible gold outcome, not as a substitute for
reviewer disagreement. Keep unresolved disagreement marked as disputed and
exclude it from scored results. Preserve original writing, script, spelling,
and meaningful punctuation after privacy review; do not translate,
transliterate, or rewrite an item to make it fit a label.

## 3. Ethical sample sourcing

Use only a documented, appropriate permission or reuse basis:

1. **Volunteer-written everyday examples:** Invite volunteers to write
   ordinary, non-sensitive language examples in their own words. Participation
   is voluntary. Record their source category honestly; do not describe
   composed examples as received messages or claim they establish accuracy on
   naturally occurring communications.
2. **Consented contributor examples:** Accept only text contributors are
   authorized to share and have explicitly permitted for independent language
   evaluation, after they have removed sensitive and identifying details.
   Never request an unredacted original, screenshot, attachment, or private
   conversation involving another person.
3. **Public datasets:** Use only after a responsible reviewer verifies the
   specific source’s terms, license, attribution requirements, permitted
   human-review and evaluation use, and any restrictions on retention or
   redistribution. Public availability alone is not permission. Keep a
   non-identifying source reference and the terms-review record outside the
   message CSV where feasible.
4. **Synthetic examples:** Keep synthetic data in a separate development or
   software-test collection, clearly marked synthetic. It can exercise
   handling of controlled cases but cannot count toward the real-world
   evaluation denominator or establish real-world accuracy. Do not mix it
   invisibly into a naturalistic sample.

Do not use unauthorized private messages, scrape personal conversations or
accounts, or invent claims of real-world provenance. Do not source examples
from the existing detector’s rules, vocabulary, tests, or other evaluation
items and call them independent evidence. Existing regression tests may remain
software checks, not evaluation samples. Keep source records and raw material
out of the repository unless a separately approved storage plan explicitly
allows it.

## 4. Human annotation workflow

### Reviewer qualifications and independence

- Every primary and second annotator must be fluent in both Telugu and English
  and competent to judge Telugu script, Romanized Telugu, and meaningful
  code-switching. An annotator who cannot reliably assess a particular item
  must mark it uncertain rather than guess.
- A third adjudicator, when needed, must also be fluent in Telugu and English
  and qualified to assess the disputed language/script distinction.
- Freeze the label guide and annotation instructions before review. Present
  each annotator the same privacy-screened text and neutral item reference,
  without detector output, source contributor identity, or the other
  annotator’s decision.
- Have annotators submit and lock their labels independently before any
  comparison or discussion. Use separate review views or sealed submissions;
  do not reveal another decision until both first-pass annotations are
  recorded.
- Record first and second labels separately. After comparison, a qualified
  third reviewer may adjudicate; retain both independent labels, the
  adjudicated label, and a concise non-identifying reason code. Do not replace
  the initial labels with the final decision.

### Decision and disagreement policy

The definitions in Section 2 determine the gold label. Reviewers assess
meaningful language as written, not script counts alone. Names, links, numbers,
punctuation, emojis, acronyms, and borrowed words do not independently prove a
language. Assign `te_en` only when both Telugu and English contribute
meaningfully. Assign `unknown` for genuine ambiguity, unsupported language,
non-linguistic-only text, or insufficient content after qualified review.

If first-pass labels differ, mark the item `disputed` pending adjudication.
The adjudicator may resolve it using the frozen policy without seeking
identifying context. If disagreement remains, retain it as unresolved and
exclude it from scored evaluation; never convert disagreement itself into
gold `unknown`. Report agreement before adjudication, adjudication counts, and
unresolved disputes. Report raw agreement and category-level disagreement;
if appropriate, also report Cohen’s kappa with its class-imbalance
limitations. Reviewer qualifications and pseudonymous reviewer codes must be
kept separate from direct identity and not placed in public reports.

## 5. Privacy, consent, and retention

- Before any contribution is accepted, obtain explicit, informed, voluntary
  permission for this independent language-evaluation purpose. Explain who
  may access the data, intended retention, whether examples will be shared,
  and the withdrawal process. Existing consent for training or another
  collection purpose does not automatically cover this evaluation.
- Remove or safely replace names, usernames, phone numbers, email addresses,
  physical and precise location details, OTPs and verification codes,
  passwords, financial/account/payment details, identifying URLs when
  unnecessary, and any other direct or indirect personal identifiers. Review
  surrounding context as well as obvious patterns. If redaction would make
  the language label unreliable, or safety is uncertain, exclude the item.
- Do not retain unredacted originals in the dataset, project folder, notes, or
  temporary files. Do not retain screenshots, attachments, or an identity-to-
  message key with the evaluation dataset.
- Use approved protected storage with encryption in transit and at rest where
  available. Restrict access to the data steward and assigned annotators who
  need it; log access and avoid raw text in logs, reports, or issue trackers.
  Keep consent administration and any withdrawal contact channel separate
  from sample text and annotation records.
- Provide a withdrawal route that does not require adding a person’s identity
  to the evaluation data. If a separate receipt or lookup mechanism is
  necessary, hold it separately with restricted access and a defined
  deletion date. On a valid withdrawal, remove the sample and its derived
  copies where feasible, update the split manifest, and document the removal
  without retaining the withdrawn text.
- Before collection, set and communicate a specific retention period and
  deletion owner. At expiry, delete raw evaluation text and unnecessary
  linkage records from active storage and scheduled backups as the approved
  storage process permits; retain only non-identifying aggregate results
  where appropriate.
- Automated detectors, validators, or reviewer checklists can flag possible
  privacy risks but cannot verify that text is anonymized, that consent was
  actually obtained, or that a license permits use. A qualified human must
  review privacy and permission evidence. Do not claim automatic verification.

If consent, source permission, privacy review, or withdrawal status is absent,
unclear, or withdrawn, quarantine or exclude the item; it is not eligible for
evaluation.

## 6. Split and leakage controls

1. **Deduplicate before splitting.** Check exact duplicates after a documented
   conservative normalization that does not alter stored text. Check
   near-duplicates and paraphrase/template variants using privacy-protective
   methods, then have authorized reviewers resolve flagged pairs. Do not send
   private text to unapproved external similarity services.
2. **Group related material.** Assign opaque, non-identifying grouping IDs for
   contributor, conversation, source lineage, campaign, prompt/template, and
   near-duplicate family as applicable. Keep every item related by any of
   these dimensions in one split. Never use a person’s name, handle, contact
   information, or other direct identifier as a group ID.
3. **Prevent contributor overlap.** Assign all samples from a contributor to
   one split only. Where public-source records cannot be grouped by
   contributor, group at least by source and identifiable source lineage.
   If safe, reliable grouping is impossible, exclude the source from the
   locked test set.
4. **Prevent template/source leakage.** Keep volunteer prompts, elicitation
   templates, public-source collections, synthetic generation recipes, and
   their close variants from crossing development and locked-test boundaries.
   Avoid repeated boilerplate that lets a detector recognize the prompt or
   source rather than language. Track source and template lineage in a
   restricted manifest.
5. **Lock the test set.** A custodian not tuning the detector controls the
   locked labels and split manifest. Keep test examples and labels inaccessible
   to developers during iteration. Freeze the detector/interface and version,
   analysis plan, metrics, and acceptance criteria before unblinding test
   results. Do not use test errors to tune rules, vocabulary, thresholds, or
   prompts. Any test item used for tuning becomes development data and must
   be removed from the locked test set; a fresh independent test set is then
   required.
6. **Audit boundaries.** Repeat exact and near-duplicate checks across splits
   after assignment, verify that each contributor/source/template group has
   one split assignment, and document exclusions and checks. Keep raw text
   out of split audit reports.

Use separate development, locked-test, and (if needed) challenge-set
partitions. A challenge set may deliberately overrepresent edge cases and
must be reported separately from any prevalence-oriented results.

## 7. Proposed future CSV schema

This is a proposal only. Do not create or populate a CSV in this phase.

| Field | Purpose and constraints |
|---|---|
| `sample_id` | Random opaque sample reference, unique within the dataset. Must not encode a name, contact, source identity, or reversible personal information. |
| `text` | Original submitted wording after human privacy review and necessary redaction. Never store unredacted originals or direct identifying information here. |
| `gold_language_label` | One of `english`, `te`, `romanized_te`, `te_en`, or `unknown`, assigned under the frozen guide. Blank while pending or disputed. |
| `source_category` | Controlled category such as `volunteer_written`, `consented_contribution`, or `licensed_public_dataset`. Do not put an individual’s identity or private conversation details here. |
| `consent_status` | Evaluation-purpose permission status, e.g. `confirmed`, `not_applicable_verified`, `pending`, `withdrawn`, or `not_confirmed`. Only eligible, confirmed permission may enter evaluation. This field records a reviewed status; it is not proof by itself. |
| `synthetic_flag` | Boolean distinguishing synthetic material. Synthetic rows must be excluded from real-world evaluation metrics and kept in a separate partition/report. |
| `annotator_1_label`, `annotator_2_label` | Independent first-pass labels, kept distinct and hidden from one another until both are locked. These must contain labels only, not reviewer names or contact details. |
| `annotator_agreement` | Controlled status such as `agree`, `disagree`, `adjudicated`, or `unresolved`. It must not include reviewer identity. |
| `adjudicated_label` | Final resolved label, if adjudication is completed. Leave blank for unresolved cases. |
| `review_status` | Workflow status such as `pending`, `privacy_hold`, `disputed`, `adjudicated`, `approved`, or `excluded`; only approved records are eligible for the intended split. |
| `contributor_group_id` | Opaque grouping key used to keep one contributor’s samples in one split. Must not contain or encode a direct identifier and must not be reversible from the CSV. |
| `split_group` | Opaque group key covering related contributor/source/conversation/template/near-duplicate lineage so related examples stay together. Do not use identifying values. |
| `split` | `development`, `locked_test`, or `challenge`; assigned only after grouping and leakage checks. |
| `privacy_review_status` | Human review result, e.g. `pending`, `passed`, or `excluded`; do not represent an automated scan as proof of anonymization. |
| `source_license_confirmation` | Status and, if needed, an opaque reference to a separately maintained terms record. No private source content, contributor identity, or identifying URL belongs in this field. |

Direct identifying information must never appear in any field, including
sample or group IDs, free-text notes, source/license references, reviewer
metadata, consent records, or filenames. Keep consent forms, contact/withdrawal
details, source-license documents, and any key needed to process withdrawal
outside the CSV, in separate access-controlled storage. Prefer not to retain a
linkage key at all. The proposed schema is not a validated implementation
contract; allowed values and validation rules need approval before future data
entry.

## 8. Practical pilot and staged expansion

### Stage A: process pilot

After separate approval of consent language, privacy handling, secure storage,
reviewer availability, and the schema, run a small process-only pilot of
approximately **20 candidate items per category** (about 100 total), including
genuine ambiguous and non-linguistic `unknown` cases. Use only items with
approved sourcing and explicit evaluation permission where required. This
pilot checks whether instructions, independent annotation, redaction, review
time, withdrawal handling, and split checks work in practice. It is not a
locked benchmark, should not be used to claim accuracy, and should not be
tuned against as if it were an independent final test.

### Stage B: refine and expand

Resolve operational problems, freeze revised annotation and privacy
procedures, then gather a separate development set for detector iteration and
expand independent sources and contributors. Preserve natural variation in
length, script, spelling, everyday topics, code-switching, and source. Do not
force people to write contrived examples or solicit sensitive material to fill
quotas.

### Stage C: locked descriptive evaluation

Following the Phase 8.41 recommendation, target at least **100 independent,
adjudicated locked-test examples in each of the five categories** (at least
500 total) as an initial descriptive target. “Independent” requires
contributor/source/lineage grouping and duplicate controls, not merely 500
distinct rows. Keep a realistic naturalistic sample or report its observed
composition separately. If a category-minimum, deliberately stratified test
is used to achieve per-class support, report class-conditional metrics and do
not present its class-balanced aggregate as real-world prevalence-weighted
performance. Use an independently sampled prevalence-oriented set or
defensible external prevalence weights for prevalence claims; do not invent
weights from the test results.

The 100-per-category target is a descriptive floor, not a statistical
guarantee. Estimates remain uncertain, especially within subgroups and when
examples from the same contributor or source are correlated. More examples
may be needed to narrow confidence intervals, support relevant subgroups, or
assess rare errors. For example, observing zero errors among roughly 300
independent examples gives only an approximate rule-of-three 95% upper bound
near 1% for that error rate; clustering can require more. Determine sample
sizes from pre-registered use-specific tolerances and grouping, not after
seeing the outcomes.

Class balance is useful for ensuring category coverage but can distort
realistic language patterns and overall metrics. Preserve naturalistic
examples and their source distribution where feasible; label any
quota-enriched category-minimum or challenge sample explicitly; report
per-class results; and never infer real-world prevalence from a balanced
evaluation sample.

## 9. Readiness criteria

Before any evaluation use, register the detector/interface and version,
analysis plan, sample inclusion/exclusion rules, intended claims, metric
definitions, confidence-interval method, minimum reviewer agreement, and
use-specific acceptance thresholds. No numeric detector-performance threshold
is established by this preparation design; stakeholders must set appropriate
thresholds before test unblinding, not retrofit them to observed results.

### GO only if every check passes

- **Review quality:** Required bilingual reviewer qualifications are
  documented separately; independent first-pass annotations are complete;
  disagreements are adjudicated or excluded; agreement is reported and meets
  a pre-registered threshold.
- **Consent and sourcing:** Evaluation-purpose consent is explicitly
  confirmed for contributed items; public-source terms and intended use are
  verified; provenance is accurate; withdrawn, unclear, or unauthorized
  items are excluded.
- **Privacy:** Human privacy review is complete for every included item;
  direct identifiers and unnecessary sensitive details have been removed;
  access, retention, withdrawal, and deletion procedures are operating.
  Automated checks are treated only as aids.
- **Split integrity:** Exact and near-duplicate review is complete; contributors,
  sources, conversations, templates, and related lineages do not cross splits;
  locked-test labels remain access-controlled and unused for tuning.
- **Language coverage:** All five supported outcomes are represented and
  sufficiently reviewed; `unknown` includes genuine ambiguity and
  non-linguistic/unsupported cases; source, script, transliteration, and
  mixed-language coverage is documented. The locked test meets the
  pre-registered support target, initially at least 100 independent examples
  per category if following the Phase 8.41 recommendation.
- **Untouched test:** Detector version, evaluation interface, analysis,
  thresholds, and acceptance criteria are frozen before unblinding; no
  locked-test example or near-duplicate has been used for development.

### NO-GO if any check fails

Do not score or claim evaluation readiness if consent or license permission is
unverified; privacy review is incomplete; reviewer qualifications,
independence, or agreement are inadequate; unresolved disputes are counted as
gold labels; source or contributor leakage remains; the locked test was
exposed or tuned against; required category/risk coverage is missing; or
acceptance criteria were selected after results were seen. Quarantine or
exclude affected records, document the issue without exposing text, and
correct the process before any future approval.

## 10. Decision for this phase

**NO-GO for dataset use, accuracy claims, model training, or detector
integration. GO only to seek approval for a later, separately authorized
process pilot.** This phase defines a workflow and proposed schema only. No
collection, download, generation, import, CSV creation, detector change, or
evaluation has occurred or is authorized here. The current detector’s separate
experimental helpers also require the evaluated interface to be made explicit
before a future five-outcome evaluation can be interpreted.
