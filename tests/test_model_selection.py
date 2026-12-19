from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch
import os

from dotenv import dotenv_values

from Darkbros import ChatApp, Config, LLMClient
from provider_config import PROVIDERS, model_setting_name


class ModelSelectionTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        env_file = str(Path(folder.name) / ".darkbros")
        contexts = ExitStack()
        self.addCleanup(contexts.close)
        contexts.enter_context(patch.dict(os.environ, {"DARKBROS_MODEL": "openai/gpt-oss-120b"}, clear=True))
        contexts.enter_context(patch.multiple(
            Config, ENV_FILE=env_file, API_PROVIDER=Config.API_PROVIDER,
            PROVIDER_DISPLAY_NAME=Config.PROVIDER_DISPLAY_NAME, BASE_URL=Config.BASE_URL,
            MODEL_NAME=Config.MODEL_NAME, EXTRA_BODY=Config.EXTRA_BODY, API_KEY_NAME=Config.API_KEY_NAME,
        ))
        contexts.enter_context(patch("Darkbros.time.sleep"))
        self.app = ChatApp()
        self.app.ui = Mock()

    def test_configuring_gemini_displays_no_groq_model_and_remembers_its_choice(self):
        Config.apply_provider("groq")
        with (
            patch.object(self.app, "_select_provider", return_value="gemini"),
            patch.object(self.app, "_read_masked_input", return_value="test-key"),
        ):
            self.assertTrue(self.app._configure_key())
        configuration = self.app.ui.display_message.call_args_list[0].args[1]
        self.assertIn("Gemini", configuration)
        self.assertNotIn("openai/gpt-oss-120b", configuration)
        self.assertEqual(Config.MODEL_NAME, PROVIDERS["gemini"]["model_name"])

        with patch("openai.OpenAI") as factory:
            client = factory.return_value
            client.api_key = "test-key"
            client.models.list.return_value = [
                SimpleNamespace(id="models/gemini-new"), SimpleNamespace(id="gemini-new"),
                SimpleNamespace(id="models/gemini-preview"),
            ]
            self.app.ui.get_input.side_effect = ["2", ""]
            self.assertTrue(self.app._setup())
            self.assertTrue(self.app._setup())
            self.assertEqual(client.models.list.call_count, 2)
        self.assertEqual(Config.MODEL_NAME, "gemini-preview")
        self.assertEqual(dotenv_values(Config.ENV_FILE)["DARKBROS_MODEL_GEMINI"], "gemini-preview")
        self.assertEqual(os.environ["DARKBROS_MODEL"], "openai/gpt-oss-120b")

    def test_model_picker_runs_for_every_provider(self):
        for provider in PROVIDERS:
            with self.subTest(provider=provider), patch("Darkbros.LLMClient") as client:
                self.app.llm_client = None
                Config.apply_provider(provider)
                os.environ[Config.API_KEY_NAME] = "test-key"
                client.return_value.list_models.return_value = {Config.MODEL_NAME}
                with patch.object(self.app, "_select_model", return_value=Config.MODEL_NAME) as select:
                    self.assertTrue(self.app._setup())
                    select.assert_called_once_with({Config.MODEL_NAME})
                client.assert_called_once_with("test-key", self.app.ui)
                self.assertEqual(os.environ[model_setting_name(provider)], Config.MODEL_NAME)

    def test_claude_pagination_and_openrouter_account_catalog(self):
        with patch("openai.OpenAI"):
            client = LLMClient("test-key", self.app.ui)
        Config.apply_provider("claude")
        client.client.get.side_effect = [
            {"data": [{"id": "claude-first"}], "has_more": True, "last_id": "claude-first"},
            {"data": [{"id": "claude-second"}], "has_more": False},
        ]
        self.assertEqual(client.list_models("test-key"), {"claude-first", "claude-second"})
        self.assertEqual(client.client.get.call_args.kwargs["options"]["query"], {"after_id": "claude-first"})

        Config.apply_provider("openrouter")
        client.client.get.side_effect = None
        zero = {"prompt": "0", "completion": "0.0", "request": "0"}
        client.client.get.return_value = {"data": [
            {"id": "vendor/model:free", "pricing": zero},
            {"id": "openrouter/free", "pricing": zero},
            {"id": "vendor/zero-priced", "pricing": zero},
            {"id": "vendor/paid", "pricing": {**zero, "completion": "0.00000000001"}},
            {"id": "vendor/fee:free", "pricing": {**zero, "request": "0.01"}},
            {"id": "vendor/reasoning-fee", "pricing": {**zero, "internal_reasoning": "0.01"}},
            {"id": "vendor/unknown:free"},
            {"id": "vendor/malformed", "pricing": {**zero, "prompt": "NaN"}},
            {"id": "vendor/image", "pricing": zero, "architecture": {"output_modalities": ["image"]}},
        ]}
        self.assertEqual(client.list_models("test-key"), {
            "vendor/model:free", "openrouter/free", "vendor/zero-priced",
        })
        self.assertEqual(client.client.get.call_args.args, ("/models/user",))

    def test_openai_and_claude_chat_use_provider_temperature_default(self):
        for provider in ("openai", "claude"):
            with self.subTest(provider=provider), patch("openai.OpenAI"):
                Config.apply_provider(provider)
                client = LLMClient("test-key", self.app.ui)
                create = client.client.chat.completions.create
                create.return_value.choices = [SimpleNamespace(
                    message=SimpleNamespace(tool_calls=[], content="Hello.")
                )]
                self.assertEqual(list(client.get_response("Hello")), ["Hello."])
                self.assertNotIn("temperature", create.call_args.kwargs)
                self.assertEqual(create.call_args.kwargs["tool_choice"], "auto")
