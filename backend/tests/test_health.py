from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


def _client_with(settings: Settings) -> TestClient:
    app = create_app(settings=settings)
    return TestClient(app)


def test_health_reports_ok_and_llm_not_configured():
    client = _client_with(Settings(llm_api_key="", _env_file=None))
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["llm_configured"] is False


def test_health_reports_llm_configured_when_key_present():
    client = _client_with(Settings(llm_api_key="test-key", _env_file=None))
    body = client.get("/api/health").json()
    assert body["llm_configured"] is True