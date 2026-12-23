"""Unit tests for config_store."""

from __future__ import annotations

import os
import stat
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "server"))

from config_store import DEFAULT_BASE_URL, DEFAULT_MODEL, load_config, mask_api_key, save_config


def test_save_and_load_config_defaults_and_permissions(tmp_path: Path) -> None:
    cfg_file = tmp_path / "reduce-context" / "config.json"
    result = save_config(api_key="nvapi-test-secret-123456", config_path=cfg_file)

    assert result["model"] == DEFAULT_MODEL
    assert result["base_url"] == DEFAULT_BASE_URL
    assert result["api_key_masked"] == "nvapi-****3456"
    assert "nvapi-test-secret-123456" not in result["api_key_masked"]

    mode = stat.S_IMODE(os.stat(cfg_file).st_mode)
    assert mode == 0o600

    loaded = load_config(config_path=cfg_file)
    assert loaded["api_key"] == "nvapi-test-secret-123456"
    assert loaded["model"] == DEFAULT_MODEL
    assert loaded["base_url"] == DEFAULT_BASE_URL


def test_load_config_env_fallback(tmp_path: Path, monkeypatch) -> None:
    cfg_file = tmp_path / "nonexistent" / "config.json"
    monkeypatch.setenv("NEMOTRON_API_KEY", "nvapi-env-9876")

    loaded = load_config(config_path=cfg_file)
    assert loaded["api_key"] == "nvapi-env-9876"
    assert loaded["model"] == DEFAULT_MODEL


def test_mask_api_key() -> None:
    assert mask_api_key("") == ""
    assert mask_api_key("short") == "****"
    assert mask_api_key("nvapi-abcdef1234") == "nvapi-****1234"
