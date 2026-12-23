# German application materials

Check the posting's application language and required documents. Use reverse
chronological work and education, short role-specific evidence, CEFR language
levels with self-assessment distinguished from tests, and relevant professional
skills and certifications. Use the original institution, degree and company
names when translation would change their meaning. Discuss a photo only when
the user requests it or the posting makes it relevant. Omit photos by default,
and omit birth date, marital status, and unnecessary identity details.

German practice checked 2026-12-16 with
[Make it in Germany](https://www.make-it-in-germany.com/en/working-in-germany/job-search-application/application),
[Europass](https://europass.europa.eu/en/create-europass-cv) and the
[Bundesagentur für Arbeit](https://web.arbeitsagentur.de/bildung/bewerbung/lebenslauf).
Employer requests govern documents, wording and delivery channel.

## Check coverage before drafting

Read `cv-coverage` before generating a standalone or tailored CV. The
command reports confirmed inventory, what the selection uses, and what
remains pending by section. For a tailored draft, pass the intended
`--facts` and use the validated analysis to prioritize relevant experience
and achievements. For a master CV, keep the full confirmed timeline and
relevant skills and languages. Never pad a short profile with unverified text.

If pending entries would materially change the draft, summarize the missing
sections and offer one grouped review of the relevant pending facts. If
the user wants a rendering test or a draft now, say what will be omitted
and describe the draft as limited. An uploaded CV is profile evidence.
Its import alone does not request or approve an application document.

## RenderCV workflow

Use the pinned [RenderCV 2.8 CLI](https://github.com/rendercv/rendercv/releases/tag/v2.8)
from the [setup environment](setup.md) for PDF generation. The three
tested themes are available directly through Germany Job Search.

The repository provides original A4 presets for `classic`,
`engineeringresumes` and `engineeringclassic`, in German and English.
Use `draft --language de --theme classic` for a master CV from confirmed
facts or add `--job-id JOB-0001 --facts F-0001 F-0002 …` for a tailored CV.
Choose the relevant confirmed facts. Include the confirmed name and at most
one value per contact field. The CLI keeps factual wording and dates
grounded in the confirmed source. For bilingual versions, add user-confirmed
wording as [translations](profile.md). Both language variants share a fact ID
and use the same confirmed dates.

If RenderCV rejects a selected email, explain the affected field without
printing the address. Ask the user to confirm a corrected address or choose
a draft without email. Leave the existing profile fact as recorded until the
user confirms a correction. Regenerate using the approved fact selection.
Do not use source-document formatting or arbitrary Typst markup as input.
With explicit user consent, opt in to a local JPEG/PNG previously put in
`profile/documents` via `--photo basename.png`. Check the image crop in PDF.

For a cover letter or Anschreiben, add `--letter PLAN.yaml` to a tailored
draft. Supply `salutation` and a list of `paragraphs`, each with `text`
and `fact_ids`. Link every professional claim to confirmed facts. Pure
motivation paragraphs may use an empty list. Explain the specific motivation
from the user's input and keep promises, salary and availability grounded.
The CLI renders the CV via RenderCV and the letter via a small local Typst
template. It saves the editable CV YAML, letter text JSON and Typst layout,
PDFs, fact IDs, and a checklist. The checklist stays editable Markdown.

If RenderCV is unavailable, `--source-only` creates editable drafts for
later render with the pinned environment. If commands are unavailable,
provide draft text and a source file when possible. A source-only package
is not eligible for CLI approval. Restore the renderer and regenerate the
draft, then review the new PDF. Manual PDF exports remain a user workflow.

Inspect PDFs for extractable text, reading order, sensible page breaks and
A4 dimensions. ATS behavior varies by system. Show the files and obtain
explicit approval for the specific version. Use
`approve DRAFT_ID MANIFEST_SHA256 --job-id JOB-0001 --confirmed` for a reviewed
rendered package. Omit the job option for a master CV. This creates a versioned
final copy, verifies the draft files against the review manifest, and keeps
application status separate. Changes need a new draft and review. The user
selects and uploads the final documents. Present file links in the review
request and resolve the selected draft ID and manifest hash internally.

## Advanced template customization

The [optional RenderCV AI Agent Skill](https://docs.rendercv.com/user_guide/how_to/use_the_ai_agent_skill/)
provides advanced layout and schema guidance. Install it through the host
only when the user wants it. Keep the factual and review rules in force.
Consult the official [design](https://docs.rendercv.com/user_guide/yaml_input_structure/design/),
[locale](https://docs.rendercv.com/user_guide/yaml_input_structure/locale/)
and [CLI](https://docs.rendercv.com/user_guide/cli_reference/) documentation
for layout customization.
