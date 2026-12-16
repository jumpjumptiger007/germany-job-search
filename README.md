# Germany Job Search

An open-source, file-first Agent Skill for job discovery, application management, and factual resume generation in Germany.

Give the Skill to an agent that can work with local files. It can help you build a
confirmed profile, compare German job postings with your experience, prepare a
Lebenslauf or English CV, and keep an application history in a CSV that you own.

## Install in Codex

1. Give your agent the GitHub link to this repository or the path to your local
   checkout. Ask it to install the `germany-job-search` Skill using the host's
   supported skill location. Until the repository is published, use a local checkout.
2. In Codex, install the **whole skill directory**. From the repository, this shell
   example makes it available for your user account. You can also install it only
   for a project by using that project's `.agents/skills` directory.

   ```sh
   mkdir -p ~/.agents/skills
   ln -s "$PWD" ~/.agents/skills/germany-job-search
   ```

3. Open a new Codex chat, select the Skill using `$germany-job-search`, and send
   your first request. Codex recognizes the Skill's routing instructions. Its
   ability to run commands, read documents and use the web depends on the chat
   environment. [Codex Skill discovery](https://learn.chatgpt.com/docs/build-skills)

We tested local discovery in Codex on macOS with a project-scoped symlink.
The repository follows the Agent Skills specification. Other hosts and
Windows have not been verified.

## Local tools

Ask your agent to set up a Python 3.12 virtual environment with the core
requirements. For PDF generation, use the alternative pinned RenderCV
requirements in the same environment. You can install the
[official RenderCV Skill](https://docs.rendercv.com/user_guide/how_to/use_the_ai_agent_skill/)
through your host for additional schema and layout guidance.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/job_search.py capabilities
.venv/bin/python scripts/job_search.py --workspace "$HOME/My-Job-Search" init
```

For PDF support, run `.venv/bin/python -m pip install -r requirements-rendercv.txt`.
The workstation needs local command and file access for these tools. The core
works without RenderCV or network access after installation.

## Your first job search

Use these prompts individually or start with the first one and continue as
you have information.

| Task | Example |
| --- | --- |
| Start your profile | “Use Germany Job Search. Set up my private job search and ask me for the minimum profile details, a few at a time.” |
| Add a CV | “Use this CV as supporting information. Show me the extracted entries with their sources so I can confirm them.” |
| Set preferences | “I’m targeting hybrid data engineering roles in Munich, full-time. Include German and English postings.” |
| Find jobs | “Find five current roles in Germany. Prefer employer postings, and flag anything you can’t verify.” |
| Evaluate a role | “Analyse JOB-0001. Show me the requirements, facts supporting the match, and any language or eligibility uncertainty.” |
| Draft materials | “Draft a German Lebenslauf with the Classic theme and an Anschreiben for JOB-0001. Show me the editable sources and PDFs for review.” |
| Record activity | “I submitted JOB-0001 on 2026-12-16. Update my application record and regenerate the dashboard.” |

When the host cannot browse, paste the job description and any known details.
When it cannot read PDFs or DOCX, provide relevant text excerpts. The Skill
tracks unknowns and asks you to confirm facts before using them.

The workspace defaults to `~/My-Job-Search`. Choose a private path outside
Git. Open its `reports/dashboard.html` directly after generating a report,
or open the UTF-8 `jobs/jobs.csv` in a spreadsheet. Keep the CSV schema and
formula escapes intact when editing, and ask the Skill to validate afterward.
See the [workspace guide](references/workspace.md) for backup and restoration.

## Privacy and control

You submit your applications. The Skill drafts locally and records outcomes
you confirm. It never needs recruitment-platform credentials. Local storage
and rendering do not make your agent's model reasoning offline. Check the
host's handling of prompts and documents before sharing a private CV. Keep
supporting documents, generated materials, reports and backups out of Git.

PDFs use A4 and selectable text. Employer requirements and ATS parsing vary.
Review every draft, and approve a specific rendered version before using it.
The dashboard is a local read-only report generated from the saved workspace.

## Try it with fictional data

```sh
demo_root=$(mktemp -d)
.venv/bin/python examples/demo.py "$demo_root/Germany Job Search Demo" --source-only
```

Omit `--source-only` if you installed the RenderCV requirements. The script
creates a disposable workspace and prints the dashboard path. See
[examples](examples), [contributing](CONTRIBUTING.md),
[validation](docs/validation.md), and the [MIT license](LICENSE).
