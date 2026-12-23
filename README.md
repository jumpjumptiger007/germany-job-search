# Germany Job Search

Find jobs in Germany, assess the fit against your confirmed experience, and prepare German or English applications in a private local workspace.

**English** | [Deutsch](README.de.md) | [简体中文](README.zh-CN.md)

[Licence: MIT](LICENSE) [Version: 1.1.0](docs/release-notes.md) [![CI: main](https://github.com/jumpjumptiger007/germany-job-search/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/jumpjumptiger007/germany-job-search/actions/workflows/ci.yml)

- Use an existing CV as private profile context or build a profile through a conversation.
- Record job links, spot duplicates, and see which requirements your experience supports.
- Draft a CV and cover letter, review the PDFs, and track applications in an offline dashboard.

## Quick start

1. **Install the Skill.** Send this to your Agent and approve local setup when prompted. When it confirms that the Skill is available, open a fresh Codex session. For a project installation, use the same project.

   > Install Germany Job Search from https://github.com/jumpjumptiger007/germany-job-search. Follow its Agent-assisted setup guide, set up PDF generation if supported, and check that the Skill and local tools work. Keep any existing private workspace.

2. **Create your profile.** A CV is optional. Send the message below and answer with a target role or location. Add experience in the conversation or review information from an existing CV in groups.

   > $germany-job-search Help me get started with a job search in Germany. I don’t have a CV.

   In a new session, select the Skill and say “Continue my profile.” If the workspace is in a custom folder, tell the Agent which one to use. It will show what is saved, what still needs confirmation and what to do next.

3. **Start your job search.** Say “I’m looking for full-time, hybrid data analyst roles in Munich. Find suitable postings.” In an existing private workspace, the Skill automatically saves verified open roles from the shortlist, deduplicates them and refreshes the dashboard. Without a workspace, it shows the shortlist and offers to set one up. If browsing is unavailable, paste the job link and description.

## Your job dashboard

Review the new roles in the dashboard and tell your Agent “Skip the second and fourth roles from the last shortlist” to update several at once. Skipped roles stay in your history and keep their status if rediscovered. For a read-only search, say “Just show me the results.” It leaves your records and dashboard untouched.

Search the dashboard by role or location, filter to new jobs or by application status, and open analyses and application materials. This screenshot shows a fictional workspace.

Use the work queues to see which jobs need a review, assessment, materials, an application or follow-up. Switch between English and German using **Language**. Priority roles receive an automatic match score when confirmed facts cover all required criteria. The dashboard distinguishes identified gaps from insufficient evidence and keeps the latest search additions visible when you refresh it.

![Offline job dashboard with two fictional roles, match scores and status filters](docs/images/dashboard.webp)

## CV previews

Three A4 styles in German or English, rendered here with fictional details.

| Classic | Engineering Resumes | Engineering Classic |
| --- | --- | --- |
| [![Classic preview](docs/images/classic.webp)](docs/images/classic.webp) | [![Engineering Resumes preview](docs/images/engineeringresumes.webp)](docs/images/engineeringresumes.webp) | [![Engineering Classic preview](docs/images/engineeringclassic.webp)](docs/images/engineeringclassic.webp) |

## What to ask

- “Compare this posting with my confirmed experience and show me the gaps.”
- “Draft a German CV and cover letter for the Munich role. Show me both PDFs for review.”
- “I approve the CV and cover letter you just showed me.”
- “I submitted the application today. Record it and update my dashboard.”

## Requirements and limits

Installation, profile setup and the first search were tested with Codex CLI on macOS. The Agent needs local file and command access. Browsing and document reading depend on the host. PDF generation uses RenderCV CLI. The separate RenderCV Skill is optional for advanced layout work. Windows, other Agent hosts, DOCX import and real ATS products remain unverified.

## Privacy and control

Profile data and applications stay in a private workspace outside Git. Only confirmed facts go into application materials. You review the PDFs and submit applications yourself. Your host may send prompts and document content to its model provider.

## Technical guides and contributions

See [manual installation](references/setup.md#manual-codex-setup), [setup troubleshooting](references/setup.md#troubleshooting), [workspace and tools](references/workspace.md), [advanced CV customization](references/materials.md), [validation](docs/validation.md), and [release notes](docs/release-notes.md).

Thanks to RenderCV, Typst, Career Ops and the Agent Skills community. See [third-party sources and licences](THIRD_PARTY.md), [contributing](CONTRIBUTING.md) and the [MIT licence](LICENSE).
