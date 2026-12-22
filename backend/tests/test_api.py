from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_reports_status_model_and_whether_key_is_set(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "")

    body = client.get("/api/health").json()

    assert body["status"] == "ok"
    assert body["llm_configured"] is False
    assert "model" in body
    assert "api_key" not in str(body).lower()


def test_validation_error_uses_error_envelope_with_request_id():
    response = client.post(
        "/api/chat", json={"state": {"step": "name"}, "message": "x" * 600}
    )

    error = response.json()["error"]
    assert response.status_code == 422
    assert error["code"] == "VALIDATION_ERROR"
    assert error["request_id"]
    assert response.headers["X-Request-ID"] == error["request_id"]
