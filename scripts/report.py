"""Generate an escaped, portable, single-file dashboard."""
import base64
import hashlib
import json
import re
from collections import Counter
from html import escape
from urllib.parse import quote

from analysis import MIN_DESCRIPTION_LENGTH, norm, review_items
from jobs import SUBMITTED, TRANSITIONS, UNKNOWN, job_dir, normalize_url
from materials import validate_analysis_facts, verify_rendered_package
from profile import confirmed
from storage import ROOT, Invalid, atomic_write, member, read

QUEUES = (("review", "Review"), ("assess", "Assess fit"), ("materials", "Materials"),
          ("apply", "Ready to apply"), ("active", "In progress"), ("history", "History"))
QUEUE_BY_STEP = {
    "No follow-up needed": "history", "Posting closed": "history",
    "Track the application": "active", "Prepare for the interview": "active", "Review the offer": "active",
    "Add the full job description": "review", "Confirm relevant profile facts": "review",
    "Review gaps in required criteria": "review", "Confirm missing evidence": "review",
    "Assess the match": "assess", "Update the match assessment": "assess",
    "Review the draft PDFs": "materials", "Regenerate the application PDFs": "materials",
    "Prepare application materials": "materials",
    "Find the application page": "apply", "Apply manually on the employer site": "apply",
}


def label(text):
    html = escape(text)
    return f'<span data-ui-text="{html}">{html}</span>'


def link(href, label, *, new_tab=False):
    target = ' target="_blank"' if new_tab else ""
    title = escape(label)
    return f'<a href="{escape(href, quote=True)}"{target} rel="noopener noreferrer" data-ui-text="{title}">{title}</a>'


def material_versions(directory):
    versions = sorted(
        (p for p in directory.iterdir() if re.fullmatch(r"(?:draft|final)-[a-f0-9]{32}", p.name)),
        key=lambda p: member(directory, p.name).stat().st_mtime_ns,
        reverse=True,
    )
    newest = {}
    for path in versions:
        newest.setdefault(path.name.split("-", 1)[0], path)
    return newest


def material_links(ident, versions):
    links = []
    for kind in ("final", "draft"):
        if (path := versions.get(kind)) is None:
            continue
        candidates = (("resume.pdf", "CV"), ("cover-letter.pdf", "Cover letter"), ("checklist.md", "Checklist"))
        if kind == "draft":
            candidates += (("rendercv.yaml", "Editable CV"),)
        links.extend(link(f"../jobs/{ident}/materials/{quote(path.name)}/{name}", f"{kind.title()} {label}")
                     for name, label in candidates if member(path, name).is_file())
    return links


def evidence_details(items):
    sections = []
    for outcome, title in (("gap", "Identified gaps"), ("unknown", "Insufficient evidence")):
        if items[outcome]:
            entries = "".join(f"<li>{escape(quote)} ({label(priority)})</li>" for priority, quote in items[outcome])
            sections.append(f"<details><summary>{label(title)} ({len(items[outcome])})</summary><ul>{entries}</ul></details>")
    return "".join(sections)


def current_pdf_package(path, row, facts):
    try:
        verify_rendered_package(path, row, path.name.split("-", 1)[1], facts)
    except (OSError, ValueError, TypeError, KeyError):
        return False
    return True


def next_step(root, row, directory, facts, evidence, versions):
    status = row["Status"]
    if status in {"SKIPPED", "CLOSED", "REJECTED", "WITHDRAWN", "ACCEPTED"}:
        return "No follow-up needed"
    if status == "APPLIED":
        return "Track the application"
    if status == "INTERVIEW":
        return "Prepare for the interview"
    if status == "OFFER":
        return "Review the offer"
    if row["Verification"] == "closed":
        return "Posting closed"
    if len(norm(read(member(directory, "description.md")))) < MIN_DESCRIPTION_LENGTH:
        return "Add the full job description"
    if evidence is None:
        if not any(fact["kind"] in {"experience", "education", "project", "skill", "language", "authorization"}
                   for fact in facts.values()):
            return "Confirm relevant profile facts"
        return "Assess the match"
    try:
        validate_analysis_facts(root, row, facts)
    except Invalid:
        return "Update the match assessment"
    if (final := versions.get("final")) and current_pdf_package(final, row, facts):
        if row["Original URL"] == row["Application URL"] == UNKNOWN:
            return "Find the application page"
        return "Apply manually on the employer site"
    if any(priority == "required" for priority, _ in evidence["gap"]):
        return "Review gaps in required criteria"
    if any(priority == "required" for priority, _ in evidence["unknown"]):
        return "Confirm missing evidence"
    if (draft := versions.get("draft")) and current_pdf_package(draft, row, facts):
        return "Review the draft PDFs"
    if versions:
        return "Regenerate the application PDFs"
    return "Prepare application materials"


def cell(kind, title, content):
    return (f'<td role="cell" class="{kind}"><span class="field-label" aria-hidden="true" data-ui-text="{title}">{title}</span>'
            f'{content}</td>')


def queue_filters(counts, total):
    return "\n".join(
        f'<button type="button" class="btn queue-button" data-queue-filter="{queue}" aria-pressed="{str(not queue).lower()}">'
        f'{label(title)} <strong>{counts[queue] if queue else total}</strong></button>'
        for queue, title in (("", "All jobs"), *QUEUES)
    )


def browser_preview(fragment):
    """Wrap an internally generated dashboard fragment as an offline web page."""
    hashes = [base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
              for script in re.findall(r"<script>(.*?)</script>", fragment, flags=re.S)]
    values = {"SCRIPT_HASHES": " ".join(f"'sha256-{digest}'" for digest in hashes) or "'none'",
              "FRAGMENT": fragment}
    template = read(ROOT / "templates" / "dashboard-preview.html.in")
    return re.sub(r"%%([A-Z_]+)%%", lambda match: values[match[1]], template)


def dashboard(root, rows, new_jobs=None, *, inline=False):
    recent = member(root, "reports", "recent-search.json")
    if new_jobs is None:
        try:
            saved_ids = json.loads(read(recent)) if recent.is_file() else []
        except json.JSONDecodeError:
            raise Invalid("Invalid latest search record. Run dashboard --new-jobs to reset it") from None
        if not isinstance(saved_ids, list) or not all(isinstance(ident, str) for ident in saved_ids):
            raise Invalid("Invalid latest search record. Run dashboard --new-jobs to reset it")
    else:
        saved_ids = new_jobs
    new_ids = set(saved_ids)
    if new_ids - {row["Job ID"] for row in rows}:
        raise Invalid("Unknown Job ID in --new-jobs")
    counts = Counter(row["Status"] for row in rows)
    queue_counts = Counter()
    body = []
    inline_rows = []
    facts = confirmed(root)
    ordered = sorted(rows, key=lambda row: (row["Job ID"] in new_ids, row["Last Updated"], int(row["Job ID"][4:])),
                     reverse=True)
    for row in ordered:
        ident = row["Job ID"]
        directory = job_dir(root, ident)
        status = row["Status"]
        is_new = ident in new_ids
        new_marker = '<span class="new-job" data-ui-text="New">New</span>' if is_new else ""
        value = row["Match Score"]
        score = label("Unscored") if value == UNKNOWN else f'<span data-ui-score="{value}">{value}</span>'
        notes = row["Notes"].strip()
        notes_html = f'<details><summary data-ui-text="Notes">Notes</summary><p>{escape(notes)}</p></details>' if notes else ""
        links = [link(f"../jobs/{ident}/description.md", "Description")]
        evidence = None
        if row["Analysis File"] != UNKNOWN:
            links += [link(f"../jobs/{ident}/{row['Analysis File']}", "Analysis")]
            evidence = review_items(member(directory, row["Analysis File"]))
        postings = [(normalize_url(row[column]), label)
                    for column, label in (("Original URL", "Posting"), ("Application URL", "Application page"))
                    if row[column] != UNKNOWN]
        links.extend(link(href, label) for href, label in postings)
        versions = material_versions(member(directory, "materials"))
        links += material_links(ident, versions)
        application = row["Application Date"]
        activity = "Applied" if application != UNKNOWN else "Found"
        event_date = application if application != UNKNOWN else row["Discovery Date"]
        status_text = status.replace("_", " ").title()
        verification = label(row["Verification"].replace("-", " ").capitalize())
        step = next_step(root, row, directory, facts, evidence, versions)
        queue = QUEUE_BY_STEP[step]
        queue_counts[queue] += 1
        search = " ".join(row[key] for key in ("Job ID", "Position", "Company", "Location")).lower()
        attributes = (f'data-job-id="{ident}" data-status="{status}" data-new="{str(is_new).lower()}" '
                      f'data-queue="{queue}" data-search="{escape(search)}"')
        score_text = score + (evidence_details(evidence) if evidence is not None else "")
        body.append(
            f'<tr role="row" {attributes}>'
            f'<td role="cell" class="position"><strong>{escape(row["Position"])}{new_marker}</strong>{escape(row["Company"])}'
            f'<small>{ident} / {escape(row["Source"])}</small>{notes_html}</td>'
            + cell("next-step", "Next step", label(step))
            + cell("location", "Location", escape(row["Location"]))
            + cell("status", "Status", f"{label(status_text)}<small>{verification}</small>")
            + cell("score", "Match / 5", score_text)
            + cell("activity", "Activity", f"{label(activity)} <time>{event_date}</time>"
                   f"<small>{label('Updated')} <time>{row['Last Updated']}</time></small>")
            + cell("links", "Links", " ".join(links)) + "</tr>"
        )
        if inline:
            posting_links = [link(href, label, new_tab=True) for href, label in postings]
            inline_rows.append(
                f'<article {attributes}>'
                f'<h3>{escape(row["Position"])}{new_marker}</h3>'
                f'<p>{escape(row["Company"])} · {escape(row["Location"])}</p>'
                f'<p class="text-small">{ident} · {label(status_text)} · {score}</p>'
                f'<p><strong data-ui-text="Next step">Next step</strong> {label(step)}</p>'
                + (evidence_details(evidence) if evidence is not None else "")
                + (f'<p class="viz-row">{" ".join(posting_links)}</p>' if posting_links else "")
                + '</article>'
            )
    values = {
        "TOTAL": len(rows),
        "ATTENTION": sum(queue_counts[key] for key in ("review", "assess", "materials", "apply")),
        "SUBMITTED": sum(counts[status] for status in SUBMITTED),
        "INTERVIEWS": counts["INTERVIEW"] + counts["OFFER"],
        "NEW_COUNT": len(new_ids),
        "NEW_FILTER_ATTR": "" if new_ids else " hidden",
        "EMPTY_ATTR": " hidden" if rows else "",
        "EMPTY_ATTR_SHEET": "" if rows else " hidden",
        "QUEUES": queue_filters(queue_counts, len(rows)),
        "OPTIONS": "".join(f'<option value="{status}" data-ui-text="{text}">{text}</option>'
                           for status in TRANSITIONS if (text := status.replace("_", " ").title())),
        "ROWS": "\n".join(body),
    }
    german = read(ROOT / "templates" / "dashboard-de.json").replace("<", r"\u003c").strip()
    values["UI_SCRIPT"] = read(ROOT / "templates" / "dashboard-ui.js.in").replace("%%GERMAN%%", german).rstrip()
    values["QUEUE_CSS"] = read(ROOT / "templates" / "dashboard-queues.css")
    template = read(ROOT / "templates" / "dashboard.html.in")
    script = template.split("<script>", 1)[1].split("</script>", 1)[0].replace("%%UI_SCRIPT%%", values["UI_SCRIPT"])
    values["SCRIPT_HASH"] = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    path = member(root, "reports", "dashboard.html")
    if new_jobs is not None:
        atomic_write(recent, json.dumps(sorted(new_ids)) + "\n")
    atomic_write(path, re.sub(r"%%([A-Z_]+)%%", lambda match: str(values[match[1]]), template))
    if inline:
        values["INLINE_ROWS"] = "\n".join(inline_rows)
        template = read(ROOT / "templates" / "dashboard-inline.html.in")
        fragment = re.sub(r"%%([A-Z_]+)%%", lambda match: str(values[match[1]]), template)
        atomic_write(member(root, "reports", "dashboard-inline.fragment"), fragment)
        atomic_write(member(root, "reports", "dashboard-inline.html"), browser_preview(fragment))
    return path
