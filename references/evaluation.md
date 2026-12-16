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
Use `met`, `partial`, `gap`, or `unknown`. `met` and `partial` require
at least one relevant confirmed fact. Candidate-specific claims in gaps,
unknowns and recommendation text also need evidence. Use `unknown` when
there is too little evidence to infer a gap. Do not add contingencies as
job requirements unless evidenced in the listing.

Required requirements carry weight 2, preferred requirements weight 1.
Met earns full credit and partial earns half. Gaps and unknowns earn zero.
The score is 1 + 4 × earned / available, rounded to one decimal. Show the
score alongside uncertainty and hard blockers so the user can decide.
Use the CSV pointer to locate the active analysis revision. Re-evaluation
preserves older revisions, approvals and application history. Reconfirm
relevance before reusing a historic material package.
