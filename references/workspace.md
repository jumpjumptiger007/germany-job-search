# Workspace and local tools

Use `python3.12` to create a virtual environment. Install
`requirements.txt` for the core, or `requirements-rendercv.txt` for PDF
generation. They are alternatives. Run commands with that environment's
Python and the installed Skill's `scripts/job_search.py`. In the examples
below, `js` denotes this complete command with `--workspace PATH` before
the subcommand. Use the capability output to check the pinned RenderCV
executable in the same environment.

| Missing capability | Fallback |
| --- | --- |
| Local file reads/writes | Provide text guidance and structured proposals in chat. Ask for the minimum relevant excerpt. Resume from files once access returns. |
| Command execution | Use read access to review existing files, or prepare a proposal for a command-capable host. Avoid manual writes to jobs.csv because the lock and validators cannot run. |
| Web search/browsing | Use the pasted job description, employer links and user-reported context. Keep verification and unknowns explicit. |
| PDF/DOCX understanding | Ask for text excerpts or a user-exported text version. Confirm facts in the ordinary review flow. |
| RenderCV CLI | Produce editable sources with `--source-only`. Review PDF generation in a pinned environment later. |
| Official RenderCV Skill | Use the tested local presets and the linked official CLI/schema references. |

After initialization, [WORKSPACE.md](../templates/WORKSPACE.md) describes the
private tree. Keep that folder outside Git and on a local filesystem. An
individual CLI writes while holding an exclusive lock. This does not lock an
open spreadsheet or a remote copy. The files are portable through snapshots.

## Daily commands

- `js init`, `js validate`, `js job-list --query München --status REVIEWING`
- `js job-add --company COMPANY --position TITLE --source SOURCE --original-url URL --description INPUT.md`
- `js job-enrich JOB-0001 --description INPUT.md --verification employer-verified`
- `js job-show JOB-0001`, `js normalize-url URL`
- `js job-status JOB-0001 APPLIED --confirmed --application-date YYYY-MM-DD`
- `js dashboard` writes `reports/dashboard.html` from the CSV and its active
  analyses. It lists evidenced gaps and insufficient evidence separately.
  Its next-step hints are read-only and use the current application stage,
  source text, analysis and verified material packages.
  Use `--new-jobs JOB-0001 JOB-0002` to record the latest search additions
  in `reports/recent-search.json`. Pass `--new-jobs` with no IDs for a search
  that added nothing. A plain refresh preserves that selection.
- To show the tracker directly in a Codex conversation, run `js dashboard --inline`.
  Use the returned `inline_dashboard` fragment with the host's visualization
  support. Copy it with an `.html` name to the conversation's writable
  visualization directory if the host requires it. For a webpage preview,
  open the generated `browser_preview` link. Both condensed views exclude
  private notes and local file links. The `dashboard` output is the full
  standalone browser report. Use generated reports for links and previews.
- `js backup` then `js restore SNAPSHOT --to NEW_PATH`. Close other tools
  that write to the snapshot before restoring. View and validate the restored
  directory, then regenerate its dashboard and switch to it when ready.

A URL must use HTTP(S) without credentials. Identity normalization removes
the standard tracking fields and ordinary fragment anchors, preserves the
query order and other query parameters, and retains hash routes starting
with `/`, `!` or `?`. The CSV keeps the recorded original URL. Jobs with
ambiguous identity remain separate. Use the employer's actual posting URL
rather than the domain homepage.

## CSV state and editing

The CSV has fixed ordered schema 1 columns. Read it as UTF-8 through a CSV
reader or import it into Excel with text columns to preserve dates and IDs.
CSV serialization quotes separators, line breaks and quotes. For formula
protection, generated values whose leading non-space character can trigger
a spreadsheet formula are prefixed with a single apostrophe. An original
leading apostrophe is doubled. This encoding is reversible in the CLI.
Some spreadsheet programs rewrite CSV or remove apostrophes during export.
Keep a backup, close the spreadsheet, and validate before resuming.
Avoid spreadsheet edits to IDs, indexed analysis files, or their scores.

`DISCOVERED`, `REVIEWING`, `SKIPPED`, `READY`, and `CLOSED` describe
pre-submission stages. `APPLIED`, `INTERVIEW`, `OFFER`, `ACCEPTED`,
`REJECTED` and `WITHDRAWN` track actual applications. The CLI validates
allowed transitions and preserves the confirmed submission date. For a
historic application, record `APPLIED` with its real date before later
stages. Unknown dates stay unknown at discovery. The application date is
required before a submitted stage. Reporting and drafts have no application
side effects.

**Recovery.** Index writes replace an fsynced temporary CSV in the same
directory. Jobs and analysis revisions publish content before the index
commit. A crash can leave unattached files, with no dangling committed row.
`validate` reports unindexed Job IDs. The audit log is supplementary and a
failed append can leave a gap. Backups exclude reports, lock files and
prior snapshots. Restore verifies snapshot checksums and copies to a new directory, preserving
the original workspace.
