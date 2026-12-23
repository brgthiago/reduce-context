"""Secure configuration storage for Reduce Context Nemotron API credentials."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

DEFAULT_BASE_URL = "https://integrate.api.nvidia.com/v1"
DEFAULT_MODEL = "nvidia/nemotron-3-ultra-550b-a55b"
CONFIG_PATH = Path.home() / ".config" / "reduce-context" / "config.json"


def mask_api_key(key: str) -> str:
    """Return a masked representation of an API key, never exposing the full secret."""
    if not key:
        return ""
    if len(key) <= 8:
        return "****"
    prefix = key[:6] if key.startswith("nvapi-") else key[:3]
    return f"{prefix}****{key[-4:]}"


def load_config(config_path: Path = CONFIG_PATH) -> dict[str, Any]:
    """Load Nemotron configuration from disk, falling back to NEMOTRON_API_KEY env var."""
    data: dict[str, Any] = {}
    if config_path.exists():
        try:
            raw = json.loads(config_path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                data = raw
        except (json.JSONDecodeError, OSError):
            data = {}

    api_key = (data.get("api_key") or "").strip() or os.environ.get("NEMOTRON_API_KEY", "").strip()
    base_url = (data.get("base_url") or "").strip() or DEFAULT_BASE_URL
    model = (data.get("model") or "").strip() or DEFAULT_MODEL

    return {
        "api_key": api_key,
        "base_url": base_url.rstrip("/"),
        "model": model,
    }


def save_config(
    api_key: str,
    model: str | None = None,
    base_url: str | None = None,
    config_path: Path = CONFIG_PATH,
) -> dict[str, Any]:
    """Persist Nemotron configuration securely with 0600 file permissions."""
    cleaned_key = api_key.strip()
    if not cleaned_key:
        raise ValueError("api_key cannot be empty")

    existing = load_config(config_path=config_path) if config_path.exists() else {}

    resolved_model = (model or "").strip() or existing.get("model") or DEFAULT_MODEL
    resolved_base_url = ((base_url or "").strip() or existing.get("base_url") or DEFAULT_BASE_URL).rstrip("/")

    config_path.parent.mkdir(parents=True, exist_ok=True)
    os.chmod(config_path.parent, 0o700)

    payload = {
        "api_key": cleaned_key,
        "base_url": resolved_base_url,
        "model": resolved_model,
    }

    tmp_path = config_path.with_suffix(".tmp")
    tmp_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    os.chmod(tmp_path, 0o600)
    tmp_path.replace(config_path)
    os.chmod(config_path, 0o600)

    return {
        "api_key_masked": mask_api_key(cleaned_key),
        "model": resolved_model,
        "base_url": resolved_base_url,
        "config_path": str(config_path),
    }
