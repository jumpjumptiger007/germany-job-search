"""Private workspace I/O and locking."""
import fcntl
import json
import os
import shutil
import stat
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_WORKSPACE = Path.home() / "My-Job-Search"
WORKSPACE_MARKER = ".germany-job-search"
VERSION = "1"
BACKUP_ITEMS = (WORKSPACE_MARKER, "WORKSPACE.md", "profile", "jobs", "materials", "logs")


class Invalid(ValueError):
    """Invalid workflow input or workspace state."""


def now():
    return datetime.now(timezone.utc)


def safe(path: Path):
    """Allow missing leaves and regular, singly linked files or real directories."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return path
    if not (stat.S_ISDIR(info.st_mode) or (stat.S_ISREG(info.st_mode) and info.st_nlink == 1)):
        raise Invalid(f"Unexpected link or file type at {path.name}")
    return path


def workspace(path):
    path = Path(path).expanduser().absolute()
    safe(path)
    path = path.resolve()
    for parent in (path, *path.parents):
        if parent == ROOT or os.path.lexists(parent / ".git"):
            raise Invalid("Choose a private workspace outside any Git checkout and the Skill")
        if parent != path and os.path.lexists(parent / WORKSPACE_MARKER):
            raise Invalid("Choose a path outside existing workspaces")
    return path


def member(root, *parts):
    for part in parts:
        if part in {"", ".", ".."} or "/" in part or "\\" in part:
            raise Invalid("Invalid workspace path component")
        root = safe(root / part)
    return root


def read(path):
    return safe(path).read_text(encoding="utf-8")


def sync_dir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def atomic_write(path, data):
    safe(path)
    fd, temp = tempfile.mkstemp(prefix=".write-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data.encode("utf-8") if isinstance(data, str) else data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
        sync_dir(path.parent)
    finally:
        Path(temp).unlink(missing_ok=True)


def publish(staging, target):
    """Publish a complete directory under the caller's lock."""
    if os.path.lexists(target):
        raise Invalid(f"{target.name} already exists")
    sync_dir(staging)
    staging.rename(target)
    sync_dir(target.parent)


def build_workspace(path, populate):
    if os.path.lexists(path):
        raise Invalid("Choose a new workspace path")
    path.parent.mkdir(parents=True, exist_ok=True)
    # Reserve the name exclusively. Until the marker is published, the path
    # cannot be opened as an initialized workspace.
    path.mkdir(mode=0o700)
    try:
        populate(path)
        atomic_write(path / WORKSPACE_MARKER, VERSION + "\n")
        sync_dir(path.parent)
    except BaseException:
        shutil.rmtree(path)
        raise


@contextmanager
def locked(root, *, exclusive=False):
    if read(member(root, WORKSPACE_MARKER)).strip() != VERSION:
        raise Invalid("Unsupported workspace schema version")
    path = member(root, ".lock")
    fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        try:
            fcntl.flock(fd, (fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH) | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise Invalid("Workspace is busy. Retry after the other command finishes") from exc
        yield
    finally:
        os.close(fd)


def audit(root, event, **fields):
    # The log is non-authoritative. A failed append cannot roll back committed state.
    try:
        path = member(root, "logs", "activity.jsonl")
        with path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"at": now().isoformat(), "event": event, **fields}) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
    except (OSError, Invalid):
        return "State was saved but the activity log could not be written"
    return None


class UniqueLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str) or key in result:
                raise Invalid("YAML keys must be unique strings")
            result[key] = self.construct_object(value_node, deep=deep)
        return result


def load_data(path):
    contents = read(path)
    if len(contents) > 2_000_000:
        raise Invalid("Structured input exceeds 2 million characters")
    if any(isinstance(token, (yaml.AliasToken, yaml.AnchorToken)) for token in yaml.scan(contents)):
        raise Invalid("YAML aliases and anchors are unsupported")
    return yaml.load(contents, Loader=UniqueLoader)


def dump_data(path, data):
    atomic_write(path, yaml.safe_dump(data, allow_unicode=True, sort_keys=False))


def object_keys(value, required, optional=()):
    if not isinstance(value, dict) or not set(required) <= value.keys() or value.keys() - set(required) - set(optional):
        raise Invalid(f"Expected fields {', '.join(required)}")
    return value


def line(value, field):
    if not isinstance(value, str) or not value.strip() or any(ord(char) < 32 or ord(char) == 127 for char in value):
        raise Invalid(f"{field} must be a non-empty single line")
    return value.strip()


def copy_tree(source, destination):
    safe(source)
    if source.is_dir():
        destination.mkdir(mode=0o700)
        for child in source.iterdir():
            copy_tree(child, destination / child.name)
        sync_dir(destination)
    else:
        with source.open("rb") as src, destination.open("xb") as dst:
            shutil.copyfileobj(src, dst)
            dst.flush()
            os.fsync(dst.fileno())
