from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from project_audit import audit_files


class ProjectAuditTests(unittest.TestCase):
    def test_reports_aliases_without_running_or_printing_source(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "sample.py"
            source.write_text(
                'raise RuntimeError("sensitive-marker")\n'
                "import subprocess as sp\n"
                "from httpx import get as fetch\n"
                "sp.run(['example'], shell=True)\n"
                "fetch('https://example.invalid', verify=False)\n"
                "sp.run(['example'], shell=False)\n",
                encoding="utf-8",
            )
            with redirect_stdout(StringIO()) as output:
                self.assertEqual(audit_files([source]), 1)
        report = output.getvalue()
        self.assertIn(":4  Shell invocation", report)
        self.assertIn(":5  TLS certificate verification disabled", report)
        self.assertIn("2 review item(s)", report)
        self.assertNotIn("sensitive-marker", report)
        self.assertNotIn("example.invalid", report)

    def test_clean_and_unreadable_exit_codes(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "sample.py"
            with redirect_stdout(StringIO()) as output:
                source.write_text("value = 1\n", encoding="utf-8")
                self.assertEqual(audit_files([source]), 0)
                source.write_text("value = (\n", encoding="utf-8")
                self.assertEqual(audit_files([source, source.with_suffix(".txt")]), 2)
            self.assertIn("2 skipped file(s)", output.getvalue())
