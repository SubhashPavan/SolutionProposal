from __future__ import annotations

import httpx

from app.config import settings


async def issue_speech_token() -> dict:
    """Mint a short-lived Azure Speech token so the browser never sees the key.

    Returns {enabled: False} when no Speech key is configured — the frontend then
    falls back to the browser Web Speech API.
    """
    if not settings.speech_ready:
        return {"enabled": False, "region": "", "token": ""}

    url = (
        f"https://{settings.speech_region}.api.cognitive.microsoft.com"
        "/sts/v1.0/issueToken"
    )
    async with httpx.AsyncClient(timeout=10) as http:
        resp = await http.post(
            url,
            headers={
                "Ocp-Apim-Subscription-Key": settings.speech_key,
                "Content-Length": "0",
            },
        )
        resp.raise_for_status()
        return {
            "enabled": True,
            "region": settings.speech_region,
            "token": resp.text,
        }
