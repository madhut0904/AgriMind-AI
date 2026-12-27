import pytest
import httpx
from app.services import gemini
from app.services.gemini import GeminiUnavailable, generate_json


@pytest.mark.asyncio
async def test_missing_key_never_produces_a_result(monkeypatch):
    from app.core.config import get_settings
    monkeypatch.setattr(get_settings(), 'gemini_api_key', '')
    with pytest.raises(GeminiUnavailable, match='not configured'):
        await generate_json('Analyze image', {'crop': 'Tomato'}, b'photo', 'image/png')


@pytest.mark.asyncio
async def test_key_is_sent_in_header(monkeypatch):
    from app.core.config import get_settings
    monkeypatch.setattr(get_settings(), 'gemini_api_key', 'test-api-key')

    def respond(request: httpx.Request):
        assert request.headers['x-goog-api-key'] == 'test-api-key'
        assert 'key' not in request.url.params
        return httpx.Response(200, json={'candidates': [{'content': {'parts': [{'text': '{"ok": true}'}]}}]})

    real_client = httpx.AsyncClient
    monkeypatch.setattr(gemini.httpx, 'AsyncClient', lambda timeout: real_client(timeout=timeout, transport=httpx.MockTransport(respond)))
    assert await generate_json('Test', {'crop': 'Tomato'}) == {'ok': True}

