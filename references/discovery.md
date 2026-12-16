# German job discovery

Checked 2026-12-16. Search preferences guide discovery. Use German and English
variants of the title, relevant Bundesland/cities and agreed radius, then
filters such as `Vollzeit`, `Teilzeit`, `unbefristet`, `Homeoffice` and
the stated application language. Verify what remote or hybrid means for the
actual work location. Avoid search queries with names, contact information,
documents or work authorization details.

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
and the available job description. Save description text as plain Markdown
source. Open the employer page or public ATS listing when permitted and
check role/location identity, requisition ID if visible, and whether the
posting is open. Search snippets and aggregators alone support
`unverified`. A checked original accessible listing supports
`listing-verified`. A confirmed employer/ATS listing can be
`employer-verified`. Use `closed` for explicit closure. Unknown dates,
links and status details remain `Unknown`.

Ingest via `job-add`. Known exact canonical original URLs return the existing
ID and leave its state intact. Company/title overlap or a shared application
URL indicates a possible duplicate. Review the source and requisition before
recommending a disposition. Keep historical IDs.

## Without browsing

Ask the user for the company, role and original description or an excerpt.
If they only have a link, save a pending lead with unknown descriptors and
ask for the text. Do not claim to have checked the listing. Use `job-enrich`
to fill missing URLs, company, role, location, posting date or description
when available. Delay scoring and tailored drafting until there is enough
job text for evidence.
