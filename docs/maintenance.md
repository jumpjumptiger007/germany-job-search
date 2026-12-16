# Maintenance

Before changing pins or preparing a release, run
`python scripts/check_upstream.py`. It only requests public GitHub release
and commit metadata. Compare the output with
[THIRD_PARTY.md](../THIRD_PARTY.md). Update audit dates only after reviewing
upstream release notes, licence and permission changes.

- **RenderCV** — Check stable release, supported Python, CLI options, design
  and locale fields, bundled themes and fonts. Review the official Skill
  independently because it follows its own commit history. If updating,
  rebuild the pinned render environment in a fresh Python 3.12 venv,
  check package metadata and dependencies, then run all six CV render cases
  and both letter languages. Inspect text extraction and page images.
- **Career Ops** — Review the stable release, licence and workflow changes
  relevant to evidence-based evaluation. The Skill only refers to this
  upstream. Treat provider routes and any data-sharing changes independently.
- **Agent Skills** — Read the format and supported host installation docs.
  Run the frontmatter validator and locally check skill discovery in Codex.
- **Sources** — Check links, documented endpoints, restrictions and terms
  before enabling any new discovery code. Keep access-limited sources in the
  human/pasted route. Use fixture-only CI.
- **Release** — Run the complete test suite from a clean checkout, build a
  fictional demo outside Git, audit staged files and Git metadata, and record
  unverified checks. Share a local candidate with the maintainer for approval.

Recreate `requirements-rendercv.txt` only after a deliberate update. Install
`rendercv[full]` at the chosen stable version and the pinned PyYAML package
in that clean environment, check `pip check`, then record all installed
runtime packages with `python -m pip freeze`. Do not include tooling packages
or private index URLs. Verify a fresh install from that lock.
