import pytest
from app.services.gemini import GeminiUnavailable, generate_json


@pytest.mark.asyncio
async def test_missing_key_never_produces_a_result(monkeypatch):
    from app.core.config import get_settings
    monkeypatch.setattr(get_settings(), 'gemini_api_key', '')
    with pytest.raises(GeminiUnavailable, match='not configured'):
        await generate_json('Analyze image', {'crop': 'Tomato'}, b'photo', 'image/png')

