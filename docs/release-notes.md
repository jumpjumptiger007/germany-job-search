# Germany Job Search v1.1.0

Germany Job Search helps you evaluate job postings in Germany, prepare factual
CVs and cover letters, and keep track of your applications in a private local
workspace.

## Highlights

- Switch the offline dashboard between English and German. Use work queues
  for review, assessment, materials and follow-up. See which roles were added
  in the most recent search.
- Start a profile without a CV. Resume saved preferences and pending facts in
  a new Codex session.
- Automatically save and deduplicate verified shortlisted roles, skip several
  at once, or preview a search without writing to the workspace. Automatic
  scoring requires confirmed evidence for every required criterion.
- See a specific error when RenderCV rejects a contact email.

## Upgrade from v1.0.0

Update the installed Skill and continue using your existing private workspace.
This release uses the same workspace schema and pinned dependency sets as
v1.0.0. See the existing quick start in [English](../README.md),
[Deutsch](../README.de.md) or [简体中文](../README.zh-CN.md).

## Verification

Local validation in Codex CLI on macOS covered new profile setup, restoration,
live discovery, deduplication, skipping and read-only previews using fictional
candidate profiles. Both dependency configurations were tested in
[GitHub Actions](https://github.com/jumpjumptiger007/germany-job-search/actions/workflows/ci.yml).
Live discovery depends on available and authorized browsing. Windows, other
Agent hosts, DOCX import and real ATS products remain unverified.

Released under the existing [MIT licence](../LICENSE). See the
[third-party sources and licences](../THIRD_PARTY.md).
