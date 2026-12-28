import asyncio
import base64
import json
import logging
import httpx
from app.core.config import get_settings

logger = logging.getLogger(__name__)


class GeminiUnavailable(RuntimeError):
    pass


async def generate_json(prompt: str, payload: dict, image: bytes | None = None, mime: str | None = None) -> dict:
    settings = get_settings()
    if not settings.gemini_api_key:
        raise GeminiUnavailable("GEMINI_API_KEY is not configured")
    parts: list[dict] = [{"text": "Input data:\n" + json.dumps(payload, default=str)}]
    if image is not None:
        parts.append({"inline_data": {"mime_type": mime or "image/jpeg", "data": base64.b64encode(image).decode()}})
    body = {"systemInstruction": {"parts": [{"text": prompt}]}, "contents": [{"role": "user", "parts": parts}], "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2}}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.gemini_model}:generateContent"
    last_error: Exception | None = None
    async with httpx.AsyncClient(timeout=httpx.Timeout(45.0)) as client:
        for attempt in range(3):
            try:
                response = await client.post(url, headers={"x-goog-api-key": settings.gemini_api_key}, json=body)
                if response.status_code in (429, 500, 502, 503, 504):
                    response.raise_for_status()
                response.raise_for_status()
                parts_out = response.json()["candidates"][0]["content"]["parts"]
                content = "".join(part.get("text", "") for part in parts_out)
                return json.loads(content)
            except (httpx.TimeoutException, httpx.TransportError, httpx.HTTPStatusError, KeyError, ValueError) as exc:
                last_error = exc
                if isinstance(exc, httpx.HTTPStatusError):
                    logger.warning("Gemini request failed, attempt %s: HTTP %s %s", attempt + 1, exc.response.status_code, exc.response.text[:300])
                else:
                    logger.warning("Gemini request failed, attempt %s: %s", attempt + 1, type(exc).__name__)
                if isinstance(exc, httpx.HTTPStatusError) and exc.response.status_code not in (429, 500, 502, 503, 504):
                    break
                if attempt < 2:
                    await asyncio.sleep(2 ** attempt)
    raise GeminiUnavailable(f"Gemini request failed: {type(last_error).__name__}")

