import importlib.util
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ENTRY = Path(__file__).resolve().parents[2] / "api" / "index.py"

# The Docker backend container mounts only ./backend, so the Vercel entry is absent there.
pytestmark = pytest.mark.skipif(not ENTRY.exists(), reason="api/index.py not available (e.g. inside the backend container)")


def load_app():
    spec = importlib.util.spec_from_file_location("vercel_entry", ENTRY)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.app


def test_vercel_entry_serves_api_and_runs_mock():
    client = TestClient(load_app())
    assert client.get("/api/v1/health").json()["status"] == "ok"
    assert client.get("/api/openapi.json").status_code == 200
    records = [
        {"initiative": "A", "customer_impact": 8, "business_impact": 9, "development_effort": 3},
        {"initiative": "B", "customer_impact": "", "business_impact": 1, "development_effort": 9},
    ]
    run = client.post("/api/v1/runs", json={"pack_id": "pdm-prioritization", "records": records}).json()
    assert [r["record_key"] for r in run["results"]] == ["A", "B"]
    assert run["results"][1]["decision"] == "HOLD"
