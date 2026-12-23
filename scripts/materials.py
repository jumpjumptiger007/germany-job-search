"""Generate versioned drafts from confirmed facts and approve reviewed PDFs."""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import date
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from uuid import uuid4

from jobs import UNKNOWN, job_dir
from profile import confirmed, load_profile
from storage import (
    ROOT, Invalid, atomic_write, copy_tree, dump_data, line, load_data, member, object_keys,
    publish, read,
)

RENDERCV = "2.8"
THEMES = ("classic", "engineeringresumes", "engineeringclassic")
LANGUAGES = ("de", "en")
VERSION_ID = re.compile(r"[a-f0-9]{32}")
SECTIONS = {
    "de": ("Profil", "Berufserfahrung", "Ausbildung", "Projekte", "Fachkenntnisse", "Sprachen", "Zertifikate"),
    "en": ("Profile", "Experience", "Education", "Projects", "Skills", "Languages", "Certificates"),
}
# RenderCV accepts executable Typst and Markdown links in ordinary content
# fields. The generated-CV workflow accepts plain text only.
MARKUP = re.compile(r"#[A-Za-z]|\$\$|[<>`\[\]\\]|RENDERCVTYPSTCOMMANDORMATH")


def renderer_path():
    path = Path(sys.executable).parent / "rendercv"
    try:
        if path.is_file() and version("rendercv") == RENDERCV:
            return path
    except PackageNotFoundError:
        pass
    return None


def plain(value):
    if MARKUP.search(value):
        raise Invalid("RenderCV automatic generation requires plain text without markup")
    # RenderCV's parser treats these characters as inline Markdown.
    return re.sub(r"([*_])", r"\\\1", value)


def rendercv_date(value):
    # RenderCV interprets a string year as January. Its integer form
    # retains the precision the candidate actually supplied.
    return int(value) if len(value) == 4 else value


def cv_document(selected, theme, language, photo):
    config = load_data(ROOT / "templates" / "rendercv" / f"{theme}-{language}.yaml")
    grouped = {kind: [] for kind in (
        "name", "email", "phone", "location", "summary", "experience", "education",
        "project", "skill", "language", "certificate", "authorization",
    )}
    for fact in selected:
        grouped[fact["kind"]].append({**fact["data"], **fact.get("translations", {}).get(language, {})})
    if len(grouped["name"]) != 1:
        raise Invalid("Select exactly one confirmed name for the CV")
    cv = {"name": plain(grouped["name"][0]["value"])}
    for key in ("email", "phone", "location"):
        if len(grouped[key]) > 1:
            raise Invalid(f"Select at most one {key} for the CV")
        if grouped[key]:
            value = grouped[key][0]["value"]
            if key == "email":
                plain(value)
            cv[key] = plain(value) if key == "location" else value
    if photo:
        cv["photo"] = photo
    groups = []
    groups.append([plain(item["value"]) for item in grouped["summary"]])
    for kind in ("experience", "education", "project"):
        entries = []
        order = sorted(
            grouped[kind], key=lambda item: (item.get("end", item.get("start", "")), item.get("start", "")),
            reverse=True,
        )
        for item in order:
            fields = {
                "experience": {"company": "employer", "position": "position"},
                "education": {"institution": "institution", "area": "credential"},
                "project": {"name": "name"},
            }[kind]
            entry = {key: plain(item[source]) for key, source in fields.items()}
            if "location" in item:
                entry["location"] = plain(item["location"])
            if item.get("start") and item.get("end"):
                entry["start_date"], entry["end_date"] = map(rendercv_date, (item["start"], item["end"]))
            elif "start" in item:
                entry["date"] = rendercv_date(item["start"])
            elif "end" in item:
                entry["date"] = rendercv_date(item["end"])
            if item.get("highlights"):
                entry["highlights"] = [plain(text) for text in item["highlights"]]
            entries.append(entry)
        groups.append(entries)
    groups.append([plain(item["value"]) for item in grouped["skill"]])
    native = "Muttersprache" if language == "de" else "Native"
    languages = []
    for item in grouped["language"]:
        if item["level"] == UNKNOWN:
            continue
        label = native if item["level"] == "native" else item["level"]
        details = f"{label} ({item['basis']})" if item.get("basis") else label
        languages.append({"label": plain(item["name"]), "details": plain(details)})
    groups.append(languages)
    groups.append([
        plain(", ".join(item[key] for key in ("name", "issuer", "date") if key in item))
        for item in grouped["certificate"]
    ])
    cv["sections"] = {name: group for name, group in zip(SECTIONS[language], groups) if group}
    return {"cv": cv, **config}


def letter_data(plan, facts, row, language, cv):
    object_keys(plan, ("salutation", "paragraphs"))
    if not isinstance(plan["paragraphs"], list) or not plan["paragraphs"]:
        raise Invalid("Provide at least one letter paragraph")
    paragraphs, references = [], set()
    for para in plan["paragraphs"]:
        object_keys(para, ("text", "fact_ids"))
        paragraphs.append(line(para["text"], "letter paragraph"))
        ids = para["fact_ids"]
        if not isinstance(ids, list) or any(not isinstance(ident, str) or ident not in facts for ident in ids):
            raise Invalid("Letter references must identify confirmed facts")
        references.update(ids)
    if not references:
        raise Invalid("Cite at least one confirmed professional fact for the letter")
    is_de = language == "de"
    contact = "  |  ".join(cv[key] for key in ("location", "email", "phone") if key in cv)
    return {
        "language": language,
        "sender": cv["name"],
        "contact": contact,
        "company": row["Company"],
        "date": date.today().strftime("%d.%m.%Y" if is_de else "%Y-%m-%d"),
        "subject": ("Bewerbung für " if is_de else "Application for ") + row["Position"],
        "salutation": line(plan["salutation"], "salutation"),
        "paragraphs": paragraphs,
        "closing": "Mit freundlichen Grüßen" if is_de else "Kind regards",
    }, references


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_analysis_facts(root, row, facts):
    path = member(job_dir(root, row["Job ID"]), row["Analysis File"])
    referenced = set(re.findall(r"^  - Candidate facts: (F-[0-9]{4,}(?:, F-[0-9]{4,})*)$", read(path), re.M))
    ids = {ident for group in referenced for ident in group.split(", ")}
    if not ids <= facts.keys():
        raise Invalid("A fact used by the current analysis was retired. Re-evaluate the job first")
    return ids


def materials_dir(root, row):
    return member(job_dir(root, row["Job ID"]), "materials") if row else member(root, "materials")


def render_cv(staging, renderer):
    result = subprocess.run(
        [str(renderer), "render", "rendercv.yaml", "--typst-path", "resume.typ", "--pdf-path", "resume.pdf",
         "-nomd", "-nopng", "--quiet"],
        cwd=staging, capture_output=True, timeout=120, check=False,
    )
    if result.returncode or not (staging / "resume.pdf").is_file():
        raise Invalid("RenderCV failed. Check confirmed contact values and the selected theme")
    (staging / "resume.typ").unlink()


def render_letter(staging):
    import typst
    try:
        pdf = typst.compile(staging / "letter.typ", root=staging)
    except typst.TypstError as exc:
        raise Invalid("Cover letter rendering failed") from exc
    atomic_write(staging / "cover-letter.pdf", pdf)


def cv_selection(root, requested_ids):
    profile = load_profile(root)["facts"]
    facts = {fact["id"]: fact for fact in profile if fact["status"] == "confirmed"}
    ids = list(dict.fromkeys(requested_ids or facts))
    if any(ident not in facts for ident in ids):
        raise Invalid("The CV can use only confirmed fact IDs")
    selected = [facts[ident] for ident in ids]
    return profile, facts, selected


def cv_coverage(profile, selected):
    kinds = ("name", "email", "phone", "location", "summary", "experience",
             "education", "project", "skill", "language", "certificate")
    inventory = Counter((fact["kind"], fact["status"]) for fact in profile)
    included = Counter(
        fact["kind"] for fact in selected
        if not (fact["kind"] == "language" and fact["data"]["level"] == UNKNOWN)
    )
    return {
        kind: {
            "confirmed": inventory[kind, "confirmed"],
            "pending": inventory[kind, "pending"],
            "included": included[kind],
        }
        for kind in kinds
    }


def create(root, row, args, plan):
    if row and row["Analysis File"] == UNKNOWN:
        raise Invalid("Evaluate the job before creating tailored materials")
    if row and not args.facts:
        raise Invalid("Select confirmed fact IDs for the tailored CV")
    profile, facts, selected = cv_selection(root, args.facts)
    analysis_facts = validate_analysis_facts(root, row, facts) if row else set()
    photo = None
    if args.photo:
        path = member(root, "profile", "documents", args.photo)
        suffix = path.suffix.lower()
        if suffix not in {".jpg", ".jpeg", ".png"} or not path.is_file():
            raise Invalid("Choose a local JPEG or PNG in profile/documents")
        photo = "photo" + suffix
    document = cv_document(selected, args.theme, args.language, photo)
    renderer = renderer_path() if not args.source_only else None
    if not renderer and not args.source_only:
        raise Invalid("Install the pinned RenderCV environment or use --source-only")
    if renderer and "email" in document["cv"]:
        # RenderCV 2.8 uses the same offline validator for a single address.
        from pydantic import EmailStr, TypeAdapter, ValidationError

        try:
            TypeAdapter(EmailStr).validate_python(document["cv"]["email"])
        except ValidationError:
            raise Invalid("RenderCV rejected the selected email address. "
                          "Confirm a corrected address or omit the email from this draft") from None
    directory = materials_dir(root, row)
    ident = uuid4().hex
    target = member(directory, f"draft-{ident}")
    evidence = {fact["id"] for fact in selected} | analysis_facts
    with tempfile.TemporaryDirectory(prefix=".material-", dir=directory) as tmp:
        stage = Path(tmp)
        dump_data(stage / "rendercv.yaml", document)
        if photo:
            copy_tree(path, stage / photo)
        if renderer:
            render_cv(stage, renderer)
        if plan is not None:
            data, letter_facts = letter_data(plan, facts, row, args.language, document["cv"])
            evidence.update(letter_facts)
            atomic_write(stage / "letter.json", json.dumps(data, ensure_ascii=False, indent=2) + "\n")
            copy_tree(ROOT / "templates" / "letter.typ", stage / "letter.typ")
            if renderer:
                render_letter(stage)
        if row:
            checks = (
                ("Anzeigentext und Bewerbungsfrist prüfen", "Anschreiben und Lebenslauf freigeben",
                 "Geforderte Zeugnisse und Bescheinigungen auswählen", "Bewerbung selbst einreichen und Datum erfassen")
                if args.language == "de" else
                ("Check the original posting and deadline", "Review the CV and any cover letter",
                 "Select the requested certificates and references", "Submit yourself and record the confirmed date")
            )
            atomic_write(stage / "checklist.md", "# " + ("Bewerbungscheckliste" if args.language == "de"
                                                         else "Application checklist") + "\n\n"
                         + "\n".join(f"- [ ] {item}" for item in checks) + "\n")
        manifest = {
            "schema_version": 1, "id": ident, "job_id": row["Job ID"] if row else None,
            "analysis_file": row["Analysis File"] if row else None, "fact_ids": sorted(evidence),
            "fact_sha256": {
                key: hashlib.sha256(json.dumps(facts[key], sort_keys=True).encode()).hexdigest()
                for key in sorted(evidence)
            },
            "files": {p.name: digest(p) for p in sorted(stage.iterdir()) if p.is_file()},
        }
        atomic_write(stage / "manifest.json", json.dumps(manifest, indent=2) + "\n")
        checksum = digest(stage / "manifest.json")
        publish(stage, target)
    return {
        "draft_id": ident, "manifest_sha256": checksum, "directory": str(target),
        "cv_coverage": cv_coverage(profile, selected),
    }


def verify_rendered_package(source, row, ident, facts):
    manifest = json.loads(read(member(source, "manifest.json")))
    object_keys(manifest, ("schema_version", "id", "job_id", "analysis_file", "fact_ids", "fact_sha256", "files"))
    if manifest["id"] != ident or manifest["job_id"] != (row["Job ID"] if row else None):
        raise Invalid("Draft does not belong to this job")
    if row and row["Analysis File"] != manifest["analysis_file"]:
        raise Invalid("A newer analysis exists. Generate a new draft")
    for key in manifest["fact_ids"]:
        if key not in facts or hashlib.sha256(json.dumps(facts[key], sort_keys=True).encode()).hexdigest() != manifest["fact_sha256"][key]:
            raise Invalid("A fact used by the draft has changed. Generate a new draft")
    files = manifest["files"]
    allowed = {"rendercv.yaml", "resume.pdf", "checklist.md", "letter.json", "letter.typ",
               "cover-letter.pdf", "photo.jpg", "photo.jpeg", "photo.png"}
    if not isinstance(files, dict) or files.keys() - allowed or "resume.pdf" not in files or ("letter.json" in files and "cover-letter.pdf" not in files):
        raise Invalid("A complete rendered PDF draft is required for approval")
    for name, expected in files.items():
        path = member(source, name)
        if digest(path) != expected or (name.endswith(".pdf") and not path.read_bytes().startswith(b"%PDF-")):
            raise Invalid("Draft files changed or contain an invalid PDF")
    return files


def approve(root, row, ident, checksum):
    if not VERSION_ID.fullmatch(ident):
        raise Invalid("Invalid draft ID")
    directory = materials_dir(root, row)
    source = member(directory, f"draft-{ident}")
    target = member(directory, f"final-{ident}")
    manifest_path = member(source, "manifest.json")
    if digest(manifest_path) != checksum:
        raise Invalid("Manifest changed or does not match the reviewed draft")
    files = verify_rendered_package(source, row, ident, confirmed(root))
    with tempfile.TemporaryDirectory(prefix=".material-", dir=directory) as tmp:
        stage = Path(tmp)
        for name in files:
            copy_tree(member(source, name), stage / name)
        copy_tree(manifest_path, stage / "manifest.json")
        publish(stage, target)
    return {"directory": str(target)}
