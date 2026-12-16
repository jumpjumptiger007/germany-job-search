"""Generate an escaped, portable, single-file dashboard."""
import base64
import hashlib
import re
from collections import Counter
from html import escape
from urllib.parse import quote

from jobs import SUBMITTED, TRANSITIONS, UNKNOWN, job_dir, normalize_url
from storage import ROOT, atomic_write, member, read


def link(href, label):
    return f'<a href="{escape(href, quote=True)}" rel="noreferrer">{escape(label)}</a>'


def material_links(root, row):
    directory = member(job_dir(root, row["Job ID"]), "materials")
    links = []
    versions = sorted(
        (p for p in directory.iterdir() if re.fullmatch(r"(?:draft|final)-[a-f0-9]{32}", p.name)),
        key=lambda p: member(directory, p.name).stat().st_mtime_ns,
        reverse=True,
    )
    for kind in ("final", "draft"):
        for path in versions:
            if not path.name.startswith(kind + "-"):
                continue
            candidates = (
                ("resume.pdf", "CV"), ("cover-letter.pdf", "Cover letter"), ("checklist.md", "Checklist"),
            )
            if kind == "draft":
                candidates += (("rendercv.yaml", "Editable CV"),)
            links.extend(link(f"../jobs/{row['Job ID']}/materials/{quote(path.name)}/{name}", f"{kind.title()} {label}")
                         for name, label in candidates if member(path, name).is_file())
            break
    return links


def dashboard(root, rows):
    counts = Counter(row["Status"] for row in rows)
    body = []
    for row in sorted(rows, key=lambda item: (item["Last Updated"], int(item["Job ID"][4:])), reverse=True):
        ident = row["Job ID"]
        status = row["Status"]
        score = row["Match Score"]
        links = [link(f"../jobs/{ident}/description.md", "Description")]
        if row["Analysis File"] != UNKNOWN:
            links += [link(f"../jobs/{ident}/{row['Analysis File']}", "Analysis")]
        for column, label in (("Original URL", "Posting"), ("Application URL", "Application page")):
            if row[column] != UNKNOWN:
                links.append(link(normalize_url(row[column]), label))
        links += material_links(root, row)
        application = row["Application Date"]
        activity = "Applied" if application != UNKNOWN else "Found"
        event_date = application if application != UNKNOWN else row["Discovery Date"]
        updated = "Updated " + row["Last Updated"]
        body.append(
            f'<tr data-status="{status}">'
            f'<td><strong>{escape(row["Position"])}</strong>{escape(row["Company"])}'
            f'<small>{ident} / {escape(row["Source"])}</small></td>'
            f'<td>{escape(row["Location"])}</td><td>{status.replace("_", " ").title()}'
            f'<small>{escape(row["Verification"].replace("-", " ").capitalize())}</small></td>'
            f'<td class="score">{score}</td><td class="activity">{activity} <time>{event_date}</time><small>{updated}</small></td>'
            f'<td class="links">{" ".join(links)}</td></tr>'
        )
    values = {
        "TOTAL": len(rows),
        "READY": counts["READY"],
        "SUBMITTED": sum(counts[status] for status in SUBMITTED),
        "INTERVIEWS": counts["INTERVIEW"] + counts["OFFER"],
        "OPTIONS": "".join(f'<option value="{status}">{status.replace("_", " ").title()}</option>'
                           for status in TRANSITIONS),
        "ROWS": "\n".join(body),
    }
    template = read(ROOT / "templates" / "dashboard.html")
    script = template.split("<script>", 1)[1].split("</script>", 1)[0]
    values["SCRIPT_HASH"] = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    path = member(root, "reports", "dashboard.html")
    atomic_write(path, re.sub(r"%%([A-Z_]+)%%", lambda match: str(values[match[1]]), template))
    return path
