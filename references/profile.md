# Profile onboarding

1. Ask for the name to display, one recent role, qualification or project,
   and one target role or region. Offer city-level location and a professional
   email or phone as optional contact choices. A confirmed name permits an
   initial CV. One confirmed professional fact is a better minimum for evaluation.
2. Collect one group at a time as needed. Education, work, projects, skills,
   languages, certificates, and self-reported permission to work in Germany
   can be added later. Keep role, location, work model, language and industry
   preferences in `preferences.yaml`. Ask the user whether to preserve a
   supplied preference rather than deriving a professional fact from it.
3. Save proposals with `profile-propose INPUT.yaml` and show assigned fact IDs
   for confirmation. A user statement and an extracted document entry both
   start pending. Use `profile-review confirm F-0001 … --confirmed` only for
   the IDs explicitly confirmed. Use `reject` or `retire` when requested.
4. Resume with `profile-show` and `preferences-show`. Pending facts remain
   available. Correct a confirmed fact through a new proposal with
   `replaces: F-0001`. Confirmation activates the new ID and supersedes the
   old one. Recheck analyses and drafts that rely on corrected facts.

Use host-native document understanding for a supplied CV, certificate,
Arbeitszeugnis or portfolio. Request pasted excerpts if the host cannot read
the format. Keep each proposal's provenance to a document label and page or
section when known, or use `User statement`. A document is supporting
evidence. Present the extracted wording, dates, CEFR level and ambiguities for
the user's review. Do not copy imported originals unless the user asks.
Working authorization is a self-report. Avoid interpreting identity,
citizenship or residence as legal authorization. Ask for the user's wording
and avoid passport or ID copies.

## Proposal schema

Use a YAML list of `kind`, `data`, `source`, and optional `replaces` and `translations`.
Dates are quoted `YYYY`, `YYYY-MM` or `YYYY-MM-DD`. `end: present` is
supported if confirmed. Preserve partial dates. Each fact's data is a small
mapping. Use single-line values, and split achievements into separate
`highlights`. Keep source values concise.

| Kind | Required data | Optional data |
| --- | --- | --- |
| name, email, phone, location, summary, skill, authorization | `value` | — |
| experience | `employer`, `position` | `location`, `start`, `end`, `highlights` list |
| education | `institution`, `credential` | `location`, `start`, `end`, `highlights` list |
| project | `name` | `start`, `end`, `highlights` list |
| language | `name`, `level` | `basis` such as self-assessed or certified |
| certificate | `name` | `issuer`, `date` |

Optional `translations` holds `de` or `en` variants of the same fact.
Show the variants with the original during confirmation. Translate only
wording that preserves the user's meaning. Keep dates, employer and
institution identity unchanged. Supported keys are equivalent position,
location or qualification wording, skill and summary text, language labels
and basis, and matching work, education or project highlights.

Languages accept A1–C2, `native`, or `Unknown`. Keep a user's ungraded
description in the basis for review and omit a guessed level from the CV.
See [Europass CEFR grids](https://europass.europa.eu/en/common-european-framework-reference-language-skills).

Preferences use `schema_version: 1` and optional lists of strings for
`roles`, `locations`, `work_models`, `employment_types`,
`application_languages`, `industries`, `exclusions`, and `notes`.
`preferences-set` replaces that preferences file, so merge existing
choices in the proposed input before saving. See [fictional examples](../examples).
