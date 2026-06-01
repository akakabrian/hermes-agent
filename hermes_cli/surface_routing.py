"""Surface-aware model defaults shared by CLI, TUI, gateway, and ACP."""

from __future__ import annotations

from typing import Any, Mapping


_SURFACE_ALIASES = {
    "terminal": "cli",
    "shell": "cli",
    "console": "cli",
    "chat": "cli",
    "ink": "tui",
    "tmux": "tui",
    "api": "api_server",
}


def normalize_surface(surface: Any) -> str:
    """Return the canonical config key for a user-facing entry point."""
    value = str(surface or "").strip().lower().replace("-", "_")
    return _SURFACE_ALIASES.get(value, value)


def _base_model_config(config: Mapping[str, Any]) -> dict[str, Any]:
    model_cfg = config.get("model", {})
    if isinstance(model_cfg, Mapping):
        result = dict(model_cfg)
        if not result.get("default") and result.get("model"):
            result["default"] = result["model"]
        return result
    if isinstance(model_cfg, str) and model_cfg.strip():
        return {"default": model_cfg.strip()}
    return {}


def _surface_entries(config: Mapping[str, Any]) -> Mapping[str, Any]:
    entries = config.get("models_by_platform")
    if isinstance(entries, Mapping):
        return entries
    entries = config.get("models_by_surface")
    if isinstance(entries, Mapping):
        return entries
    model_cfg = config.get("model")
    if isinstance(model_cfg, Mapping):
        entries = model_cfg.get("platforms") or model_cfg.get("surfaces")
        if isinstance(entries, Mapping):
            return entries
    return {}


def _normalize_entry(entry: Any) -> dict[str, Any]:
    if isinstance(entry, str):
        return {"default": entry.strip()} if entry.strip() else {}
    if not isinstance(entry, Mapping):
        return {}
    result = dict(entry)
    if not result.get("default") and result.get("model"):
        result["default"] = result["model"]
    return result


def resolve_surface_model_config(
    config: Mapping[str, Any] | None,
    surface: Any = None,
) -> dict[str, Any]:
    """Return effective model config after applying a surface override.

    Supported config shapes:

    ``models_by_platform.telegram: deepseek-v4-flash``
    ``models_by_platform.tui: {provider: anthropic, model: claude-sonnet-4}``
    ``model.platforms.slack: {default: deepseek-v4-flash}``
    """
    cfg = config or {}
    result = _base_model_config(cfg)
    surface_key = normalize_surface(surface)
    if not surface_key:
        return result

    entries = _surface_entries(cfg)
    override = _normalize_entry(entries.get(surface_key))
    if not override:
        # Let messaging platforms share one override when a deployment only
        # cares about "gateway vs local" rather than each adapter.
        if surface_key not in {"cli", "tui", "acp"}:
            override = _normalize_entry(entries.get("gateway"))
    if not override:
        return result

    result.update({k: v for k, v in override.items() if v is not None})
    return result


def resolve_surface_model(config: Mapping[str, Any] | None, surface: Any = None) -> str:
    """Return the effective model id for a surface."""
    model_cfg = resolve_surface_model_config(config, surface)
    return str(model_cfg.get("default") or model_cfg.get("model") or "").strip()
