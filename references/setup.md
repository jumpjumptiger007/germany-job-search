# Agent-assisted setup

When the user asks to install Germany Job Search, use the public repository
and the version they requested. Read the Skill and install its complete
directory using the host's supported Skill location. On Codex use
`.agents/skills/germany-job-search` in the intended project or the user Skill
location documented by Codex. Reuse an existing installation of the requested
version. Check with the user before replacing a different installed version
or changing account-wide settings. If the shell cannot write to a protected
Skill directory, use the host's installer or request its normal installation
approval. Check discovery in a fresh session after the host completes it.

1. Check local file and command access and whether Python 3.12 is available.
   Explain any host permission required before installing software. Installing
   the Skill alone does not grant filesystem access, browsing, or an account.
2. With the user's required authorization, reuse or create a dedicated
   Python 3.12 environment. For project-scoped Codex setup, use
   `.venv-germany-job-search` in the project root so a protected Skill
   directory need only be read at runtime. For a manually managed checkout,
   use its `.venv`. Keep the environment separate from system Python
   and private data. Compare
   installed package versions with `requirements-rendercv.txt` and run
   `pip check`. Install from that file when a pin is missing or differs.
   This is the default setup and includes the RenderCV 2.8 CLI for PDFs.
3. Run `scripts/job_search.py --version` and `capabilities` with that
   environment's Python. Validate the package and check discovery using the
   host's Skill list or a fresh session. Report which capabilities actually
   work. Invite the user to choose `$germany-job-search` and say “Help me get
   started,” or to name a job and region directly. Use the same environment
   for subsequent commands from the installed Skill. Preserve existing
   workspaces. Setup itself does not create one.

When only core dependencies are possible, install `requirements.txt` and
explain the editable-source workflow. If Python or command access is absent,
offer interview-style profile guidance and editable draft text. If Skill
installation is unsupported, explain how to open the instructions in a
compatible host. Use the [workspace fallbacks](workspace.md) for missing
browsing or document access.

## Manual Codex setup

Use the repository root as the installed Skill directory. Run this from
your chosen checkout of the desired version:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-rendercv.txt
.venv/bin/python -m pip check
.venv/bin/python scripts/job_search.py capabilities
mkdir -p ~/.agents/skills
ln -s "$PWD" ~/.agents/skills/germany-job-search
```

If the link already exists, inspect its target before changing it. For
project scope, use that project's `.agents/skills` directory. Open a new
Codex session and select `$germany-job-search`. Use `requirements.txt`
and `--source-only` for the core-only fallback. See [local
commands](workspace.md), [profile schema](profile.md), and
[application materials](materials.md) for implementation details.

## Troubleshooting

- **Skill missing in Codex.** Check that the host can read the complete Skill
  directory, including `SKILL.md`. For a project-scoped installation, open a fresh
  session in that project and check the Skill list.
- **Local commands fail.** Check that the Agent has local file and command access.
  Run `python -m pip check` and `python scripts/job_search.py capabilities` from
  the installed Skill directory with the Python 3.12 environment used for setup.
- **PDF generation unavailable.** Check the pinned RenderCV CLI in that
  environment. If the host can install only the core dependencies, use the
  editable-source workflow.
- **Browsing or document reading unavailable.** Use the [workspace
  fallbacks](workspace.md) for pasted job descriptions or text excerpts from a CV.
