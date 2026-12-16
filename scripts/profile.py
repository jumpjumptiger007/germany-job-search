"""Versioned factual profile and resumable proposal review."""
import re
from datetime import date

from storage import Invalid, dump_data, line, load_data, member, object_keys

FACT_ID = re.compile(r"F-[0-9]{4,}")
STATES = {"pending", "confirmed", "rejected", "superseded"}
STRUCTURE = {
    "name": (("value",), ()),
    "email": (("value",), ()),
    "phone": (("value",), ()),
    "location": (("value",), ()),
    "summary": (("value",), ()),
    "skill": (("value",), ()),
    "authorization": (("value",), ()),
    "experience": (("employer", "position"), ("location", "start", "end", "highlights")),
    "education": (("institution", "credential"), ("location", "start", "end", "highlights")),
    "project": (("name",), ("start", "end", "highlights")),
    "language": (("name", "level"), ("basis",)),
    "certificate": (("name",), ("issuer", "date")),
}
PREFERENCES = {
    "roles", "locations", "work_models", "employment_types", "application_languages",
    "industries", "exclusions", "notes",
}
TRANSLATABLE = {
    "location": {"value"},
    "summary": {"value"},
    "skill": {"value"},
    "experience": {"position", "location", "highlights"},
    "education": {"credential", "location", "highlights"},
    "project": {"highlights"},
    "language": {"name", "basis"},
}
PERIOD = re.compile(r"[0-9]{4}(?:-[0-9]{2}(?:-[0-9]{2})?)?")


def period(value, *, ongoing=False):
    if ongoing and value == "present":
        return value
    if not isinstance(value, str) or not PERIOD.fullmatch(value):
        raise Invalid("Use a quoted YYYY, YYYY-MM or YYYY-MM-DD date")
    date.fromisoformat(value + {4: "-01-01", 7: "-01", 10: ""}[len(value)])
    return value


def validate_proposal(proposal):
    object_keys(proposal, ("kind", "data", "source"), ("replaces", "translations"))
    kind = line(proposal["kind"], "kind")
    if kind not in STRUCTURE:
        raise Invalid("Unknown fact kind")
    data = object_keys(proposal["data"], *STRUCTURE[kind])
    source = line(proposal["source"], "source")
    result = {}
    for key, value in data.items():
        if key == "highlights":
            if not isinstance(value, list):
                raise Invalid("highlights must be a list")
            result[key] = [line(item, key) for item in value]
        elif key in {"start", "end", "date"}:
            result[key] = period(value, ongoing=key == "end")
        else:
            result[key] = line(value, key)
    if result.get("start", "") > result.get("end", "present"):
        raise Invalid("Fact start cannot follow end")
    if kind == "language" and result["level"] not in {"A1", "A2", "B1", "B2", "C1", "C2", "native", "Unknown"}:
        raise Invalid("Use a CEFR level, native or Unknown")
    if kind == "email" and not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", result["value"]):
        raise Invalid("Invalid email")
    normalized = {"kind": kind, "data": result, "source": source}
    if "translations" in proposal:
        translations = object_keys(proposal["translations"], (), ("de", "en"))
        checked = {}
        for locale, translated in translations.items():
            allowed = TRANSLATABLE.get(kind, set()) & result.keys()
            object_keys(translated, (), allowed)
            checked[locale] = {}
            for key, value in translated.items():
                if key == "highlights":
                    if not isinstance(value, list) or len(value) != len(result[key]):
                        raise Invalid("Translated highlights must correspond to the original highlights")
                    checked[locale][key] = [line(item, key) for item in value]
                else:
                    checked[locale][key] = line(value, key)
        normalized["translations"] = checked
    if "replaces" in proposal:
        target = line(proposal["replaces"], "replaces")
        if not FACT_ID.fullmatch(target):
            raise Invalid("Invalid replacement fact ID")
        normalized["replaces"] = target
    return normalized


def load_profile(root):
    path = member(root, "profile", "profile.yaml")
    profile = object_keys(load_data(path), ("schema_version", "facts"))
    if type(profile["schema_version"]) is not int or profile["schema_version"] != 1 or not isinstance(profile["facts"], list):
        raise Invalid("Invalid profile schema")
    seen = {}
    replaced = set()
    for fact in profile["facts"]:
        object_keys(fact, ("id", "status", "kind", "data", "source"), ("replaces", "translations"))
        ident = line(fact["id"], "fact ID")
        status = line(fact["status"], "fact status")
        proposal = validate_proposal({key: value for key, value in fact.items() if key not in {"id", "status"}})
        if not FACT_ID.fullmatch(ident) or ident in seen or status not in STATES:
            raise Invalid("Invalid fact ID or status")
        if target := proposal.get("replaces"):
            if target not in seen or seen[target]["kind"] != fact["kind"]:
                raise Invalid("Replacement must reference an earlier fact of the same kind")
            if status in {"confirmed", "superseded"}:
                if seen[target]["status"] != "superseded" or target in replaced:
                    raise Invalid("Invalid confirmed replacement chain")
                replaced.add(target)
        seen[ident] = fact
    return profile


def propose(root, proposals):
    profile = load_profile(root)
    if not isinstance(proposals, list) or not proposals:
        raise Invalid("Expected a non-empty list of fact proposals")
    facts = {fact["id"]: fact for fact in profile["facts"]}
    next_id = max((int(key[2:]) for key in facts), default=0) + 1
    ids = []
    for proposal in proposals:
        proposal = validate_proposal(proposal)
        if target := proposal.get("replaces"):
            if target not in facts or facts[target]["status"] != "confirmed" or facts[target]["kind"] != proposal["kind"]:
                raise Invalid("Replacement must reference a confirmed fact of the same kind")
        same = next(
            (key for key, fact in facts.items()
             if fact["status"] in {"pending", "confirmed"}
             and {k: v for k, v in fact.items() if k not in {"id", "status"}} == proposal),
            None,
        )
        if same:
            ids.append(same)
            continue
        ident = f"F-{next_id:04}"
        next_id += 1
        facts[ident] = {"id": ident, "status": "pending", **proposal}
        ids.append(ident)
    profile["facts"] = list(facts.values())
    dump_data(member(root, "profile", "profile.yaml"), profile)
    return ids


def review(root, ids, decision):
    profile = load_profile(root)
    facts = {fact["id"]: fact for fact in profile["facts"]}
    source, target = {
        "confirm": ("pending", "confirmed"),
        "reject": ("pending", "rejected"),
        "retire": ("confirmed", "superseded"),
    }[decision]
    for ident in dict.fromkeys(ids):
        if ident not in facts or facts[ident]["status"] not in {source, target}:
            raise Invalid("Each selected fact must be eligible for this decision")
        fact = facts[ident]
        if fact["status"] == target:
            continue
        if decision == "confirm" and (old := fact.get("replaces")):
            if facts[old]["status"] != "confirmed":
                raise Invalid("The fact being replaced has already changed")
            facts[old]["status"] = "superseded"
        fact["status"] = target
    dump_data(member(root, "profile", "profile.yaml"), profile)


def confirmed(root):
    return {f["id"]: f for f in load_profile(root)["facts"] if f["status"] == "confirmed"}


def validate_preferences(data):
    object_keys(data, ("schema_version",), PREFERENCES)
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise Invalid("Invalid preferences schema version")
    for key, value in data.items():
        if key == "schema_version":
            continue
        if not isinstance(value, list):
            raise Invalid(f"{key} must be a list")
        for item in value:
            line(item, key)
    return data


def preferences(root, data=None):
    path = member(root, "profile", "preferences.yaml")
    if data is not None:
        dump_data(path, validate_preferences(data))
    return validate_preferences(load_data(path))
