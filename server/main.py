"""FastMCP server for Reduce Context plugin."""

from __future__ import annotations

from typing import Any

from mcp.server.mcpserver import MCPServer

from config_store import load_config, save_config
from nemotron_client import compress_message, validate_api_key

mcp = MCPServer("reduce-context-mcp")


@mcp.tool()
async def config_api_nemotron(
    api_key: str,
    model: str | None = None,
    base_url: str | None = None,
    validate: bool = True,
) -> dict[str, Any]:
    """Configure and optionally validate the NVIDIA Nemotron API key.

    Defaults to model 'nvidia/nemotron-3-ultra-550b-a55b' and base_url 'https://integrate.api.nvidia.com/v1'.
    """
    saved = save_config(api_key=api_key, model=model, base_url=base_url)

    if validate:
        cfg = load_config()
        ok, msg = await validate_api_key(
            api_key=cfg["api_key"],
            base_url=cfg["base_url"],
            model=cfg["model"],
        )
        saved["validated"] = ok
        saved["validation_message"] = msg
    else:
        saved["validated"] = None
        saved["validation_message"] = "Validation skipped."

    return saved


@mcp.tool()
async def reduce_context(
    message: str,
    aggressiveness: str = "medium",
    preserve_code: bool = True,
    model: str | None = None,
) -> dict[str, Any]:
    """Compress a message using NVIDIA Nemotron 550B while preserving its semantic meaning."""
    cfg = load_config()
    if not cfg["api_key"]:
        return {
            "error": "Nemotron API key is not configured. Call 'config_api_nemotron' with your API key first."
        }

    target_model = (model or "").strip() or cfg["model"]
    return await compress_message(
        message=message,
        api_key=cfg["api_key"],
        base_url=cfg["base_url"],
        model=target_model,
        aggressiveness=aggressiveness,
        preserve_code=preserve_code,
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
