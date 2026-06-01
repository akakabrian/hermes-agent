from hermes_cli.surface_routing import (
    normalize_surface,
    resolve_surface_model,
    resolve_surface_model_config,
)


def test_models_by_platform_string_overrides_default_model():
    cfg = {
        "model": {"provider": "deepseek", "default": "deepseek-v4-flash"},
        "models_by_platform": {"tui": "anthropic/claude-sonnet-4"},
    }

    assert resolve_surface_model(cfg, "tui") == "anthropic/claude-sonnet-4"
    assert resolve_surface_model(cfg, "telegram") == "deepseek-v4-flash"


def test_models_by_platform_dict_can_override_provider_and_api_mode():
    cfg = {
        "model": {"provider": "deepseek", "default": "deepseek-v4-flash"},
        "models_by_platform": {
            "slack": {
                "provider": "openrouter",
                "model": "openrouter/pareto-code",
                "api_mode": "chat_completions",
            }
        },
    }

    resolved = resolve_surface_model_config(cfg, "slack")

    assert resolved["default"] == "openrouter/pareto-code"
    assert resolved["provider"] == "openrouter"
    assert resolved["api_mode"] == "chat_completions"


def test_nested_model_platforms_and_aliases_are_supported():
    cfg = {
        "model": {
            "provider": "deepseek",
            "default": "deepseek-v4-flash",
            "platforms": {"tui": {"provider": "anthropic", "default": "claude-sonnet-4"}},
        },
    }

    assert normalize_surface("tmux") == "tui"
    assert resolve_surface_model_config(cfg, "tmux")["provider"] == "anthropic"


def test_gateway_fallback_applies_to_messaging_platforms_only():
    cfg = {
        "model": "deepseek-v4-flash",
        "models_by_platform": {"gateway": {"model": "deepseek-v4-pro"}},
    }

    assert resolve_surface_model(cfg, "telegram") == "deepseek-v4-pro"
    assert resolve_surface_model(cfg, "cli") == "deepseek-v4-flash"
