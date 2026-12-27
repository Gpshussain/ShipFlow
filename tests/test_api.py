from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["application"] == "ShipFlow"


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_version():
    response = client.get("/version")

    assert response.status_code == 200
    assert "version" in response.json()
    assert "commit_sha" in response.json()


def test_metrics():
    response = client.get("/metrics")

    assert response.status_code == 200
    assert response.json()["uptime_seconds"] >= 0
    assert response.json()["total_requests"] >= 1


def test_invalid_endpoint():
    response = client.get("/invalid")

    assert response.status_code == 404