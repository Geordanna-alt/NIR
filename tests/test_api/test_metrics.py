from app.llm import LLMClient


def test_metrics_endpoint(client):
    LLMClient.metrics.records.clear()
    LLMClient.metrics.record_call(
        provider="ollama",
        model="qwen2.5",
        prompt="test",
        response="ok",
        latency_ms=100.0,
        success=True,
    )

    response = client.get("/api/v1/metrics")
    assert response.status_code == 200
    data = response.json()
    assert data["metrics"]["total_calls"] == 1
    assert data["metrics"]["successful"] == 1


def test_metrics_records_endpoint(client):
    LLMClient.metrics.records.clear()
    LLMClient.metrics.record_call(
        provider="openai",
        model="gpt-4o",
        prompt="hello",
        response="world",
        latency_ms=50.0,
        success=True,
    )

    response = client.get("/api/v1/metrics/records")
    assert response.status_code == 200
    records = response.json()["records"]
    assert len(records) == 1
    assert records[0]["provider"] == "openai"


def test_metrics_reset(client):
    LLMClient.metrics.records.clear()
    LLMClient.metrics.record_call(
        provider="ollama",
        model="qwen2.5",
        prompt="x",
        response="y",
        latency_ms=10.0,
        success=True,
    )
    assert len(LLMClient.metrics.records) == 1

    response = client.post("/api/v1/metrics/reset")
    assert response.status_code == 200
    assert len(LLMClient.metrics.records) == 0
