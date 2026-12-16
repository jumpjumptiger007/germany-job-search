"""CSV is authoritative for job identity, status and the current analysis pointer."""
import csv
import hashlib
import io
import re
import tempfile
import unicodedata
from datetime import date
from pathlib import Path
from urllib.parse import unquote_plus, urlsplit, urlunsplit

from storage import Invalid, atomic_write, line, member, now, publish, read

COLUMNS = (
    "Job ID", "Company", "Position", "Location", "Source", "Original URL", "Application URL",
    "Discovery Date", "Posting Date", "Verification", "Status", "Match Score",
    "Application Date", "Last Updated", "Notes", "Analysis File",
)
TRANSITIONS = {
    "DISCOVERED": ("REVIEWING", "SKIPPED", "CLOSED", "READY", "APPLIED"),
    "REVIEWING": ("SKIPPED", "CLOSED", "READY", "APPLIED"),
    "SKIPPED": ("REVIEWING", "CLOSED", "APPLIED"),
    "READY": ("APPLIED", "REVIEWING", "SKIPPED", "CLOSED"),
    "APPLIED": ("INTERVIEW", "OFFER", "REJECTED", "WITHDRAWN"),
    "INTERVIEW": ("OFFER", "REJECTED", "WITHDRAWN"),
    "OFFER": ("ACCEPTED", "REJECTED", "WITHDRAWN"),
    "ACCEPTED": ("WITHDRAWN",),
    "CLOSED": ("REVIEWING",),
    "REJECTED": (),
    "WITHDRAWN": (),
}
SUBMITTED = {"APPLIED", "INTERVIEW", "OFFER", "ACCEPTED", "REJECTED", "WITHDRAWN"}
VERIFICATION = ("Unknown", "unverified", "listing-verified", "employer-verified", "closed")
UNKNOWN = "Unknown"
JOB_ID = re.compile(r"JOB-[0-9]{4,}")
ANALYSIS_FILE = re.compile(r"analysis-[a-f0-9]{64}\.md")
TRACKING = {"fbclid", "gclid", "msclkid", "li_fat_id", "mc_cid", "mc_eid"}
DANGEROUS = re.compile(r"^[\s\ufeff\u200b\u200e\u200f]*[=+\-@＝＋－＠\t\r\n]")


def encode_cell(value):
    if value.startswith("'") or DANGEROUS.match(value):
        return "'" + value
    return value


def decode_cell(value):
    if value.startswith("'") and (value[1:].startswith("'") or DANGEROUS.match(value[1:])):
        return value[1:]
    if DANGEROUS.match(value):
        raise Invalid("Unsafe unescaped CSV cell. Use the CLI or apostrophe encoding")
    return value


def normalize_url(value):
    if value == UNKNOWN:
        return value
    if not value or any(char.isspace() or ord(char) < 32 or ord(char) == 127 for char in value) or "\\" in value:
        raise Invalid("Expected an absolute HTTP(S) job URL")
    parts = urlsplit(value)
    if parts.scheme not in {"https", "http"} or not parts.hostname or parts.username is not None:
        raise Invalid("Expected an absolute HTTP(S) job URL without credentials")
    host = parts.hostname.lower()
    if ":" in host:
        host = f"[{host}]"
    else:
        host = host.encode("idna").decode("ascii").rstrip(".")
        if not re.fullmatch(r"[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?", host):
            raise Invalid("Invalid job URL hostname")
    if parts.port is not None and (parts.scheme, parts.port) not in {("http", 80), ("https", 443)}:
        host += f":{parts.port}"
    params = []
    for param in parts.query.split("&"):
        key = unquote_plus(param.partition("=")[0]).lower()
        if not key.startswith("utm_") and key not in TRACKING:
            params.append(param)
    fragment = parts.fragment if parts.fragment.startswith(("/", "!", "?")) else ""
    return urlunsplit((parts.scheme, host, parts.path or "/", "&".join(params), fragment))


def listing_url(value):
    url = urlsplit(value)
    return value != UNKNOWN and (url.path not in {"", "/"} or url.query or url.fragment)


def iso_date(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise Invalid("Use YYYY-MM-DD dates")
    date.fromisoformat(value)


def job_dir(root, ident):
    if not JOB_ID.fullmatch(ident):
        raise Invalid("Invalid Job ID")
    return member(root, "jobs", ident)


def table(root, rows=None):
    path = member(root, "jobs", "jobs.csv")
    if rows is not None:
        validate_rows(root, rows)
        stream = io.StringIO(newline="")
        writer = csv.writer(stream, lineterminator="\r\n")
        writer.writerow(COLUMNS)
        writer.writerows([encode_cell(row[key]) for key in COLUMNS] for row in rows)
        atomic_write(path, stream.getvalue())
        return rows
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if tuple(next(reader, ())) != COLUMNS:
            raise Invalid("jobs.csv header does not match schema 1")
        rows = []
        for record in reader:
            if len(record) != len(COLUMNS):
                raise Invalid(f"Wrong column count near CSV line {reader.line_num}")
            rows.append(dict(zip(COLUMNS, map(decode_cell, record))))
    validate_rows(root, rows)
    return rows


def validate_rows(root, rows):
    ids, urls = set(), set()
    for row in rows:
        ident = row["Job ID"]
        directory = job_dir(root, ident)
        if ident in ids or not directory.is_dir():
            raise Invalid(f"Duplicate or missing directory for {ident}")
        ids.add(ident)
        if not member(directory, "description.md").is_file() or not member(directory, "materials").is_dir():
            raise Invalid(f"Missing files for {ident}")
        for key in ("Company", "Position", "Source", "Location"):
            line(row[key], key)
        url = normalize_url(row["Original URL"])
        normalize_url(row["Application URL"])
        if listing_url(url):
            if url in urls:
                raise Invalid("jobs.csv contains a duplicate known original URL")
            urls.add(url)
        status = row["Status"]
        if status not in TRANSITIONS or row["Verification"] not in VERIFICATION:
            raise Invalid(f"Invalid status or verification for {ident}")
        for key in ("Discovery Date", "Last Updated"):
            iso_date(row[key])
        if row["Posting Date"] != UNKNOWN:
            iso_date(row["Posting Date"])
        if status in SUBMITTED:
            iso_date(row["Application Date"])
        elif row["Application Date"] != UNKNOWN:
            raise Invalid(f"Application date requires a submitted status for {ident}")
        if row["Last Updated"] < max(row["Discovery Date"], row["Application Date"] if status in SUBMITTED else ""):
            raise Invalid(f"Last Updated precedes a recorded event for {ident}")
        score, analysis = row["Match Score"], row["Analysis File"]
        if (score == UNKNOWN) != (analysis == UNKNOWN):
            raise Invalid(f"Score and analysis must be indexed together for {ident}")
        if analysis != UNKNOWN:
            if not re.fullmatch(r"[1-5]\.[0-9]", score) or not 1 <= float(score) <= 5:
                raise Invalid(f"Invalid match score for {ident}")
            if not ANALYSIS_FILE.fullmatch(analysis) or not member(directory, analysis).is_file():
                raise Invalid(f"Invalid or missing analysis file for {ident}")
            if hashlib.sha256(member(directory, analysis).read_bytes()).hexdigest() != analysis[9:-3]:
                raise Invalid(f"Analysis changed on disk for {ident}. Save a new analysis through the CLI")


def identity(value):
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", value).casefold()))


def find(rows, ident):
    for row in rows:
        if row["Job ID"] == ident:
            return row
    raise Invalid("Unknown Job ID")


def add(root, rows, args, description):
    origin = normalize_url(args.original_url)
    application = normalize_url(args.application_url)
    title = line(args.position, "position")
    company = line(args.company, "company")
    existing = [row for row in rows if listing_url(origin) and normalize_url(row["Original URL"]) == origin]
    if existing:
        return {"result": "duplicate_url", "job_id": existing[0]["Job ID"]}
    possible = [
        row["Job ID"] for row in rows
        if (application != UNKNOWN and normalize_url(row["Application URL"]) == application)
        or (UNKNOWN not in {company, title} and identity(company) == identity(row["Company"])
            and identity(title) == identity(row["Position"]))
    ]
    root_jobs = member(root, "jobs")
    used = [int(p.name[4:]) for p in root_jobs.iterdir() if JOB_ID.fullmatch(p.name)]
    ident = f"JOB-{max(used, default=0) + 1:04}"
    directory = job_dir(root, ident)
    today = date.today().isoformat()
    discovery = args.discovery_date or today
    iso_date(discovery)
    if args.posting_date != UNKNOWN:
        iso_date(args.posting_date)
    if discovery > today:
        raise Invalid("Discovery date cannot be in the future")
    row = dict(zip(COLUMNS, (
        ident, company, title, line(args.location, "location"), line(args.source, "source"),
        args.original_url, args.application_url, discovery, args.posting_date, args.verification,
        "DISCOVERED", UNKNOWN, UNKNOWN, today, args.notes, UNKNOWN,
    )))
    with tempfile.TemporaryDirectory(prefix=".new-", dir=root_jobs) as staging:
        staged = Path(staging)
        (staged / "materials").mkdir(mode=0o700)
        atomic_write(staged / "description.md", description)
        publish(staged, directory)
    # Files are published first. An interruption can leave an unindexed folder,
    # whose ID stays reserved. It cannot publish a CSV row with missing files.
    table(root, [*rows, row])
    return {"result": "added", "job_id": ident, "possible_duplicates": possible}


def set_status(row, status, submitted_on):
    previous = row["Status"]
    if status != previous and status not in TRANSITIONS[previous]:
        raise Invalid(f"Invalid status transition from {previous} to {status}")
    today = date.today().isoformat()
    if submitted_on:
        iso_date(submitted_on)
        if status not in SUBMITTED or submitted_on > today:
            raise Invalid("Application date must be on or before today for a submitted state")
        if row["Application Date"] not in {UNKNOWN, submitted_on}:
            raise Invalid("An application date is already recorded")
        row["Application Date"] = submitted_on
    if status in SUBMITTED and row["Application Date"] == UNKNOWN:
        raise Invalid("Supply the confirmed application date")
    row["Status"] = status
    row["Last Updated"] = today


def query(rows, phrase, status=None):
    needle = phrase.casefold()
    return [
        row for row in rows
        if (not status or row["Status"] == status)
        and needle in " ".join(row[key] for key in ("Job ID", "Company", "Position", "Location", "Source", "Notes")).casefold()
    ]
