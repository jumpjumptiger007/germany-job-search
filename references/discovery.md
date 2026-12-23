# German job discovery

Checked 2026-12-16. Search preferences guide discovery. Use German and English
variants of the title, relevant Bundesland/cities and agreed radius, then
filters such as `Vollzeit`, `Teilzeit`, `unbefristet`, `Homeoffice` and
the stated application language. Verify what remote or hybrid means for the
actual work location. Avoid search queries with names, contact information,
documents or work authorization details.

## Search and shortlist

1. Read the user's target and preferences. Separate hard constraints from
   preferences and unknowns. Ask for the missing constraint only if it would
   substantially change the search. If the user asks for an exploratory
   search without naming an area, use Germany-wide discovery and say so.
   The location of a past employer is evidence of neither a relocation
   preference nor current work authorization.
2. Build two or three distinct role families with the user’s goal in mind.
   Search separate German and English title variants and use a specialty
   term when useful. For example, search `Elektromobilität Ladeinfrastruktur
   Projektleiter` separately from `EV charging implementation manager`.
   Pending CV entries may suggest broad occupational vocabulary for discovery.
   They cannot support a fit claim, minimum qualification, or an application.
   Send only generic roles, skills and geographic filters in search queries.
   Keep names, contact details, past employers, personal identifiers and
   resume text local.
3. Search more than one suitable source where the host permits. Prefer the
   employer and its ATS for verification, and use official job platforms and
   boards to discover additional leads. Search a neighboring title family
   before relaxing a preference. Preserve the user's hard constraints.
4. Open each promising posting. Compare locale mirrors, syndications and ATS
   pages by employer and requisition ID where available. Keep one shortlist
   entry for the same requisition, favoring the canonical employer link.
   Check the role, location, work model and whether an application path is
   still available. Keep unverified leads separate from checked postings and
   exclude closed listings from the active shortlist.
5. In an existing private workspace, deduplicate and record the verified open
   roles that make the shortlist by default. Exclude roles known to violate a
   hard constraint. Flag material unknowns. Keep unverified leads in chat unless
   the user requests saving them. For a preview-only request, skip all workspace
   writes, including the dashboard. Without a usable workspace, say the shortlist
   is unsaved and offer to create a private workspace and save it.
6. Rank the shortlist by the user's hard constraints and verified relevance.
   For up to three priority jobs still under consideration without a score,
   follow [automatic scoring](evaluation.md#automatic-scoring-after-search).
   Defer scoring if the full requirements or relevant confirmed facts are
   missing. Explain the missing evidence and continue the search summary.
7. After recording jobs and any scores, refresh `dashboard` once. Pass
   `--new-jobs` with only the IDs created during this search, or pass
   `--new-jobs` without IDs if the search added none. An ordinary dashboard
   refresh preserves the latest search selection. Present the strongest
   results with direct links, location, relevance, work model, and the main
   gap or uncertainty. Report added and already-tracked counts from actual
   tool results, mention unsaved results, and link to the dashboard. Offer a batch
   follow-up such as “skip the second and fourth roles.” Resolve selections against
   the last displayed list or the named roles. Ask only when the selection is
   ambiguous. Use the existing `job-status ... SKIPPED --confirmed` transition
   for each clearly requested, eligible job. Keep its record and status on later
   discovery. Report any ineligible transitions and refresh the dashboard once
   after successful changes.

| Source | Access and handling |
| --- | --- |
| [BA Jobsuche](https://www.arbeitsagentur.de/jobsuche/) | Public official search UI. A [community-documented endpoint](https://jobsuche.api.bund.dev/) is not evidence of an authorized public API contract. |
| [Make it in Germany](https://www.make-it-in-germany.com/en/working-in-germany/job-listings) | Public listing portal for international professionals. Cross-check employer details and posting dates in the underlying listing. |
| [EURES](https://eures.europa.eu/index_en) | Public European search portal. Use the listing and agency source. The institutional data exchange is separate from personal job discovery. |
| [Stepstone](https://www.stepstone.de/) | Public search entry. User may need to open a listing or paste text. No authorized candidate search integration established for this project. |
| [Indeed Germany](https://de.indeed.com/) | Public search entry. Account features and access challenges can limit details. See [site terms](https://www.indeed.com/legal) and [partner API terms](https://docs.indeed.com/legal-terms/developer-agreement-third-party). |
| [LinkedIn Jobs](https://www.linkedin.com/jobs/) | Some results are visible without an account. Respect [LinkedIn terms](https://www.linkedin.com/legal/l/service-terms) and use links or descriptions supplied by the user when access is restricted. |
| [XING](https://www.xing.com/jobs) | Jobs URL may redirect to the main site. Use the user-facing search or pasted details according to [XING terms](https://www.xing.com/terms). |
| Employer careers pages | Prefer original roles and confirmed application links. [Greenhouse](https://docs.greenhouse.io/job-board.html), [Lever](https://github.com/lever/postings-api) and [Workable](https://help.workable.com/hc/en-us/articles/115012771647-Using-the-Workable-API-to-create-a-careers-page) document some employer-specific public board endpoints. Check each board's permissions before automated retrieval. |
| Specialist boards | Choose relevant industry sources such as [academics](https://www.academics.de/) for research. Seek the employer record and respect access rules. |
| User links and text | Accept any permitted description supplied by the user, including partial data for later enrichment. |

A platform's availability can vary by session, region and listing. Respect
logins, CAPTCHA, rate limits and platform terms. Switch to an accessible source
or use the pasted original when an access restriction is encountered. The
local tools make no outbound requests. The optional `scripts/arbeitnow_import.py
INPUT.json` normalizes already-local, lawfully obtained responses into candidate
records for review. Review the [provider terms](https://www.arbeitnow.com/terms)
before obtaining data. The importer does not fetch, page, or write jobs.
Arbeitnow timestamps are converted from reported creation epoch in UTC and
should be verified before treating them as employer posting dates.

## Record a result

Capture company, role, location, source, original source URL, official
application URL, posting and discovery dates, verification classification
and the available job description. Save the original wording or available
excerpts as plain Markdown source. Keep translated or inferred summaries in
the notes. Open the employer page or public ATS listing when permitted and
check role/location identity, requisition ID if visible, and whether the
posting is open. Search snippets and aggregators alone support
`unverified`. A checked original accessible listing supports
`listing-verified`. A confirmed employer/ATS listing can be
`employer-verified`. Use `closed` for explicit closure. Unknown dates,
links and status details remain `Unknown`.

Check `job-list` before recording a batch. Compare original and application
URLs, employer, title, and requisition ID with existing records. Reuse an
existing ID when the posting is the same. Keep distinct requisitions and flag
uncertain identities for review. Ingest new postings with `job-add`; an exact
canonical original URL returns the existing ID without changing its state.
Use the returned result to distinguish added jobs from existing records.

For new rows, use `--notes` for a concise reason the role was shortlisted,
the main requirement or open question, and the verification date. Base these
notes on the posting, search preferences and confirmed facts, and cite confirmed
fact IDs for personal claims. Keep draft CV content and unnecessary personal
details out of the notes. Preserve discovery notes when recording later status
changes. Keep historical IDs and application states.

## Without browsing

Ask the user for the company, role and original description or an excerpt.
If they only have a link, ask for the text. If they ask to track an unchecked
link, save a pending lead with unknown descriptors. State the verification
limit. Use `job-enrich`
to fill missing URLs, company, role, location, posting date or description
when available. Delay scoring and tailored drafting until there is enough
job text for evidence.
