from unittest.mock import AsyncMock, patch


@patch("app.api.endpoints.generation._service")
def test_generate_full(mock_service, client):
    mock_service.generate_full = AsyncMock()
    mock_service.generate_full.return_value = {
        "request_id": "test-id",
        "status": "completed",
        "progress": 1.0,
        "result": {"rpd": {"sections": []}},
    }

    response = client.post(
        "/api/v1/generate/full",
        json={
            "discipline_name": "Машинное обучение",
            "specialization": "09.03.01",
            "institute": "ИИТ",
            "department": "ВТ",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["request_id"] == "test-id"
    assert data["status"] == "completed"


@patch("app.api.endpoints.generation._service")
def test_generate_rpd(mock_service, client):
    mock_service.generate_rpd_only = AsyncMock()
    mock_service.generate_rpd_only.return_value = {
        "request_id": "test-id",
        "status": "completed",
        "progress": 1.0,
        "result": {"rpd": {"sections": []}},
    }

    response = client.post(
        "/api/v1/generate/rpd",
        json={
            "discipline_name": "Машинное обучение",
            "specialization": "09.03.01",
            "institute": "ИИТ",
            "department": "ВТ",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["request_id"] == "test-id"
    assert data["status"] == "completed"


def test_generate_full_validation_error(client):
    response = client.post(
        "/api/v1/generate/full",
        json={"discipline_name": ""},
    )
    assert response.status_code == 422


@patch("app.api.endpoints.generation._service")
def test_generate_full_service_error(mock_service, client):
    mock_service.generate_full = AsyncMock(side_effect=RuntimeError("LLM failed"))

    response = client.post(
        "/api/v1/generate/full",
        json={
            "discipline_name": "Машинное обучение",
            "specialization": "09.03.01",
            "institute": "ИИТ",
            "department": "ВТ",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "error"
    assert "LLM failed" in data["error"]
