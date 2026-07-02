from __future__ import annotations

import json
import re

import anthropic

from app.config import settings

_client: anthropic.Anthropic | None = None


def client() -> anthropic.Anthropic:
    """Lazily-built Claude client pointed at the Azure AI Foundry endpoint."""
    global _client
    if _client is None:
        _client = anthropic.Anthropic(
            api_key=settings.anthropic_foundry_key,
            base_url=settings.anthropic_foundry_url or None,
        )
    return _client


def image_block(png_b64: str) -> dict:
    return {
        "type": "image",
        "source": {"type": "base64", "media_type": "image/png", "data": png_b64},
    }


def chat_json(model: str, system: str, user: str, *, temperature: float = 0.3,
              max_tokens: int = 4000) -> dict:
    """Text-only JSON call."""
    return _messages_json(
        model, system, [{"role": "user", "content": user}],
        temperature=temperature, max_tokens=max_tokens,
    )


def vision_json(model: str, system: str, blocks: list[dict], *, temperature: float = 0.3,
                max_tokens: int = 8000) -> dict:
    """Vision JSON call. `blocks` is a list of anthropic content blocks (text/image)."""
    return _messages_json(
        model, system, [{"role": "user", "content": blocks}],
        temperature=temperature, max_tokens=max_tokens,
    )


def _messages_json(model: str, system: str, messages: list[dict], *, temperature: float,
                   max_tokens: int) -> dict:
    """Call Claude with an assistant '{' prefill so the reply is reliably JSON."""
    resp = client().messages.create(
        model=model,
        max_tokens=max_tokens,
        temperature=temperature,
        system=system,
        messages=[*messages, {"role": "assistant", "content": "{"}],
    )
    text = "{" + "".join(b.text for b in resp.content if b.type == "text")
    return _loads(text)


def _loads(text: str) -> dict:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass
    raise ValueError("No parseable JSON in model response")
