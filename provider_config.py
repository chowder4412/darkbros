"""Provider endpoints and model defaults for Darkbros."""

from decimal import Decimal, InvalidOperation

DEFAULT_PROVIDER = "groq"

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
    "groq": {
        "display_name": "Groq",
        "base_url": "https://api.groq.com/openai/v1",
        "model_name": "openai/gpt-oss-120b",
        "api_key_name": "GROQ_API_KEY",
    },
    "gemini": {
        "display_name": "Gemini (Google)",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "model_name": "gemini-2.5-flash",
        "api_key_name": "GEMINI_API_KEY",
    },
    "claude": {
        "display_name": "Claude (Anthropic)",
        "base_url": "https://api.anthropic.com/v1/",
        "model_name": "claude-sonnet-4-20250514",
        "api_key_name": "ANTHROPIC_API_KEY",
    },
    "openai": {
        "display_name": "OpenAI",
        "base_url": "https://api.openai.com/v1",
        "model_name": "gpt-4o",
        "api_key_name": "OPENAI_API_KEY",
    },
}

LEGACY_API_KEY_NAME = "Darkbros-API"


def model_setting_name(provider_name):
    return f"DARKBROS_MODEL_{provider_name.strip().upper()}"


def openrouter_free_model_ids(models):
    """Select text model IDs with explicit zero token prices and no request fee."""
    result = set()
    for model in models:
        if not isinstance(model, dict):
            continue
        model_id = model.get("id")
        pricing = model.get("pricing")
        if not isinstance(model_id, str) or not model_id or not isinstance(pricing, dict):
            continue
        architecture = model.get("architecture")
        if isinstance(architecture, dict) and any(
            isinstance(modalities, list) and "text" not in modalities
            for modalities in (architecture.get("input_modalities"), architecture.get("output_modalities"))
        ):
            continue
        try:
            charges = (pricing.get("prompt"), pricing.get("completion"),
                       pricing.get("request", "0"), pricing.get("internal_reasoning", "0"))
            if all(Decimal(str(charge)).is_zero() for charge in charges):
                result.add(model_id)
        except InvalidOperation:
            continue
    return result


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
