# Language Evaluation Reviewer Workflow

**Status: Proposed workflow. Two reviewers have explicitly agreed to participate and self-report understanding Telugu script, Romanized Telugu, Telugu-English mixed messages, and English. Their competencies are not independently verified; formal appointments, conflict declarations, adjudication, and replacement arrangements remain pending.**

This workflow is for language-evidence annotation only. It does not assess
scam classification, message intent, or safety. Follow it only after the
project owner has approved the consent, storage, privacy, and collection
process.

## Required labels

Each reviewer independently selects exactly one label when evidence is
sufficient:

- `english`: informative English, without meaningful Telugu.
- `te`: informative Telugu primarily written in Telugu script; incidental
  English does not by itself make the sample mixed.
- `romanized_te`: Telugu expressed in Latin letters, without a meaningful
  English contribution.
- `te_en`: Telugu and English both contribute meaningfully, whether Telugu is
  written in Telugu script or Latin letters.
- `unknown`: genuine ambiguity, insufficient or too-short language evidence,
  unsupported language/script, or non-linguistic-only content.

`unknown` describes the sample, not reviewer disagreement. Mark a disagreement
as disputed; do not turn it into `unknown`. A URL, name, isolated common word,
script alone, or apparent message intent is not enough to determine a label.
Do not guess, translate, or transliterate. Preserve the wording as submitted
after privacy review.

## Reviewer qualification and conflicts

Two independent reviewers must annotate every sample. Before assignment,
record that each reviewer can apply the frozen rubric, distinguish Telugu
script and Romanized Telugu, and assess meaningful code-switching. At least
one reviewer for each sample must be competent in both Telugu and English.
Prefer two Telugu-English competent reviewers; if either reviewer cannot
assess a particular language/script distinction, pause that review and assign
another qualified reviewer so two valid independent decisions are obtained.
No reviewer is presumed available by this document.

Before assignment, each reviewer must disclose a relevant conflict, including
having contributed or authored the sample, a close connection to its source,
or responsibility for tuning the detector against it. The data steward must
recuse and replace a conflicted reviewer and record only a non-identifying
conflict/recusal status in the audit trail.

## Independent annotation and adjudication

1. A data steward assigns a random sample ID and confirms that the item has
   passed consent and human privacy checks before reviewers see it.
2. Give both reviewers the same sanitized text and neutral sample ID. Do not
   show the other reviewer’s label or notes, source identity, contributor
   identity, detector predictions, detector explanations, or test results.
   Record each first-pass label separately and lock both submissions before
   comparison.
3. If both reviewers agree, record agreement and set the proposed gold label
   to their common label. Agreement does not waive consent, privacy, source,
   or split checks.
4. If labels differ, set the review status to disputed and keep both original
   labels. A third qualified reviewer may adjudicate after both first-pass
   labels are locked. The adjudicator may see the two labels and concise
   non-identifying rationales, but not detector predictions or test results.
5. Record the adjudicated label and a short reason code without copying
   private context. If the evidence remains unresolved, keep the item
   disputed/unresolved and exclude it from scored evaluation. Do not relabel
   unresolved disagreement as gold `unknown`.
6. If the sample itself is genuinely ambiguous or insufficient after
   qualified review, `unknown` is an appropriate gold label. If either
   reviewer lacks competence for the item, pause and obtain qualified review
   rather than guessing.

## Blinding and locked-test protections

- Reviewers must not see detector predictions, prior evaluation outcomes, or
  test metrics while annotating.
- Keep locked-test labels and adjudication records in access-controlled
  storage managed by a project-owner-approved custodian who is not tuning the
  detector. Do not expose test outcomes during development.
- Freeze the detector/interface version, analysis plan, and acceptance
  criteria before unblinding. No reviewer or developer may use locked-test
  labels to tune rules, vocabulary, thresholds, or reporting choices. Any
  test item used for tuning becomes development data and cannot remain in the
  locked test set.
- Where practical, keep the split assignment hidden from annotators. The
  custodian must ensure that their annotation and adjudication records do
  not disclose locked labels to detector developers.

## Audit trail and data minimization

Keep a restricted audit trail with random sample ID, pseudonymous reviewer
codes, reviewer qualification check status, conflict/recusal status,
independent labels, submission order/time, agreement status, adjudication
status and reason code, and final review status. Store actual reviewer
identities and any qualification evidence separately with restricted access
only if required by the approved process.

Do not include reviewer names, personal contact details, contributor identity,
unredacted source material, or unnecessary free-text rationale in the sample
CSV or audit log. Never log raw message text in routine status reports. Human
privacy review is required; automated privacy checks do not prove
anonymization.

## Grouping and split handling

Use opaque, non-identifying group IDs. Keep all samples from a contributor,
conversation, source lineage, template/prompt, or exact/near-duplicate family
in a single split. Check exact duplicates and conduct privacy-protective
near-duplicate review before and across split assignment. Do not send sample
text to unapproved external similarity services.

Use only the approved split values `development`, `locked_test`, and
`challenge`. Keep challenge-set results separate from prevalence-oriented
results. A synthetic sample must be marked synthetic and kept out of
real-world evaluation metrics. If lineage cannot be grouped safely, exclude
the item from the locked test set.
