"""Workspace initialization, validation and portable directory snapshots."""
import hashlib
import json
import os
import tempfile
from pathlib import Path
from uuid import uuid4

from jobs import JOB_ID, table
from profile import load_profile, preferences
from storage import (
    BACKUP_ITEMS, ROOT, VERSION, WORKSPACE_MARKER, Invalid, atomic_write, build_workspace,
    copy_tree, dump_data, member, now, publish, read, safe, workspace,
)

DIRECTORIES = ("profile", "jobs", "materials", "reports", "logs", "backups")
SNAPSHOT = "snapshot.json"


def initialize(root):
    if os.path.lexists(root):
        if root.is_dir():
            marker = member(root, WORKSPACE_MARKER)
            if marker.is_file() and read(marker).strip() == VERSION:
                return False
        raise Invalid("Choose a new private workspace path")

    def populate(target):
        for name in DIRECTORIES:
            (target / name).mkdir(mode=0o700)
        (target / "profile" / "documents").mkdir(mode=0o700)
        dump_data(target / "profile" / "profile.yaml", {"schema_version": 1, "facts": []})
        dump_data(target / "profile" / "preferences.yaml", {"schema_version": 1})
        atomic_write(target / "WORKSPACE.md", read(ROOT / "templates" / "WORKSPACE.md"))
        atomic_write(target / "logs" / "activity.jsonl", "")
        table(target, [])

    build_workspace(root, populate)
    return True


def validate(root, rows=None, *, snapshot=False):
    for name in DIRECTORIES:
        if snapshot and name in {"reports", "backups"}:
            continue
        if not member(root, name).is_dir():
            raise Invalid(f"Missing workspace directory {name}")
    if not member(root, "profile", "documents").is_dir():
        raise Invalid("Missing profile documents directory")
    for parts in (("WORKSPACE.md",), ("logs", "activity.jsonl")):
        if not member(root, *parts).is_file():
            raise Invalid(f"Missing {parts[-1]}")
    profile = load_profile(root)
    preferences(root)
    rows = table(root) if rows is None else rows
    indexed = {row["Job ID"] for row in rows}
    return {
        "schema_version": 1,
        "jobs": len(rows),
        "facts": len(profile["facts"]),
        "unindexed_job_directories": sorted(
            path.name for path in member(root, "jobs").iterdir()
            if JOB_ID.fullmatch(path.name) and path.name not in indexed
        ),
    }


def snapshot_files(root, *, marker_pending=False):
    def records(path):
        safe(path)
        if path.is_dir():
            for child in path.iterdir():
                yield from records(child)
        else:
            with path.open("rb") as stream:
                checksum = hashlib.file_digest(stream, "sha256").hexdigest()
            yield path.relative_to(root).as_posix(), checksum

    files = {
        path: checksum for name in BACKUP_ITEMS if name != WORKSPACE_MARKER or not marker_pending
        for path, checksum in records(member(root, name))
    }
    if marker_pending:
        files[WORKSPACE_MARKER] = hashlib.sha256((VERSION + "\n").encode()).hexdigest()
    return files


def check_snapshot(root, expected, *, marker_pending=False):
    if snapshot_files(root, marker_pending=marker_pending) != expected:
        raise Invalid("Snapshot checksum verification failed")

def backup(root):
    validate(root)
    directory = member(root, "backups")
    ident = now().strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8]
    target = member(directory, ident)
    with tempfile.TemporaryDirectory(prefix=".backup-", dir=directory) as tmp:
        stage = Path(tmp)
        for name in BACKUP_ITEMS:
            copy_tree(member(root, name), stage / name)
        validate(stage, snapshot=True)
        atomic_write(stage / SNAPSHOT, json.dumps(snapshot_files(stage), sort_keys=True, indent=2) + "\n")
        publish(stage, target)
    return target


def restore(source, dest):
    source = Path(source).expanduser().absolute()
    if read(member(source, WORKSPACE_MARKER)).strip() != VERSION:
        raise Invalid("Unsupported snapshot schema version")
    expected = json.loads(read(member(source, SNAPSHOT)))
    check_snapshot(source, expected)
    validate(source, snapshot=True)
    dest = workspace(dest)
    if dest.is_relative_to(source.resolve()):
        raise Invalid("Restore outside the source snapshot")

    def populate(target):
        for name in BACKUP_ITEMS:
            if name != WORKSPACE_MARKER:
                copy_tree(member(source, name), target / name)
        check_snapshot(target, expected, marker_pending=True)
        (target / "reports").mkdir(mode=0o700)
        (target / "backups").mkdir(mode=0o700)
        validate(target)

    build_workspace(dest, populate)
    return dest
