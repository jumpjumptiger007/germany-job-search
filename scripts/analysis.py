"""Evidence-linked, immutable job analyses."""
import hashlib
import re
from datetime import date
from html import escape, unescape

from jobs import UNKNOWN, job_dir, listing_url, table
from profile import confirmed
from storage import Invalid, atomic_write, line, member, object_keys, read

MIN_DESCRIPTION_LENGTH = 80
REVIEW_ITEM = re.compile(
    r"^- \*\*(?:core|language|work-authorization|other) · (required|preferred) · (gap|unknown)\*\* — (.+)"
    r"\n  - .+\n  - Candidate facts: (.+)$", re.M
)


def norm(text):
    return " ".join(text.split()).casefold()


def markdown(text):
    return "".join("\\" + char if char in r"\`*_{}[]|!~" else char for char in escape(text, quote=False))


def review_items(path):
    """Read the generated requirement entries, including pre-existing analyses."""
    items = {"gap": [], "unknown": []}
    for priority, outcome, quote, refs in REVIEW_ITEM.findall(read(path)):
        if refs == UNKNOWN:
            outcome = "unknown"
        quote = unescape(re.sub(r"\\([\\`*_{}\[\]|!~])", r"\1", quote))
        items[outcome].append((priority, quote))
    return items


def save(root, rows, row, payload, *, automatic=False):
    object_keys(payload, ("requirements", "recommendation", "uncertainties"))
    if automatic and (row["Verification"] not in {"listing-verified", "employer-verified"}
                      or not listing_url(row["Original URL"])
                      or row["Status"] not in {"DISCOVERED", "REVIEWING"}
                      or row["Analysis File"] != UNKNOWN):
        raise Invalid("Automatic scoring requires a verified, unscored job under consideration")
    directory = job_dir(root, row["Job ID"])
    description = norm(read(member(directory, "description.md")))
    if len(description) < MIN_DESCRIPTION_LENGTH:
        raise Invalid("Collect a substantive job description before evaluation")
    facts = confirmed(root)
    if not facts:
        raise Invalid("Confirm candidate facts before evaluation")
    if not isinstance(payload["requirements"], list) or not payload["requirements"]:
        raise Invalid("Provide at least one evidenced job requirement")
    if not isinstance(payload["uncertainties"], list):
        raise Invalid("uncertainties must be a list")
    summary = markdown(line(payload["recommendation"], "recommendation"))
    rendered = [f"# {row['Job ID']} analysis", "", f"Recommendation — {summary}", "", "## Requirements", ""]
    points = 0
    total_weight = 0
    seen = set()
    has_required_core = False
    unresolved_required = False
    for item in payload["requirements"]:
        object_keys(item, ("category", "quote", "priority", "outcome", "fact_ids", "reason"))
        category = line(item["category"], "category")
        priority = line(item["priority"], "priority")
        outcome = line(item["outcome"], "outcome")
        quote = line(item["quote"], "quote")
        reason = line(item["reason"], "reason")
        refs = item["fact_ids"]
        quote_key = norm(quote)
        if category not in {"core", "language", "work-authorization", "other"} or priority not in {"required", "preferred"}:
            raise Invalid("Invalid requirement category or priority")
        if not isinstance(refs, list) or any(not isinstance(ref, str) or ref not in facts for ref in refs):
            raise Invalid("Every candidate reference must identify a confirmed fact")
        if len(quote_key) < 8 or quote_key not in description or (category, quote_key) in seen:
            raise Invalid("Use a distinct requirement grounded in a quote from the stored job description")
        seen.add((category, quote_key))
        if outcome not in {"met", "partial", "gap", "unknown"} or (outcome in {"met", "partial"} and not refs):
            raise Invalid("Met or partial requirements must cite confirmed evidence")
        if outcome == "gap" and not refs:
            raise Invalid("An identified gap must cite confirmed evidence. Use unknown for insufficient evidence")
        if category == "work-authorization" and outcome != "unknown":
            if not any(facts[ref]["kind"] == "authorization" for ref in refs):
                raise Invalid("Work authorization requires a confirmed self-report")
        if priority == "required":
            has_required_core |= category == "core"
            unresolved_required |= outcome == "unknown"
        weight = 2 if priority == "required" else 1
        total_weight += weight
        points += weight * {"met": 1, "partial": 0.5, "gap": 0, "unknown": 0}[outcome]
        rendered += [
            f"- **{category} · {priority} · {outcome}** — {markdown(quote)}",
            f"  - {markdown(reason)}",
            f"  - Candidate facts: {', '.join(dict.fromkeys(refs)) or UNKNOWN}",
        ]
    if automatic and (not has_required_core or unresolved_required):
        raise Invalid("Automatic scoring needs evidence for the core and all other required criteria")
    score = f"{1 + 4 * points / total_weight:.1f}"
    uncertainties = [markdown(line(item, "uncertainty")) for item in payload["uncertainties"]]
    rendered += [
        "", "## Uncertainties", "", *[f"- {item}" for item in uncertainties or ["None recorded."]],
        "", "## Score basis", "",
        f"{points:g} evidence points of {total_weight} weighted points. "
        "Required requirements carry weight 2. Preferred requirements carry weight 1. "
        "Met earns full credit and partial earns half. Gaps and unknowns earn zero.", "",
        "The current 1–5 score is indexed in jobs.csv. It supports human review.", "",
    ]
    contents = "\n".join(rendered)
    name = f"analysis-{hashlib.sha256(contents.encode()).hexdigest()}.md"
    path = member(directory, name)
    if not path.exists():
        atomic_write(path, contents)
    row["Match Score"] = score
    row["Analysis File"] = name
    row["Last Updated"] = date.today().isoformat()
    table(root, rows)
    return {"score": score, "analysis_file": name}
