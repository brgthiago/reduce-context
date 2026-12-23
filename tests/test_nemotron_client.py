"""Unit tests for nemotron_client and MCP tool behavior."""

from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "server"))

from config_store import DEFAULT_MODEL
import main as mcp_main
from nemotron_client import compress_message


@pytest.mark.asyncio
async def test_compress_message_uses_550b_default_and_computes_stats() -> None:
    original = "Eu quero criar um jogo em Python utilizando linguagem de programação"
    compressed = "Criar jogo em Python"

    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {
        "choices": [{"message": {"content": compressed}}],
        "usage": {"prompt_tokens": 25, "completion_tokens": 5, "total_tokens": 30},
    }

    mock_client = AsyncMock()
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = False
    mock_client.post.return_value = mock_response

    with patch("nemotron_client.httpx.AsyncClient", return_value=mock_client):
        result = await compress_message(
            message=original,
            api_key="nvapi-test-1234",
            base_url="https://integrate.api.nvidia.com/v1",
            model=DEFAULT_MODEL,
        )

    assert result["reduced_message"] == compressed
    assert result["model"] == "nvidia/nemotron-3-ultra-550b-a55b"
    assert result["reduced_chars"] < result["original_chars"]
    assert result["reduction_percent"] > 0

    called_kwargs = mock_client.post.call_args.kwargs
    assert called_kwargs["json"]["model"] == "nvidia/nemotron-3-ultra-550b-a55b"


@pytest.mark.asyncio
async def test_reduce_context_returns_error_when_no_api_key(monkeypatch) -> None:
    monkeypatch.setattr(
        mcp_main,
        "load_config",
        lambda: {
            "api_key": "",
            "base_url": "https://integrate.api.nvidia.com/v1",
            "model": DEFAULT_MODEL,
        },
    )

    result = await mcp_main.reduce_context(message="Olá mundo")
    assert "error" in result
    assert "config_api_nemotron" in result["error"]
