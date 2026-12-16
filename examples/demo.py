#!/usr/bin/env python3
"""Build a runnable fictional workspace at a new path outside Git."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


EXAMPLES = Path(__file__).resolve().parent
CLI = EXAMPLES.parent / "scripts" / "job_search.py"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--source-only", action="store_true")
    args = parser.parse_args()
    if os.path.lexists(args.workspace.expanduser()):
        parser.error("Choose a new directory for the fictional demo")

    def run(*parts):
        proc = subprocess.run(
            [sys.executable, CLI, "--workspace", args.workspace, *parts],
            stdout=subprocess.PIPE, text=True, check=True,
        )
        return json.loads(proc.stdout)

    run("init")
    for fixture in ("profile-interview.yaml", "profile-from-cv.yaml"):
        ids = run("profile-propose", EXAMPLES / fixture)["fact_ids"]
        run("profile-review", "confirm", *ids, "--confirmed")
    run("preferences-set", EXAMPLES / "preferences.yaml")
    job = run(
        "job-add", "--company", "Nordlicht Beispieltechnik GmbH", "--position", "Data Engineer (m/w/d)",
        "--location", "München, Bayern", "--source", "Fictional employer", "--verification", "unverified",
        "--original-url", "https://careers.example.com/jobs/data-engineer",
        "--description", EXAMPLES / "job-description.md",
    )["job_id"]
    run("job-status", job, "REVIEWING", "--confirmed")
    run("analyze", job, EXAMPLES / "job-analysis.yaml")
    run("job-add", "--company", "Fiktive Eichenbogen Energie GmbH", "--position", "Analytics Engineer",
        "--location", "Berlin", "--source", "Fictional lead")
    draft = run(
        "draft", "--job-id", job, "--theme", "classic", "--language", "de",
        "--facts", "F-0001", "F-0002", "F-0003", "F-0004", "F-0005", "F-0006", "F-0007",
        "--letter", EXAMPLES / "letter-de.yaml", *(["--source-only"] if args.source_only else []),
    )
    print(json.dumps({"draft": draft, **run("dashboard"), **run("validate")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
