import csv
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from arbeitnow_import import normalize
from materials import LANGUAGES, THEMES, renderer_path
from storage import dump_data, locked


class Workflow(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name).resolve()
        self.workspace = self.directory / "Private jobs"
        self.examples = ROOT / "examples"
        self.cli("init")

    def cli(self, *args, fail=None):
        with_workspace = [sys.executable, ROOT / "scripts/job_search.py", "--workspace", self.workspace, *args]
        result = subprocess.run(with_workspace, capture_output=True, encoding="utf-8", timeout=140)
        if fail is not None:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(fail, result.stderr)
            return result
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def input(self, filename, data):
        path = self.directory / filename
        dump_data(path, data)
        return path

    def job(self, *args, url="https://careers.example.com/jobs/1?utm_medium=test", jd=True):
        return self.cli(
            "job-add", "--company", 'Münchner Musterwerke, "Nord"', "--position", "Data Engineer",
            "--location", "München", "--source", "Fixture", "--original-url", url,
            *(["--description", self.examples / "job-description.md"] if jd else []), *args,
        )

    def facts(self):
        for file in ("profile-interview.yaml", "profile-from-cv.yaml"):
            ids = self.cli("profile-propose", self.examples / file)["fact_ids"]
            self.cli("profile-review", "confirm", *ids, "--confirmed")

    def evaluate(self, ident):
        return self.cli("analyze", ident, self.examples / "job-analysis.yaml")

    def test_onboard_resume_and_confirm_cv_proposals(self):
        self.assertFalse(self.cli("init")["created"])
        self.assertEqual(self.workspace.stat().st_mode & 0o777, 0o700)
        ids = self.cli("profile-propose", self.examples / "profile-interview.yaml")["fact_ids"]
        self.assertEqual(ids, ["F-0001", "F-0002", "F-0003"])
        self.assertEqual(self.cli("profile-propose", self.examples / "profile-interview.yaml")["fact_ids"], ids)
        self.cli("profile-review", "confirm", *ids, fail="--confirmed")
        self.cli("profile-review", "confirm", *ids, "--confirmed")
        extra = self.cli("profile-propose", self.examples / "profile-from-cv.yaml")["fact_ids"]
        self.assertEqual(extra[0], "F-0004")
        resumed = self.cli("profile-show")["facts"]
        self.assertEqual([entry["status"] for entry in resumed], ["confirmed"] * 3 + ["pending"] * 7)
        self.assertEqual(resumed[3]["source"], "Fictional CV page 1")
        self.cli("draft", "--language", "de", "--facts", *ids, extra[0], "--source-only", fail="only confirmed")
        self.cli("profile-review", "confirm", *extra, "--confirmed")
        self.cli("preferences-set", self.examples / "preferences.yaml")
        self.assertEqual(self.cli("preferences-show")["locations"], ["München", "Bayern"])
        correction = self.input("correction.yaml", [
            {"kind": "name", "data": {"value": "Mira Beispielstern-Kiesel"}, "source": "Fictional correction",
             "replaces": "F-0001"}
        ])
        revised = self.cli("profile-propose", correction)["fact_ids"]
        self.cli("profile-review", "confirm", *revised, "--confirmed")
        self.assertEqual(self.cli("profile-show")["facts"][0]["status"], "superseded")

    def test_csv_quotes_newline_unicode_and_formula_cells(self):
        notes = '  =1+1\n"Grüße, Berlin"; München'
        row = self.job("--notes", notes)
        directory = self.workspace / "jobs"
        path = directory / "jobs.csv"
        with path.open(newline="") as stream:
            record = next(csv.DictReader(stream))
        self.assertEqual(record["Notes"], "'" + notes)
        self.assertEqual(self.cli("job-show", row["job_id"])["Notes"], notes)
        self.assertEqual(len(self.cli("job-list", "--query", "MÜNCHEN")), 1)
        self.job("--notes", "'literal", url="https://careers.example.com/jobs/2")
        self.assertEqual(self.cli("job-show", "JOB-0002")["Notes"], "'literal")
        original = path.read_text()
        path.write_text(original.replace("''literal", "=1+1"))
        self.cli("validate", fail="Unsafe unescaped CSV cell")

    def test_dupe_and_identity_unknowns(self):
        self.assertEqual(self.job()["job_id"], "JOB-0001")
        found = self.job(url="https://CAREERS.example.com:443/jobs/1#details")
        self.assertEqual(found, {"result": "duplicate_url", "job_id": "JOB-0001"})
        found = self.job(url="https://careers.example.com/jobs/1?requisition=2")
        self.assertEqual(found["possible_duplicates"], ["JOB-0001"])
        self.assertEqual(found["job_id"], "JOB-0002")
        self.assertEqual(self.cli("normalize-url", "https://example.com/#/jobs/004")["url"],
                         "https://example.com/#/jobs/004")
        self.assertEqual(self.job(url="Unknown")["job_id"], "JOB-0003")
        self.assertEqual(self.job(url="Unknown")["job_id"], "JOB-0004")

    def test_pasted_job_fallback_and_enrich(self):
        ident = self.cli("job-add", "--company", "Unknown", "--position", "Unknown",
                         "--source", "Pasted by user")["job_id"]
        row = self.cli("job-show", ident)
        self.assertEqual((row["Posting Date"], row["Verification"]), ("Unknown", "Unknown"))
        self.cli("analyze", ident, self.examples / "job-analysis.yaml", fail="substantive")
        self.cli("job-enrich", ident, "--verification", "unverified",
                 "--company", "Fiktive Firma", "--position", "Data Engineer",
                 "--description", self.examples / "job-description.md")
        self.assertEqual(self.cli("job-show", ident)["Company"], "Fiktive Firma")
        self.assertIn("Datenpipelines", (self.workspace / "jobs" / ident / "description.md").read_text())

    def test_status_confirmation_and_dates(self):
        ident = self.job()["job_id"]
        self.cli("job-status", ident, "APPLIED", fail="--confirmed")
        self.cli("job-status", ident, "APPLIED", "--confirmed", fail="application date")
        self.cli("job-status", ident, "APPLIED", "--confirmed", "--application-date", "2025-01-03")
        row = self.cli("job-status", ident, "INTERVIEW", "--confirmed")
        self.assertEqual(row["Application Date"], "2025-01-03")
        self.assertEqual(self.cli("job-list", "--status", "INTERVIEW")[0]["Job ID"], ident)
        self.cli("job-status", ident, "DISCOVERED", "--confirmed", fail="Invalid status transition")
        self.cli("job-status", ident, "INTERVIEW", "--confirmed", "--application-date", "2025-01-04",
                 fail="already recorded")

    def test_analysis_rejects_bad_evidence_and_preserves_history(self):
        ident = self.job()["job_id"]
        self.cli("analyze", ident, self.examples / "job-analysis.yaml", fail="Confirm candidate facts")
        self.facts()
        analysis = self.evaluate(ident)
        self.assertEqual(analysis["score"], "4.2")
        path = self.workspace / "jobs" / ident / analysis["analysis_file"]
        self.assertIn("F-0007", path.read_text())
        data = {"requirements": [{"category": "work-authorization", "quote": "Datenpipelines in Python",
                                   "priority": "required", "outcome": "met",
                                   "fact_ids": ["F-0003"], "reason": "Fixture"}],
                "uncertainties": [], "recommendation": "Review"}
        self.cli("analyze", ident, self.input("analysis.yaml", data), fail="requires a confirmed self-report")
        data["requirements"][0]["category"] = "core"
        data["requirements"][0]["quote"] = "Never contained"
        self.cli("analyze", ident, self.input("analysis.yaml", data), fail="grounded in a quote")
        data["requirements"][0]["quote"] = "Datenpipelines in Python"
        data["requirements"][0]["fact_ids"] = ["F-0999"]
        self.cli("analyze", ident, self.input("analysis.yaml", data), fail="confirmed fact")
        data["requirements"][0]["fact_ids"] = ["F-0003"]
        changed = self.cli("analyze", ident, self.input("analysis.yaml", data))
        self.assertNotEqual(changed["analysis_file"], analysis["analysis_file"])
        self.assertTrue(path.is_file())
        self.cli("profile-review", "retire", "F-0003", "--confirmed")
        self.cli("draft", "--job-id", ident, "--language", "en", "--facts", "F-0001", "--source-only",
                 fail="Re-evaluate")

    def test_automatic_scoring_requires_evidence_and_dashboard_explains_outcomes(self):
        description = self.directory / "priority-job.md"
        description.write_text("Erfahrung mit Datenpipelines in Python und SQL.\n"
                               "Deutsch C1 oder vergleichbare Sprachkenntnisse erforderlich.\n"
                               "Erfahrung mit <Cloud Data Warehouses> wünschenswert.\n")
        job_id = self.job("--description", description, "--verification", "employer-verified", jd=False)["job_id"]
        payload = {
            "recommendation": "Review the language requirement.", "uncertainties": [],
            "requirements": [
                {"category": "core", "quote": "Erfahrung mit Datenpipelines in Python und SQL.",
                 "priority": "required", "outcome": "met", "fact_ids": ["F-0003"],
                 "reason": "Confirmed pipeline work uses both technologies."},
                {"category": "language", "quote": "Deutsch C1 oder vergleichbare Sprachkenntnisse erforderlich.",
                 "priority": "required", "outcome": "unknown", "fact_ids": [],
                 "reason": "The evaluation has not established the language level."},
                {"category": "core", "quote": "Erfahrung mit <Cloud Data Warehouses> wünschenswert.",
                 "priority": "preferred", "outcome": "unknown", "fact_ids": [],
                 "reason": "No confirmed cloud experience is available."},
            ],
        }
        request = self.input("priority.yaml", payload)
        self.cli("analyze", job_id, request, "--automatic", fail="Confirm candidate facts")
        self.facts()
        self.cli("analyze", job_id, request, "--automatic", fail="all other required criteria")
        self.assertEqual(self.cli("job-show", job_id)["Match Score"], "Unknown")
        self.assertEqual(list((self.workspace / "jobs" / job_id).glob("analysis-*.md")), [])

        language = payload["requirements"][1]
        language.update(outcome="gap", reason="Confirmed B2 self-assessment is below C1.")
        self.cli("analyze", job_id, self.input("priority.yaml", payload), fail="gap must cite confirmed evidence")
        language["fact_ids"] = ["F-0007"]
        request = self.input("priority.yaml", payload)
        unverified = self.job("--description", description, url="https://careers.example.com/jobs/2", jd=False)["job_id"]
        self.cli("analyze", unverified, request, "--automatic", fail="verified, unscored job")
        no_url = self.job("--description", description, "--verification", "listing-verified",
                          url="Unknown", jd=False)["job_id"]
        self.cli("analyze", no_url, request, "--automatic", fail="verified, unscored job")
        result = self.cli("analyze", job_id, request, "--automatic")
        self.assertEqual(result["score"], "2.6")
        self.cli("analyze", job_id, request, "--automatic", fail="verified, unscored job")
        report = Path(self.cli("dashboard")["dashboard"]).read_text()
        self.assertIn("Review gaps in required criteria", report)
        self.assertIn("Identified gaps</span> (1)</summary><ul><li>Deutsch C1", report)
        self.assertIn("Insufficient evidence</span> (1)</summary><ul><li>Erfahrung mit &lt;Cloud Data Warehouses&gt;", report)
        self.assertNotIn("<Cloud Data Warehouses>", report)

    def test_workspace_lock_and_unindexed_id_reservation(self):
        before = (self.workspace / "jobs/jobs.csv").read_bytes()
        with locked(self.workspace, exclusive=True):
            self.cli("job-list", fail="Workspace is busy")
            self.cli("job-add", "--company", "Fixture", "--position", "Fixture", "--source", "Fixture",
                     fail="Workspace is busy")
        self.assertEqual(before, (self.workspace / "jobs/jobs.csv").read_bytes())
        (self.workspace / "jobs/JOB-0007").mkdir()
        self.assertEqual(self.cli("validate")["unindexed_job_directories"], ["JOB-0007"])
        self.assertEqual(self.job()["job_id"], "JOB-0008")

    def test_dashboard_escape_and_backups(self):
        ident = self.job("--company", "<script>document.body.innerText=99</script>", "--source", "%%ROWS%%")["job_id"]
        data = Path(self.cli("dashboard")["dashboard"]).read_text()
        self.assertIn("&lt;script&gt;document.body.innerText=99&lt;/script&gt;", data)
        self.assertNotIn("<script>document.body", data)
        self.assertIn("%%ROWS%%", data)
        self.assertIn(f"../jobs/{ident}/description.md", data)
        snapshot = Path(self.cli("backup")["snapshot"])
        filepath = self.workspace / "jobs/jobs.csv"
        expected = filepath.read_bytes()
        target = self.directory / "restored"
        self.cli("restore", snapshot, "--to", target)
        self.assertEqual((target / "jobs/jobs.csv").read_bytes(), expected)
        self.assertFalse((snapshot / "reports").exists())
        self.assertFalse((snapshot / "backups").exists())
        self.cli("restore", snapshot, "--to", self.workspace, fail="new workspace path")
        self.assertEqual(filepath.read_bytes(), expected)
        snapshot_description = snapshot / "jobs" / ident / "description.md"
        snapshot_description.write_text("changed")
        self.cli("restore", snapshot, "--to", self.directory / "corrupt", fail="Snapshot checksum")
        self.assertFalse((self.directory / "corrupt").exists())

    def test_dashboard_highlights_new_jobs_and_discovery_notes(self):
        existing = self.job()["job_id"]
        self.cli("job-status", existing, "REVIEWING", "--confirmed")
        duplicate = self.job(url="https://careers.example.com/jobs/1#section")
        self.assertEqual(duplicate, {"result": "duplicate_url", "job_id": existing})
        added = self.job("--notes", "SQL <projects>\nChecked today", "--verification", "employer-verified",
                         url="https://careers.example.com/jobs/2")["job_id"]
        index = self.workspace / "jobs/jobs.csv"
        expected = index.read_bytes()
        report = Path(self.cli("dashboard", "--new-jobs", added)["dashboard"])
        html = report.read_text()
        self.assertIn("New in latest search</span> (1)", html)
        self.assertIn('data-status="DISCOVERED" data-new="true"', html)
        self.assertIn('data-status="REVIEWING" data-new="false"', html)
        self.assertIn("SQL &lt;projects&gt;\nChecked today", html)
        self.assertIn("Unscored", html)
        self.assertLess(html.index(added), html.index(existing))
        self.cli("dashboard", "--new-jobs", "JOB-9999", fail="Unknown Job ID")
        self.assertEqual(report.read_text(), html)
        self.cli("dashboard")
        self.assertEqual(report.read_text(), html)
        self.assertEqual(index.read_bytes(), expected)
        self.cli("job-status", added, "REVIEWING", "--confirmed")
        updated = index.read_bytes()
        self.cli("dashboard")
        self.assertIn('data-status="REVIEWING" data-new="true"', report.read_text())
        self.cli("dashboard", "--new-jobs")
        self.cli("dashboard")
        self.assertIn('<label class="recent" hidden>', report.read_text())
        self.assertNotIn('data-new="true"', report.read_text())
        self.assertEqual(index.read_bytes(), updated)
        self.assertEqual(self.cli("job-show", added)["Status"], "REVIEWING")

    def test_dashboard_next_steps_are_derived_without_updating_jobs(self):
        report = Path(self.cli("dashboard")["dashboard"])
        self.assertIn('<p id="empty" data-ui-empty>No jobs tracked yet.', report.read_text())
        missing = self.job(jd=False)["job_id"]
        ready_for_analysis = self.job(url="https://careers.example.com/jobs/2")["job_id"]
        closed = self.job("--verification", "closed", url="https://careers.example.com/jobs/3")["job_id"]
        self.cli("dashboard")
        self.assertIn(">Confirm relevant profile facts</span>", report.read_text())
        self.facts()
        self.cli("dashboard")
        self.assertIn(">Assess the match</span>", report.read_text())
        self.evaluate(ready_for_analysis)
        self.cli("job-status", closed, "APPLIED", "--application-date", "2025-01-03", "--confirmed")
        index = self.workspace / "jobs/jobs.csv"
        expected = index.read_bytes()
        self.cli("dashboard")
        html = report.read_text()
        for expected_step in ("Add the full job description", "Prepare application materials", "Track the application"):
            self.assertIn(f">{expected_step}</span>", html)
        self.assertEqual(index.read_bytes(), expected)
        self.assertEqual(self.cli("job-show", missing)["Status"], "DISCOVERED")
        self.cli("profile-review", "retire", "F-0003", "--confirmed")
        self.cli("dashboard")
        self.assertIn(">Update the match assessment</span>", report.read_text())

    def test_dashboard_inline_uses_saved_jobs_without_exposing_private_details(self):
        paths = self.cli("dashboard", "--inline")
        standalone = Path(paths["dashboard"])
        inline = Path(paths["inline_dashboard"])
        preview = Path(paths["browser_preview"])
        self.assertEqual(inline.suffix, ".fragment")
        self.assertIn("<!doctype html>", standalone.read_text())
        self.assertIn("<!doctype html>", preview.read_text())
        self.assertIn('<p id="gjs-inline-empty" data-ui-empty>No jobs tracked yet.', preview.read_text())
        self.assertNotRegex(preview.read_text(), r"%%[A-Z_]+%%")
        self.assertIn('<p id="gjs-inline-empty" data-ui-empty>No jobs tracked yet.', inline.read_text())
        self.assertNotIn("<article", inline.read_text())
        ident = self.job("--notes", "Confidential test note", "--company", "Fictional & <Co>")["job_id"]
        index = self.workspace / "jobs/jobs.csv"
        expected = index.read_bytes()
        self.cli("dashboard", "--inline", "--new-jobs", ident)
        fragment = inline.read_text()
        self.assertTrue(fragment.startswith('<section id="gjs-inline-dashboard"'))
        self.assertNotIn("<!doctype html>", fragment)
        self.assertIn("Fictional &amp; &lt;Co&gt;", fragment)
        self.assertIn('data-status="DISCOVERED" data-new="true"', fragment)
        self.assertIn('href="https://careers.example.com/jobs/1" target="_blank"', fragment)
        self.assertNotIn("Confidential test note", fragment)
        self.assertNotIn("../jobs/", fragment)
        self.assertIn(fragment, preview.read_text())
        self.assertNotRegex(preview.read_text(), r"%%[A-Z_]+%%")
        self.assertEqual(index.read_bytes(), expected)

    def test_dashboard_queues_follow_current_state_in_both_bilingual_views(self):
        review = self.job(jd=False)["job_id"]
        active = self.job(url="https://careers.example.com/jobs/2")["job_id"]
        self.cli("job-status", active, "APPLIED", "--application-date", "2025-01-03", "--confirmed")
        outputs = self.cli("dashboard", "--inline", "--new-jobs", review)
        for key in ("dashboard", "browser_preview"):
            document = Path(outputs[key]).read_text()
            self.assertIn('<option value="de">Deutsch</option>', document)
            self.assertIn('"Needs attention": "Handlungsbedarf"', document)
            self.assertIn(f'data-job-id="{review}" data-status="DISCOVERED" data-new="true" data-queue="review"', document)
            self.assertIn(f'data-job-id="{active}" data-status="APPLIED" data-new="false" data-queue="active"', document)
            self.assertIn('data-queue-filter="review" aria-pressed="false"><span data-ui-text="Review">Review</span> <strong>1</strong>', document)
            self.assertNotRegex(document, r"%%[A-Z_]+%%")

    def test_private_paths_symlinks_hardlinks_and_unsafe_urls(self):
        tree = self.directory / "checkout"
        tree.mkdir()
        (tree / ".git").mkdir()
        self.cli("--workspace", tree / "private", "init", fail="outside any Git")
        self.assertFalse((tree / "private").exists())
        self.cli("--workspace", ROOT / "simulated-private", "init", fail="outside any Git")
        self.assertFalse((ROOT / "simulated-private").exists())
        self.cli("job-add", "--company", "Fixture", "--position", "Fixture",
                 "--source", "Fixture", "--original-url", "javascript:alert(1)", fail="HTTP(S)")
        self.job()
        csv_path = self.workspace / "jobs/jobs.csv"
        external = self.directory / "external.csv"
        shutil.copyfile(csv_path, external)
        csv_path.unlink()
        csv_path.symlink_to(external)
        self.cli("job-list", fail="Unexpected link")
        csv_path.unlink()
        os.link(external, csv_path)
        self.cli("job-list", fail="Unexpected link")
        csv_path.unlink()
        shutil.copyfile(external, csv_path)
        (self.workspace / "profile/documents/evil.pdf").symlink_to(external)
        self.cli("backup", fail="Unexpected link")

    def test_yaml_unsafe_and_duplicate_keys(self):
        bad = self.directory / "bad.yaml"
        for text, error in (
            ("!!python/object/apply:os.system ['touch bad']", "Invalid or unsupported"),
            ("schema_version: 1\nschema_version: 1", "unique strings"),
            ("schema_version: 1\nnotes: &self [*self]", "aliases and anchors"),
        ):
            bad.write_text(text)
            self.cli("preferences-set", bad, fail=error)

    def test_local_provider_does_not_execute_markup(self):
        a = {
            "company_name": "Münchener Übung", "title": "Engineer", "location": "München",
            "url": "https://example.org/jobs/1", "created_at": 1767225600,
            "description": '<p>Python &amp; SQL</p><script>doNotExecute()</script>',
        }
        records = normalize({"data": [a, a, {**a, "url": "javascript:alert(1)"}, None]})
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["description"], "Python & SQL")
        self.assertEqual(records[0]["posting_date"], "2026-01-01")
        self.assertEqual(records[0]["verification"], "unverified")

    def test_source_only_preset_and_no_finalization_without_render(self):
        self.facts()
        result = self.cli("draft", "--language", "en", "--theme", "engineeringclassic", "--source-only")
        src = Path(result["directory"]) / "rendercv.yaml"
        content = src.read_text()
        self.assertIn("engineeringclassic", content)
        self.assertIn("date: 2022", content)
        self.assertIn("Developed data pipelines with Python and SQL.", content)
        self.assertIn("B2 (Self-assessment)", content)
        self.cli("approve", result["draft_id"], result["manifest_sha256"], "--confirmed",
                 fail="complete rendered PDF")
        self.assertEqual(self.cli("job-list"), [])

    def test_rendercv_does_not_accept_candidate_markup(self):
        ident = self.cli("profile-propose", self.input("name.yaml", [
            {"kind": "name", "data": {"value": "#read(test.txt)"}, "source": "Fictional plain input"}
        ]))["fact_ids"][0]
        self.cli("profile-review", "confirm", ident, "--confirmed")
        self.cli("draft", "--language", "de", "--source-only", fail="plain text without markup")

    def test_cv_coverage_distinguishes_pending_facts_and_selected_content(self):
        source = "Fictional imported CV"
        name, role, skill, language = self.cli("profile-propose", self.input("coverage.yaml", [
            {"kind": "name", "data": {"value": "Fictional Person"}, "source": source},
            {"kind": "experience", "data": {"employer": "Example Studio", "position": "Analyst"}, "source": source},
            {"kind": "skill", "data": {"value": "SQL"}, "source": source},
            {"kind": "language", "data": {"name": "English", "level": "Unknown"}, "source": source},
        ]))["fact_ids"]
        self.cli("profile-review", "confirm", name, role, language, "--confirmed")
        initial = self.cli("cv-coverage")
        self.assertEqual(initial["experience"], {"confirmed": 1, "pending": 0, "included": 1})
        self.assertEqual(initial["skill"], {"confirmed": 0, "pending": 1, "included": 0})
        self.assertEqual(initial["language"], {"confirmed": 1, "pending": 0, "included": 0})
        self.cli("cv-coverage", "--facts", name, skill, fail="only confirmed")
        draft = self.cli("draft", "--language", "de", "--source-only")
        self.assertEqual(draft["cv_coverage"], initial)
        self.assertNotIn("SQL", (Path(draft["directory"]) / "rendercv.yaml").read_text())

        self.cli("profile-review", "confirm", skill, "--confirmed")
        limited = self.cli("cv-coverage", "--facts", name, role)
        self.assertEqual(limited["skill"], {"confirmed": 1, "pending": 0, "included": 0})
        full = self.cli("draft", "--language", "de", "--source-only")
        self.assertEqual(full["cv_coverage"]["skill"]["included"], 1)
        self.assertIn("SQL", (Path(full["directory"]) / "rendercv.yaml").read_text())

    @unittest.skipUnless(renderer_path(), "Optional pinned RenderCV environment is unavailable")
    def test_rendercv_email_error_and_complete_german_package(self):
        self.facts()
        ident = self.job()["job_id"]
        self.evaluate(ident)
        proposal = {"kind": "email", "data": {"value": "mira.beispielstern@example.test"}, "source": "Fictional CV"}
        old = self.cli("profile-propose", self.input("email.yaml", [proposal]))["fact_ids"][0]
        self.cli("profile-review", "confirm", old, "--confirmed")
        args = ("draft", "--job-id", ident, "--language", "de", "--letter", self.examples / "letter-de.yaml")
        selected = [f"F-{n:04}" for n in range(1, 11)]
        failed = self.cli(*args, "--facts", *selected, old, fail="RenderCV rejected the selected email address")
        self.assertNotIn(proposal["data"]["value"], failed.stderr + failed.stdout)
        self.assertEqual(list((self.workspace / "jobs" / ident / "materials").iterdir()), [])

        valid = "mira.beispielstern@example.com"
        replacement = {**proposal, "data": {"value": valid}, "replaces": old}
        email = self.cli("profile-propose", self.input("email.yaml", [replacement]))["fact_ids"][0]
        self.cli("profile-review", "confirm", email, "--confirmed")
        draft = self.cli(*args, "--facts", *selected, email)
        directory = Path(draft["directory"])
        self.assertEqual(draft["cv_coverage"]["email"]["included"], 1)
        self.assertIn(valid, (directory / "rendercv.yaml").read_text())
        self.assertIn(valid, (directory / "letter.json").read_text())
        report = Path(self.cli("dashboard")["dashboard"])
        self.assertIn(">Review the draft PDFs</span>", report.read_text())
        approved = self.cli("approve", draft["draft_id"], draft["manifest_sha256"], "--job-id", ident, "--confirmed")
        self.cli("dashboard")
        self.assertIn(">Apply manually on the employer site</span>", report.read_text())
        self.assertEqual(self.cli("job-show", ident)["Status"], "DISCOVERED")
        for pdf in ("resume.pdf", "cover-letter.pdf"):
            data = (Path(approved["directory"]) / pdf).read_bytes()
            self.assertTrue(data.startswith(b"%PDF-"))
            self.assertEqual(data, (directory / pdf).read_bytes())
        self.cli("profile-review", "retire", email, "--confirmed")
        self.cli("dashboard")
        self.assertIn(">Regenerate the application PDFs</span>", report.read_text())
        self.assertNotIn(">Apply manually on the employer site</span>", report.read_text())

    @unittest.skipUnless(renderer_path(), "Optional pinned RenderCV environment is unavailable")
    def test_six_render_presets_and_bilingual_application_documents(self):
        self.facts()
        ident = self.job()["job_id"]
        self.evaluate(ident)
        for theme in THEMES:
            for language in LANGUAGES:
                with self.subTest(theme=theme, language=language):
                    result = self.cli("draft", "--job-id", ident, "--language", language, "--theme", theme,
                                      "--facts", *(f"F-{n:04}" for n in range(1, 11)),
                                      "--letter", self.examples / f"letter-{language}.yaml")
                    directory = Path(result["directory"])
                    self.assertTrue((directory / "resume.pdf").read_bytes().startswith(b"%PDF-"))
                    self.assertTrue((directory / "cover-letter.pdf").read_bytes().startswith(b"%PDF-"))
                    self.assertIn("size: a4", (directory / "rendercv.yaml").read_text())
                    self.assertEqual(hashlib.sha256((directory / "manifest.json").read_bytes()).hexdigest(),
                                     result["manifest_sha256"])
                    self.assertNotIn("photo:", (directory / "rendercv.yaml").read_text())
        self.cli("approve", result["draft_id"], result["manifest_sha256"], "--job-id", ident, fail="--confirmed")
        approved = self.cli("approve", result["draft_id"], result["manifest_sha256"], "--job-id", ident, "--confirmed")
        self.assertEqual((Path(approved["directory"]) / "resume.pdf").read_bytes(), (directory / "resume.pdf").read_bytes())
        self.assertEqual(self.cli("job-show", ident)["Status"], "DISCOVERED")
        draft = Path(result["directory"]) / "rendercv.yaml"
        draft.write_text(draft.read_text() + "\n# edit\n")
        self.cli("approve", result["draft_id"], result["manifest_sha256"], "--job-id", ident, "--confirmed",
                 fail="Draft files changed")

    @unittest.skipUnless(renderer_path(), "Optional pinned RenderCV environment is unavailable")
    def test_photo_is_explicit_local_and_portable(self):
        def chunk(name, data):
            return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))
        image = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
        image += chunk(b"IDAT", zlib.compress(b"\x00\x18\x90\x90")) + chunk(b"IEND", b"")
        self.facts()
        (self.workspace / "profile/documents/fixture.png").write_bytes(image)
        self.cli("draft", "--language", "de", "--photo", "../fixture.png", fail="Invalid workspace path")
        result = self.cli("draft", "--language", "de", "--photo", "fixture.png")
        draft = Path(result["directory"])
        self.assertEqual((draft / "photo.png").read_bytes(), image)
        self.assertIn("photo: photo.png", (draft / "rendercv.yaml").read_text())
        self.assertTrue((draft / "resume.pdf").is_file())


if __name__ == "__main__":
    unittest.main()
