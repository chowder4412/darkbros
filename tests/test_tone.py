import unittest
from unittest.mock import Mock, patch

from io import StringIO
from rich.console import Console

from Darkbros import ChatApp, LLMClient, UI


class ToneTests(unittest.TestCase):
    def setUp(self):
        self.ui = Mock()
        with patch("openai.OpenAI"):
            self.client = LLMClient("test", self.ui)

    def test_modes_preserve_conversation(self):
        self.assertEqual(self.client.tone_command("/tone"), "/chaos | humor 8/10 | profanity 10/10")
        message = {"role": "user", "content": "hello"}
        self.client.history.append(message)
        for mode, description in LLMClient.MODES.items():
            with self.subTest(mode=mode):
                self.client.tone_command("/" + mode.upper())
                self.assertIn(description, self.client.history[0]["content"])
                self.assertEqual(self.client.history[1:], [message])

    def test_serious_suspends_levels_across_new_chat(self):
        self.client.tone_command("/humor 10")
        self.client.tone_command("/serious")
        self.client.tone_command("/profanity 1")
        self.client.history.append({"role": "user", "content": "hello"})
        self.client.clear_history()
        self.assertEqual(len(self.client.history), 1)
        self.assertIn(LLMClient.MODES["serious"], self.client.history[0]["content"])
        self.assertNotIn("Humor 10/10", self.client.history[0]["content"])
        self.assertEqual(self.client.tone_command("/adult"), "/adult | humor 10/10 | profanity 1/10")

    def test_invalid_commands_leave_settings_unchanged(self):
        before = self.client.tone_status()
        for command in ("/humor", "/humor 11", "/profanity 0", "/humor 2.5", "/dirty extra"):
            self.assertIn("Usage", self.client.tone_command(command))
            self.assertEqual(self.client.tone_status(), before)

    def test_help_covers_commands_and_setup(self):
        ui = UI()
        output = StringIO()
        ui.console = Console(file=output, width=80)
        ui.display_help()
        guide = output.getvalue()
        for name in (*LLMClient.MODES, "help", "new", "exit", "tone", "humor", "profanity"):
            self.assertIn("/" + name, guide)
        self.assertIn("API key", guide)
        self.assertIn("Enter to decline", guide)

    @patch("Darkbros.time.sleep")
    def test_menu_help_works_without_setup(self, sleep):
        app = ChatApp()
        app.ui = self.ui
        self.ui.get_input.side_effect = [" /HELP ", "", "4"]
        app.run()
        self.ui.display_help.assert_called_once_with()
        self.assertIsNone(app.llm_client)

    def test_only_chat_reaches_provider(self):
        app = ChatApp.__new__(ChatApp)
        app.ui = self.ui
        app.llm_client = self.client
        app._setup = Mock(return_value=True)
        self.ui.get_input.side_effect = ["/help", "/dirty", "/humor 6", "/tone", "hello", "/exit"]
        self.ui.display_markdown_message.side_effect = lambda title, stream: list(stream)
        create = self.client.client.chat.completions.create
        create.return_value.choices = [Mock(message=Mock(tool_calls=[], content="hi"))]
        app._start_chat()
        self.ui.display_help.assert_called_once_with("/chaos | humor 8/10 | profanity 10/10")
        create.assert_called_once()
        messages = create.call_args.kwargs["messages"]
        self.assertIn(LLMClient.MODES["dirty"], messages[0]["content"])
        self.assertIn("Humor 6/10", messages[0]["content"])
        self.assertEqual([m["content"] for m in messages if m["role"] == "user"], ["hello"])
