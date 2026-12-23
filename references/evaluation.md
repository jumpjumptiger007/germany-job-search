# Evidence and scoring

Read the selected job's `description.md` and only confirmed facts from
`profile-show`. Identify hard requirements, preferences, language and
work-authorization wording. Describe gaps and unknowns separately. Quote
job text for each scored requirement and use stable fact IDs for every
candidate claim. Work authorization remains the user's self-report. Flag
hard blockers or missing information in the recommendation even when
the overall score is high. Ask for more text when the posting is vague.

Save the structured assessment with `analyze JOB-0001 INPUT.yaml`. The
command requires plausible descriptive content, validates literal evidence
against the stored description and checks the availability of cited facts.
You must still review whether each quote and fact actually support the
comparison. Use a short recommendation and an uncertainty list. Example:

```yaml
recommendation: Consider applying if the employer accepts the stated language level.
uncertainties:
  - The posting does not specify whether a language certificate is required.
requirements:
  - category: language
    quote: German B2 or equivalent
    priority: required
    outcome: met
    fact_ids: [F-0003]
    reason: Candidate confirmed German B2 as a self-assessment.
```

Categories are `core`, `language`, `work-authorization`, and `other`.
Use `met`, `partial`, `gap`, or `unknown`. `met`, `partial`, and `gap`
require at least one relevant confirmed fact. A confirmed German B1 can
show a gap against a German C1 requirement. An unconfirmed language level
supports `unknown`. Candidate-specific claims in explanations also need
evidence. Do not add requirements that the listing does not state.

Required requirements carry weight 2, preferred requirements weight 1.
Met earns full credit and partial earns half. Gaps and unknowns earn zero.
The score is 1 + 4 × earned / available, rounded to one decimal. Show the
score alongside uncertainty and hard blockers so the user can decide.
Use the CSV pointer to locate the active analysis revision. Re-evaluation
preserves older revisions, approvals and application history. Reconfirm
relevance before reusing a historic material package.

## Automatic scoring after search

For up to three priority jobs in the current shortlist, review the full
requirements and use `analyze JOB-0001 INPUT.yaml --automatic` when the
posting is verified, the job is under consideration, and it has no saved
score. Evaluate every required criterion and include a core requirement.
Each required criterion needs enough confirmed evidence for a conclusion.
Mark unsupported criteria `unknown` and leave the score unset when any
required one is unknown. Uncertain preferences may remain `unknown` and
are visible in the dashboard. Do not reuse a pending fact as evidence or
omit a required criterion to pass scoring. Preview-only searches do not
save analyses. For a requested manual review, run `analyze` without this
flag and explain any evidence gaps alongside the score.
