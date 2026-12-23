# Germany Job Search

Find jobs in Germany, assess the fit against your confirmed experience, and prepare German or English applications in a private local workspace.

**English** | [Deutsch](README.de.md) | [简体中文](README.zh-CN.md)

[Licence: MIT](LICENSE) [Version: 1.0.0](docs/release-notes.md) [![CI: main](https://github.com/jumpjumptiger007/germany-job-search/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/jumpjumptiger007/germany-job-search/actions/workflows/ci.yml)

- Use an existing CV as private profile context or build a profile through a conversation.
- Record job links, spot duplicates, and see which requirements your experience supports.
- Draft a CV and cover letter, review the PDFs, and track applications in an offline dashboard.

## Quick start

1. **Install the Skill.** Send your Agent this message and approve local setup when prompted.

   > Install Germany Job Search from https://github.com/jumpjumptiger007/germany-job-search. Follow its Agent-assisted setup guide, set up PDF generation if supported, and check that the Skill and local tools work. Keep any existing private workspace.

2. **Create your profile.** Select `$germany-job-search` in Codex and say “Help me get started.” Give a target role or location to begin. You can share an existing CV, review the extracted facts in groups, and continue later.
3. **Start your job search.** Say “I’m looking for full-time, hybrid data analyst roles in Munich. Help me find and compare suitable postings.” If browsing is unavailable, paste a job link and the description.

## Your job dashboard

In an existing private workspace, the Skill saves verified shortlisted roles, checks for duplicates, and refreshes the dashboard after each search. Say “just show me” to preview results without saving. Search the dashboard by role or location, filter to new jobs or by application status, and open analyses and application materials. This screenshot shows a fictional workspace.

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

Codex on macOS is the tested interactive host. The Agent needs local file and command access to use the tools. Setup uses Python 3.12 and installs the pinned RenderCV CLI for PDFs. The separate RenderCV Skill is optional for advanced layout work. Host support for browsing and document reading varies. Windows, other Agent hosts, DOCX import and real ATS products remain unverified.

## Privacy and control

Profile data and applications stay in a private workspace outside Git. Only confirmed facts go into application materials. You review the PDFs and submit applications yourself. Your host may send prompts and document content to its model provider.

## Technical guides and contributions

See [manual installation](references/setup.md), [workspace and tools](references/workspace.md), [advanced CV customization](references/materials.md), [validation](docs/validation.md), and [release notes](docs/release-notes.md).

Thanks to RenderCV, Typst, Career Ops and the Agent Skills community. See [third-party sources and licences](THIRD_PARTY.md), [contributing](CONTRIBUTING.md) and the [MIT licence](LICENSE).
