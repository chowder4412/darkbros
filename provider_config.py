"""Provider endpoints and model defaults for Darkbros."""

DEFAULT_PROVIDER = "grok"

PROVIDERS = {
    "openrouter": {
        "display_name": "OpenRouter",
        "base_url": "https://openrouter.ai/api/v1",
        "model_name": "deepseek/deepseek-chat-v3-0324:free",
        "api_key_name": "OPENROUTER_API_KEY",
    },
    "deepseek": {
        "display_name": "DeepSeek",
        "base_url": "https://api.deepseek.com",
        "model_name": "deepseek-flash",
        "api_key_name": "DEEPSEEK_API_KEY",
        "extra_body": {"thinking": {"type": "disabled"}},
    },
    "grok": {
        "display_name": "Grok (xAI)",
        "base_url": "https://api.x.ai/v1",
        "model_name": "grok-4.7",
        "api_key_name": "XAI_API_KEY",
    },
}

LEGACY_API_KEY_NAME = "Darkbros-API"


def resolve_provider(provider_name, model_override=None):
    if not isinstance(provider_name, str):
        raise ValueError("Provider name must be a string.")

    normalized_name = provider_name.strip().lower()
    if normalized_name not in PROVIDERS:
        raise ValueError(
            "Unsupported API provider. Choose one of: "
            + ", ".join(sorted(PROVIDERS))
            + "."
        )

    config = dict(PROVIDERS[normalized_name])
    config["provider"] = normalized_name
    if isinstance(model_override, str) and model_override.strip():
        config["model_name"] = model_override.strip()
    return config
