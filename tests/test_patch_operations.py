from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import Mock

from patch_operations import apply_local_patch


@skipUnless(shutil.which("git"), "Git is required for patch integration tests")
class PatchOperationTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.source = self.root / "settings.py"
        self.source.write_bytes(b"VERIFY_TLS = False\n")
        self.patch = self.root / "fix.patch"
        self.diff = (
            b"diff --git a/settings.py b/settings.py\n"
            b"--- a/settings.py\n+++ b/settings.py\n"
            b"@@ -1 +1 @@\n-VERIFY_TLS = False\n+VERIFY_TLS = True\n"
        )
        self.patch.write_bytes(self.diff)
        self.show = Mock()

    def test_decline_preserves_working_tree(self):
        approve = Mock(return_value=False)
        self.assertEqual(apply_local_patch(self.patch, self.root, show=self.show, approve=approve), 1)
        approve.assert_called_once()
        self.assertEqual(self.source.read_bytes(), b"VERIFY_TLS = False\n")

    def test_applies_the_previewed_bytes_and_rejects_a_stale_patch(self):
        def approve():
            self.show.assert_called_once()
            self.assertIn(self.diff.decode(), self.show.call_args.args[0])
            self.patch.write_bytes(b"Changed while the confirmation was open.")
            return True

        self.assertEqual(apply_local_patch(self.patch, self.root, show=self.show, approve=approve), 0)
        self.assertEqual(self.source.read_text(encoding="utf-8"), "VERIFY_TLS = True\n")
        self.patch.write_bytes(self.diff)
        stale = Mock(return_value=True)
        self.assertEqual(apply_local_patch(self.patch, self.root, show=self.show, approve=stale), 2)
        stale.assert_not_called()
