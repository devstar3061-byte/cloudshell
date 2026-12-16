from fastapi.testclient import TestClient
from app.main import app


def test_health_check():
    with TestClient(app) as client:
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["app"] == "FLOWFORGE AI"
        assert data["database"] == "ok"
        assert data["gcp_project_id"] == "telefonica26mad-306"
        assert data["gcp_region"] == "europe-west1"
