"""Backend health + validation tests (no DB, no network required)."""

import os
import sys

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

os.environ.setdefault("ENABLE_MOCK_ML", "true")
os.environ.setdefault("ENABLE_MOCK_RAG", "true")


@pytest.fixture()
def client():
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "backend"))
    from app.main import create_app

    app = create_app()
    with TestClient(app) as c:
        yield c


def test_health_degraded_without_db(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] in ("healthy", "degraded")
    assert "database" in body


def test_health_executes_textual_sql(client, monkeypatch):
    """Regression: raw-string SQL is not executable in SQLAlchemy 2.x."""
    import app.main as mainmod
    from sqlalchemy import ClauseElement

    class FakeSession:
        async def execute(self, statement):
            assert isinstance(statement, ClauseElement), "health check must use text()"

    class FakeContext:
        async def __aenter__(self):
            return FakeSession()

        async def __aexit__(self, *args):
            return False

    class FakeDB:
        def session(self):
            return FakeContext()

    monkeypatch.setattr(mainmod, "db_manager", FakeDB())
    body = client.get("/api/health").json()
    assert body["database"] == "connected"
    assert body["status"] == "healthy"


def test_analyze_rejects_same_gene(client):
    r = client.post("/api/analyze", json={"target1": "CD274", "target2": "CD274"})
    assert r.status_code == 422


def test_analyze_rejects_empty(client):
    r = client.post("/api/analyze", json={"target1": "", "target2": "CTLA4"})
    assert r.status_code == 422
