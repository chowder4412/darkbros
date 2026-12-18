import unittest

from provider_config import DEFAULT_PROVIDER, resolve_provider


class ProviderConfigTests(unittest.TestCase):
    def test_groq_is_the_default_provider(self):
        config = resolve_provider(DEFAULT_PROVIDER)

        self.assertEqual(config["provider"], "groq")
        self.assertEqual(config["display_name"], "Groq")
        self.assertEqual(config["api_key_name"], "GROQ_API_KEY")

    def test_openrouter_keeps_legacy_deepseek_route(self):
        config = resolve_provider(" OpenRouter ")

        self.assertEqual(config["base_url"], "https://openrouter.ai/api/v1")
        self.assertEqual(config["model_name"], "deepseek/deepseek-chat-v3-0324:free")
        self.assertEqual(config["api_key_name"], "OPENROUTER_API_KEY")

    def test_native_deepseek_uses_tool_compatible_non_thinking_mode(self):
        config = resolve_provider("deepseek")

        self.assertEqual(config["base_url"], "https://api.deepseek.com")
        self.assertEqual(config["model_name"], "deepseek-flash")
        self.assertEqual(config["extra_body"], {"thinking": {"type": "disabled"}})

    def test_groq_uses_groq_openai_compatible_endpoint(self):
        config = resolve_provider("groq")

        self.assertEqual(config["base_url"], "https://api.groq.com/openai/v1")
        self.assertEqual(config["model_name"], "openai/gpt-oss-120b")
        self.assertEqual(config["api_key_name"], "GROQ_API_KEY")

    def test_grok_uses_xai_openai_compatible_endpoint(self):
        config = resolve_provider("grok")

        self.assertEqual(config["base_url"], "https://api.x.ai/v1")
        self.assertEqual(config["model_name"], "grok-4.7")
        self.assertEqual(config["api_key_name"], "XAI_API_KEY")

    def test_model_override_is_trimmed(self):
        config = resolve_provider("grok", "  grok-custom  ")

        self.assertEqual(config["model_name"], "grok-custom")

    def test_new_providers_are_supported(self):
        gemini = resolve_provider("gemini")
        claude = resolve_provider("claude")
        openai_cfg = resolve_provider("openai")

        self.assertEqual(gemini["api_key_name"], "GEMINI_API_KEY")
        self.assertEqual(claude["api_key_name"], "ANTHROPIC_API_KEY")
        self.assertEqual(openai_cfg["api_key_name"], "OPENAI_API_KEY")

    def test_unknown_provider_is_rejected(self):
        with self.assertRaisesRegex(
            ValueError, "claude, deepseek, gemini, grok, groq, openai, openrouter"
        ):
            resolve_provider("unknown")


if __name__ == "__main__":
    unittest.main()
