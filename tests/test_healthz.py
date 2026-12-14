from fastapi.testclient import TestClient

from botcheck.main import app

client = TestClient(app)


def test_healthz_returns_ok():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_root_names_botcheck():
    response = client.get("/")
    assert response.status_code == 200
    assert "BotCheck" in response.text


def test_docs_endpoints_return_404():
    for path in ("/docs", "/redoc", "/openapi.json"):
        assert client.get(path).status_code == 404, path
