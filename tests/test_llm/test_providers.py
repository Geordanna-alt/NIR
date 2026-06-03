from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.llm import LLMClient, OllamaProvider
from app.llm.metrics import LLMMetrics


@pytest.fixture(autouse=True)
def reset_provider():
    LLMClient.reset_provider()
    yield


@pytest.mark.asyncio
async def test_ollama_provider_success():
    provider = OllamaProvider()
    provider._client = AsyncMock()
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"response": "test response"}
    provider._client.post.return_value = mock_resp

    result = await provider.generate("test prompt")
    assert result == "test response"


@pytest.mark.asyncio
async def test_ollama_provider_fallback_then_raise():
    provider = OllamaProvider()
    provider._client = AsyncMock()
    provider._client.post.side_effect = [Exception("first fail"), Exception("second fail")]

    with pytest.raises(Exception, match="second fail"):
        await provider.generate("test prompt")


@pytest.mark.asyncio
async def test_ollama_provider_records_metrics():
    provider = OllamaProvider()
    provider._client = AsyncMock()
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"response": "test"}
    provider._client.post.return_value = mock_resp

    m = LLMMetrics()
    result = await provider.generate("hello", metrics=m)
    assert result == "test"
    assert len(m.records) == 1
    assert m.records[0].success is True


@pytest.mark.asyncio
async def test_ollama_provider_records_failure_metrics():
    provider = OllamaProvider()
    provider._client = AsyncMock()
    provider._client.post.side_effect = Exception("fail")

    m = LLMMetrics()
    with pytest.raises(Exception):
        await provider.generate("hello", metrics=m)
    assert len(m.records) == 2
    assert all(r.success is False for r in m.records)


@pytest.mark.asyncio
async def test_llm_client_uses_ollama_by_default():
    LLMClient.reset_provider()
    with patch("app.llm.OllamaProvider.generate", new_callable=AsyncMock) as mock_gen:
        mock_gen.return_value = "response"
        client = LLMClient()
        assert isinstance(client._provider, OllamaProvider)
        result = await client.generate("test")
        assert result == "response"


@pytest.mark.asyncio
async def test_llm_client_close():
    provider = OllamaProvider()
    mock_http = AsyncMock()
    mock_http.aclose = AsyncMock()
    provider._client = mock_http

    await provider.close()
    mock_http.aclose.assert_awaited_once()
    assert provider._client is None
