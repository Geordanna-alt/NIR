import pytest

from app.llm import LLMClient
from app.llm.metrics import LLMMetrics


@pytest.fixture(autouse=True)
def reset_metrics():
    LLMClient.metrics.records.clear()
    yield


def test_record_call():
    m = LLMMetrics()
    m.record_call(
        provider="ollama",
        model="qwen2.5",
        prompt="Hello",
        response="World",
        latency_ms=150.0,
        success=True,
    )
    assert len(m.records) == 1
    r = m.records[0]
    assert r.provider == "ollama"
    assert r.model == "qwen2.5"
    assert r.latency_ms == 150.0
    assert r.success is True


def test_summary_empty():
    m = LLMMetrics()
    s = m.summary()
    assert s["total_calls"] == 0


def test_summary_with_data():
    m = LLMMetrics()
    m.record_call(provider="ollama", model="qwen2.5", prompt="a" * 20, response="b" * 20, latency_ms=100.0, success=True)
    m.record_call(provider="openai", model="gpt-4o", prompt="c" * 40, response="d" * 10, latency_ms=200.0, success=True)
    m.record_call(provider="ollama", model="qwen2.5", prompt="e" * 20, response="", latency_ms=50.0, success=False)

    s = m.summary()
    assert s["total_calls"] == 3
    assert s["successful"] == 2
    assert s["failed"] == 1
    assert s["avg_latency_ms"] == 150.0
    assert s["total_tokens"] > 0
    assert "qwen2.5" in s["models_used"]
    assert "gpt-4o" in s["models_used"]


def test_dump_records():
    m = LLMMetrics()
    m.record_call(provider="ollama", model="qwen2.5", prompt="test", response="ok", latency_ms=10.0, success=True)

    records = m.dump_records()
    assert len(records) == 1
    assert records[0]["provider"] == "ollama"
    assert records[0]["timestamp"] is not None


def test_client_metrics_integration():
    LLMClient.metrics.records.clear()
    LLMClient.metrics.record_call(
        provider="ollama",
        model="qwen2.5",
        prompt="test prompt",
        response="test response",
        latency_ms=50.0,
        success=True,
    )
    s = LLMClient.metrics.summary()
    assert s["total_calls"] == 1
