from contextlib import closing, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest import TestCase

from audit_reports import import_audit_reports


class AuditReportTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.database = self.root / "reports.sqlite3"

    def report(self, name, payload):
        path = self.root / name
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    def import_reports(self, *paths, scope="main"):
        with redirect_stdout(StringIO()) as output:
            code = import_audit_reports(paths, scope, self.database)
        return code, output.getvalue()

    def test_dependency_comparison_and_scope_isolation(self):
        first = self.report("first.json", {"dependencies": [
            {"name": "Some_App", "version": "1", "vulns": [{"id": "TEST-1", "fix_versions": ["2"]}]},
            {"name": "Other", "version": "1", "vulns": [{"id": "TEST-2"}]},
        ]})
        second = self.report("second.json", [
            {"name": "some-app", "version": "1", "vulns": [{"id": "TEST-1"}]},
            {"name": "Next", "version": "1", "vulns": [{"id": "TEST-3"}]},
        ])
        self.assertEqual(self.import_reports(first)[0], 0)
        code, output = self.import_reports(second)
        self.assertEqual(code, 0)
        self.assertIn("1 new, 1 still reported, 1 no longer reported", output)
        self.assertIn("Source — no report imported", output)
        self.assertIn("Runtime — not assessed", output)
        self.assertIn("no earlier complete snapshot", self.import_reports(second, scope="feature")[1])

    def test_sarif_fingerprint_survives_line_change(self):
        def sarif(line, run_id):
            return {"version": "2.1.0", "runs": [{
                "tool": {"driver": {"name": "CodeQL"}},
                "automationDetails": {"id": f"python/{run_id}"},
                "invocations": [{"executionSuccessful": True}],
                "results": [{
                    "ruleId": "py/test",
                    "message": {"text": "Review this call."},
                    "partialFingerprints": {"primaryLocationLineHash": "stable"},
                    "locations": [{"physicalLocation": {
                        "artifactLocation": {"uri": "app.py"},
                        "region": {"startLine": line},
                    }}],
                }],
            }]}
        dependencies = self.report("deps.json", {"dependencies": []})
        first = self.report("a.sarif", sarif(5, "first"))
        self.assertEqual(self.import_reports(first, dependencies)[0], 0)
        second = self.report("b.sarif", sarif(9, "second"))
        code, output = self.import_reports(second)
        self.assertEqual(code, 0)
        self.assertIn("0 new, 1 still reported, 0 no longer reported", output)
        self.assertIn("app.py:9", output)

    def test_partial_report_does_not_replace_complete_baseline(self):
        first = self.report("first.json", [
            {"name": "Example", "version": "1", "vulns": [{"id": "TEST-1"}]},
        ])
        partial = self.report("partial.json", [{"name": "Example", "skip_reason": "not resolved"}])
        complete = self.report("complete.json", [{"name": "Example", "version": "2", "vulns": []}])
        self.import_reports(first)
        code, output = self.import_reports(partial)
        self.assertEqual(code, 0)
        self.assertIn("Skipped Example", output)
        self.assertNotIn("[No longer reported]", output)
        self.assertIn("[No longer reported] Example", self.import_reports(complete)[1])

    def test_malformed_batch_does_not_add_a_snapshot(self):
        valid = self.report("first.json", {"dependencies": []})
        invalid = self.report("invalid.json", {"dependencies": "broken"})
        self.assertEqual(self.import_reports(valid)[0], 0)
        self.assertEqual(self.import_reports(valid, invalid)[0], 2)
        with closing(sqlite3.connect(self.database)) as connection:
            self.assertEqual(connection.execute("SELECT count(*) FROM audit_runs").fetchone()[0], 1)
