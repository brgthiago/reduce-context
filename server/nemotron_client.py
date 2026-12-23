"""HTTP client for NVIDIA Nemotron semantic prompt compression."""

from __future__ import annotations

from typing import Any

import httpx

SYSTEM_PROMPT_BASE = (
    "You are a semantic prompt compressor. Rewrite the user's message to be as concise "
    "as possible while preserving 100% of its semantic intent, technical requirements, "
    "constraints, file paths, identifiers, and desired outcome. "
    "Eliminate filler words, politeness, repetition, and redundancy "
    "(for example: 'eu quero criar um jogo em Python utilizando linguagem de programação' -> 'Criar jogo em Python'). "
    "Keep the exact same language as the input message. "
    "Output ONLY the compressed message, with no preamble, quotes, or explanation."
)

AGGRESSIVENESS_DIRECTIVES = {
    "low": "Compression level: low. Remove only obvious filler and repetition while keeping natural phrasing.",
    "medium": "Compression level: medium. Condense sentences into direct, compact instructions without losing any detail.",
    "high": "Compression level: high. Use ultra-compact telegraphic phrasing while strictly keeping every requirement and constraint.",
}


def build_system_prompt(aggressiveness: str = "medium", preserve_code: bool = True) -> str:
    """Build the system prompt according to compression settings."""
    level = aggressiveness if aggressiveness in AGGRESSIVENESS_DIRECTIVES else "medium"
    parts = [SYSTEM_PROMPT_BASE, AGGRESSIVENESS_DIRECTIVES[level]]
    if preserve_code:
        parts.append("Preserve all code blocks, commands, file paths, and exact symbol names verbatim.")
    return "\n".join(parts)


async def validate_api_key(api_key: str, base_url: str, model: str) -> tuple[bool, str]:
    """Validate the Nemotron API key with a lightweight request."""
    headers = {"Authorization": f"Bearer {api_key}"}
    url = f"{base_url.rstrip('/')}/models"
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(url, headers=headers)
            if resp.status_code == 200:
                return True, "API key validated successfully."
            if resp.status_code in (401, 403):
                return False, f"Authentication failed (HTTP {resp.status_code}). Check your Nemotron API key."
            return False, f"Validation returned HTTP {resp.status_code}: {resp.text[:200]}"
    except httpx.HTTPError as exc:
        return False, f"Network error while validating API key: {exc}"


async def compress_message(
    message: str,
    api_key: str,
    base_url: str,
    model: str,
    aggressiveness: str = "medium",
    preserve_code: bool = True,
) -> dict[str, Any]:
    """Compress a message using Nemotron while preserving semantic meaning."""
    original = message.strip()
    if not original:
        raise ValueError("message cannot be empty")

    system_prompt = build_system_prompt(aggressiveness=aggressiveness, preserve_code=preserve_code)
    url = f"{base_url.rstrip('/')}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": original},
        ],
        "temperature": 0.2,
        "max_tokens": 2048,
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()

    reduced = data["choices"][0]["message"]["content"].strip()

    original_chars = len(original)
    reduced_chars = len(reduced)
    est_orig_tokens = max(1, original_chars // 4)
    est_red_tokens = max(1, reduced_chars // 4)
    reduction_percent = round(((original_chars - reduced_chars) / original_chars) * 100, 1) if original_chars else 0.0

    result: dict[str, Any] = {
        "reduced_message": reduced,
        "model": model,
        "original_chars": original_chars,
        "reduced_chars": reduced_chars,
        "estimated_original_tokens": est_orig_tokens,
        "estimated_reduced_tokens": est_red_tokens,
        "reduction_percent": reduction_percent,
    }
    if "usage" in data:
        result["usage"] = data["usage"]
    return result
