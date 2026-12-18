from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch
import os
import sys

from Darkbros import ChatApp, Config, LLMClient


class AppCommandTests(TestCase):
    def test_chat_dispatches_supported_app_and_rejects_arbitrary_shell(self):
        with patch("openai.OpenAI"):
            client = LLMClient("test", Mock())
        create = client.client.chat.completions.create
        call = Mock(id="call-1")
        call.function.name = "manage_developer_app"
        call.function.arguments = '{"operation":"install","app":"Microsoft.VisualStudioCode"}'
        first = Mock(message=Mock(tool_calls=[call], content=None))
        second = Mock(message=Mock(tool_calls=[], content="The install was declined."))
        create.side_effect = [Mock(choices=[first]), Mock(choices=[second])]
        with patch("Darkbros.run_app_operation", return_value="Declined.") as operation:
            self.assertEqual(list(client.get_response("Install VS Code")), ["The install was declined."])
            operation.assert_called_once_with(client.ui, "/install", "Microsoft.VisualStudioCode")
            self.assertEqual(client.history[-2]["content"], "Declined.")
        with self.assertRaises(ValueError):
            client._manage_developer_app({"operation": "launch", "app": "cmd.exe"})

    def test_chat_audit_requires_approval_and_returns_notes_only(self):
        with patch("openai.OpenAI"):
            client = LLMClient("test", Mock())
        arguments = {"check": "audit_python", "files": ["sample.py"]}
        with TemporaryDirectory() as folder, patch.object(Config, "PROJECT_ROOT", folder):
            (Path(folder) / "sample.py").write_text('eval("sensitive-marker")\n', encoding="utf-8")
            with patch.object(client, "_approve_tool_operation", side_effect=[False, True]):
                self.assertIn("declined", client._run_project_check(arguments))
                with patch.object(client, "_record_tool_result", side_effect=lambda _, state, result: result):
                    result = client._run_project_check(arguments)
        self.assertIn("'sample.py':1", result)
        self.assertNotIn("sensitive-marker", result)
        self.assertNotIn(folder, result)

    def test_winget_uses_exact_id_and_requires_approval(self):
        app = ChatApp()
        with TemporaryDirectory() as folder:
            winget = Path(folder) / "Microsoft/WindowsApps/winget.exe"
            winget.parent.mkdir(parents=True)
            winget.touch()
            with (
                patch.dict(os.environ, {"LOCALAPPDATA": folder, "GROQ_API_KEY": "test"}),
                patch("Darkbros.sys.platform", "win32"),
                patch.object(app.ui, "display_message"),
                patch.object(app.ui, "get_input", side_effect=["", "y"]) as approve,
                patch("Darkbros.subprocess.run") as run,
            ):
                self.assertTrue(app._handle_app_command("/install --override"))
                approve.assert_not_called()
                self.assertTrue(app._handle_app_command("/install Git.Git"))
                run.assert_not_called()
                self.assertTrue(app._handle_app_command("/download Git.Git"))
                self.assertEqual(run.call_args.args[0], [
                    str(winget), "download", "--id", "Git.Git", "--exact", "--source", "winget",
                ])
                self.assertNotIn("GROQ_API_KEY", run.call_args.kwargs["env"])

    def test_run_passes_resolved_executable_as_one_argument(self):
        if sys.platform != "win32":
            self.skipTest("Windows executable resolution")
        app = ChatApp()
        with TemporaryDirectory() as folder:
            binary = Path(folder) / "test app.exe"
            binary.touch()
            with (
                patch.object(app.ui, "display_message"),
                patch.object(app.ui, "get_input", return_value="yes"),
                patch("Darkbros.subprocess.Popen") as launch,
            ):
                self.assertTrue(app._handle_app_command(f'/run "{binary}"'))
                launch.assert_called_once()
                self.assertEqual(launch.call_args.args[0], [str(binary.resolve())])
