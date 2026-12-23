#!/usr/bin/env python3
"""Local commands for the Germany Job Search Skill."""
import argparse
import csv
import json
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

import yaml

import analysis
import jobs
import materials
import profile
import workspace as ws
from report import dashboard
from storage import (
    DEFAULT_WORKSPACE, Invalid, atomic_write, audit, load_data, locked, member, read, workspace,
)

APP_VERSION = "1.1.0"
READ_ONLY = {"validate", "job-list", "job-show", "profile-show", "preferences-show", "cv-coverage"}


def capabilities():
    return {
        "python": sys.version.split()[0],
        "local_rendercv": bool(materials.renderer_path()),
        "expected_rendercv": materials.RENDERCV,
        "host_checks": ["read/write", "command execution", "web search/browse", "PDF/DOCX reading", "official RenderCV Skill"],
    }


def commands():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=APP_VERSION)
    parser.add_argument("--workspace", type=Path, default=DEFAULT_WORKSPACE)
    subs = parser.add_subparsers(dest="command", required=True)
    for name in ("init", "capabilities", "validate", "profile-show", "preferences-show", "backup"):
        subs.add_parser(name)
    p = subs.add_parser("dashboard")
    p.add_argument("--new-jobs", nargs="*", metavar="JOB_ID",
                   help="Record the latest search additions. Pass no IDs for a search that added none")
    p.add_argument("--inline", action="store_true", help="Also generate a conversation fragment and an offline web preview")
    for name in ("profile-propose", "preferences-set"):
        subs.add_parser(name).add_argument("input", type=Path)
    p = subs.add_parser("profile-review")
    p.add_argument("decision", choices=("confirm", "reject", "retire"))
    p.add_argument("fact_ids", nargs="+")
    p.add_argument("--confirmed", required=True, action="store_true")
    p = subs.add_parser("job-add")
    p.add_argument("--company", required=True)
    p.add_argument("--position", required=True)
    p.add_argument("--source", required=True)
    p.add_argument("--location", default=jobs.UNKNOWN)
    p.add_argument("--original-url", default=jobs.UNKNOWN)
    p.add_argument("--application-url", default=jobs.UNKNOWN)
    p.add_argument("--discovery-date")
    p.add_argument("--posting-date", default=jobs.UNKNOWN)
    p.add_argument("--verification", choices=jobs.VERIFICATION, default=jobs.UNKNOWN)
    p.add_argument("--description", type=Path)
    p.add_argument("--notes", default="")
    p = subs.add_parser("job-list")
    p.add_argument("--query", default="")
    p.add_argument("--status", choices=jobs.TRANSITIONS)
    subs.add_parser("job-show").add_argument("job_id")
    p = subs.add_parser("job-enrich", help="Fill missing listing information or update verification")
    p.add_argument("job_id")
    p.add_argument("--description", type=Path)
    p.add_argument("--original-url")
    p.add_argument("--application-url")
    p.add_argument("--posting-date")
    p.add_argument("--verification", choices=jobs.VERIFICATION)
    p.add_argument("--location")
    p.add_argument("--company")
    p.add_argument("--position")
    p = subs.add_parser("job-status")
    p.add_argument("job_id")
    p.add_argument("status", choices=jobs.TRANSITIONS)
    p.add_argument("--application-date")
    p.add_argument("--notes")
    p.add_argument("--confirmed", required=True, action="store_true")
    p = subs.add_parser("analyze")
    p.add_argument("job_id")
    p.add_argument("input", type=Path)
    p.add_argument("--automatic", action="store_true", help="Require enough confirmed evidence for automatic scoring")
    p = subs.add_parser("draft")
    p.add_argument("--job-id")
    p.add_argument("--facts", nargs="+")
    p.add_argument("--theme", choices=materials.THEMES, default="classic")
    p.add_argument("--language", choices=materials.LANGUAGES, required=True)
    p.add_argument("--letter", type=Path)
    p.add_argument("--photo")
    p.add_argument("--source-only", action="store_true")
    p = subs.add_parser("cv-coverage", help="Describe what a CV selection can include before drafting")
    p.add_argument("--facts", nargs="+")
    p = subs.add_parser("approve")
    p.add_argument("draft_id")
    p.add_argument("manifest_sha256")
    p.add_argument("--job-id")
    p.add_argument("--confirmed", required=True, action="store_true")
    p = subs.add_parser("restore")
    p.add_argument("snapshot", type=Path)
    p.add_argument("--to", type=Path, required=True)
    p = subs.add_parser("normalize-url")
    p.add_argument("url")
    return parser


def enrich(root, rows, row, args):
    fields = {
        "Original URL": args.original_url, "Application URL": args.application_url,
        "Posting Date": args.posting_date, "Location": args.location,
        "Company": args.company, "Position": args.position,
    }
    for key, value in fields.items():
        if value is not None:
            if row[key] not in {jobs.UNKNOWN, value}:
                raise Invalid(f"{key} is already recorded")
            row[key] = value
    if args.verification is not None:
        row["Verification"] = args.verification
    row["Last Updated"] = date.today().isoformat()
    jobs.validate_rows(root, rows)
    if args.description:
        description = read(args.description)
        target = member(jobs.job_dir(root, row["Job ID"]), "description.md")
        if (existing := read(target)).strip() and existing != description:
            raise Invalid("A description is already recorded")
        atomic_write(target, description)
    jobs.table(root, rows)


def run(root, args, rows):
    command = args.command
    row = jobs.find(rows, args.job_id) if getattr(args, "job_id", None) else None
    if command == "validate":
        return ws.validate(root, rows)
    if command == "profile-show":
        return profile.load_profile(root)
    if command == "cv-coverage":
        inventory, _, selected = materials.cv_selection(root, args.facts)
        return materials.cv_coverage(inventory, selected)
    if command == "profile-propose":
        return {"fact_ids": profile.propose(root, load_data(args.input))}
    if command == "profile-review":
        profile.review(root, args.fact_ids, args.decision)
        return {"decision": args.decision, "fact_ids": args.fact_ids}
    if command == "preferences-show":
        return profile.preferences(root)
    if command == "preferences-set":
        return profile.preferences(root, load_data(args.input))
    if command == "job-add":
        return jobs.add(root, rows, args, read(args.description) if args.description else "")
    if command == "job-list":
        return jobs.query(rows, args.query, args.status)
    if command == "job-show":
        return row
    if command == "job-enrich":
        enrich(root, rows, row, args)
        return row
    if command == "job-status":
        jobs.set_status(row, args.status, args.application_date)
        if args.notes is not None:
            row["Notes"] = args.notes
        jobs.table(root, rows)
        return row
    if command == "analyze":
        return analysis.save(root, rows, row, load_data(args.input), automatic=args.automatic)
    if command == "draft":
        if args.letter and not row:
            raise Invalid("A cover letter requires a job")
        return materials.create(root, row, args, load_data(args.letter) if args.letter else None)
    if command == "approve":
        return materials.approve(root, row, args.draft_id, args.manifest_sha256)
    if command == "dashboard":
        result = {"dashboard": str(dashboard(root, rows, args.new_jobs, inline=args.inline))}
        if args.inline:
            result["inline_dashboard"] = str(member(root, "reports", "dashboard-inline.fragment"))
            result["browser_preview"] = str(member(root, "reports", "dashboard-inline.html"))
        return result
    if command == "backup":
        return {"snapshot": str(ws.backup(root))}
    raise AssertionError(f"Unknown command {command}")


def emit(result):
    print(json.dumps(result, ensure_ascii=False, indent=2))


def main():
    os.umask(0o077)
    args = commands().parse_args()
    command = args.command
    try:
        if command == "capabilities":
            emit(capabilities())
            return 0
        if command == "normalize-url":
            emit({"url": jobs.normalize_url(args.url)})
            return 0
        if command == "restore":
            emit({"workspace": str(ws.restore(args.snapshot, args.to))})
            return 0
        root = workspace(args.workspace)
        if command == "init":
            created = ws.initialize(root)
            if created:
                with locked(root, exclusive=True):
                    warning = audit(root, "init")
                    if warning:
                        print(warning, file=sys.stderr)
            emit({"workspace": str(root), "created": created, "capabilities": capabilities()})
            return 0
        with locked(root, exclusive=command not in READ_ONLY):
            rows = jobs.table(root)
            result = run(root, args, rows)
            if command not in READ_ONLY:
                fields = {key: getattr(args, key) for key in ("job_id", "decision", "fact_ids", "status")
                          if getattr(args, key, None) is not None}
                if isinstance(result, dict) and "job_id" in result:
                    fields["job_id"] = result["job_id"]
                if warning := audit(root, command, **fields):
                    print(warning, file=sys.stderr)
        emit(result)
        return 0
    except (OSError, ValueError, UnicodeError, yaml.YAMLError, csv.Error, subprocess.TimeoutExpired, RecursionError) as exc:
        # Keep parser errors from dumping private source or malformed CSV cells.
        if isinstance(exc, Invalid):
            message = str(exc)
        elif isinstance(exc, OSError):
            message = f"Filesystem operation failed ({exc.strerror or type(exc).__name__})"
        else:
            message = f"Invalid or unsupported input ({type(exc).__name__})"
        print(f"Error: {message}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
