from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_packs():
    response = client.get("/api/v1/packs")
    assert response.status_code == 200
    assert {pack["id"] for pack in response.json()} == {"pdm-prioritization", "hr-evaluation-review"}
