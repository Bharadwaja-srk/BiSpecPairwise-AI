"""Backend research endpoint + ML snapshot contract (mock services, no DB)."""

from __future__ import annotations

import os
import sys
from contextlib import asynccontextmanager
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "backend"))

os.environ.setdefault("ENABLE_MOCK_ML", "true")
os.environ.setdefault("ENABLE_MOCK_RAG", "true")


@pytest.fixture()
def client(monkeypatch):
    from app.core.config import get_settings
    import app.main as main
    from app.database.connection import db_manager

    class EmptyResult:
        def scalar_one_or_none(self):
            return None

    class TestSession:
        def __init__(self):
            self.pending = []

        async def execute(self, statement):
            return EmptyResult()

        def add(self, obj):
            self.pending.append(obj)

        async def flush(self):
            for obj in self.pending:
                if hasattr(obj, "id") and obj.id is None:
                    obj.id = uuid4()

        async def commit(self):
            return None

        async def close(self):
            return None

    session = TestSession()

    @asynccontextmanager
    async def fake_session():
        yield session

    async def no_db_startup():
        return None

    async def no_db_shutdown():
        return None

    monkeypatch.setattr(main, "init_db", no_db_startup)
    monkeypatch.setattr(main, "close_db", no_db_shutdown)
    monkeypatch.setattr(db_manager, "session", fake_session)

    get_settings.cache_clear()
    import app.services.ml_service as mls
    import app.services.rag_service as rags
    from app.main import create_app

    mls._ml_service = None
    rags._rag_service = None
    app = create_app()
    with TestClient(app) as c:
        yield c
    mls._ml_service = None
    rags._rag_service = None


def test_research_returns_labelled_mock_report(client):
    r = client.post(
        "/api/research",
        json={
            "query": "CD274 + CTLA4 bispecific evidence in HCC",
            "cancer_type": "HCC",
            "target1": "cd274",
            "target2": "ctla4",
            "top_k": 3,
            "prediction_information": {
                "available": True,
                "prediction_score": 0.93,
                "rank": 0,
                "model": "mock-xgboost_pairwise",
                "is_test_fixture": True,
            },
        },
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["target_pair"] == {"target1": "CD274", "target2": "CTLA4"}
    assert body["is_test_fixture"] is True
    assert body["prediction_information"]["prediction_score"] == 0.93
    assert body["provider"] == "mock"
    assert body["supporting_sources"] == []
    assert body["claims_and_citations"] == []


def test_research_rejects_query_indication_that_conflicts_with_selection(client):
    r = client.post(
        "/api/research",
        json={"query": "CD274 + CTLA4 evidence in HCC", "cancer_type": "PDAC", "target1": "CD274", "target2": "CTLA4"},
    )
    assert r.status_code == 422
    assert "conflict" in r.text


def test_research_requires_both_targets(client):
    r = client.post(
        "/api/research",
        json={"query": "CD274 evidence", "target1": "CD274"},
    )
    assert r.status_code == 422


def test_research_rejects_same_targets(client):
    r = client.post(
        "/api/research",
        json={"query": "same target evidence", "target1": "CD274", "target2": "cd274"},
    )
    assert r.status_code == 422


def test_research_rejects_short_query(client):
    r = client.post("/api/research", json={"query": "ab"})
    assert r.status_code == 422


def test_research_rag_failure_is_structured_503(client):
    import app.services.rag_service as rags

    class BrokenRAG:
        async def research(self, payload):
            raise rags.RAGServiceError("RAG service unreachable", "rag_unavailable", 503)

    rags._rag_service = BrokenRAG()
    r = client.post("/api/research", json={"query": "CD274 CTLA4 evidence"})
    assert r.status_code == 503
    body = r.json()
    assert body["error"]["code"] == "rag_unavailable"
    assert "unreachable" in body["error"]["message"]


def test_analyze_forwards_authoritative_prediction_and_fixture_flag(client):
    r = client.post("/api/analyze", json={"target1": "CD274", "target2": "CTLA4"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["prediction"]["prediction_score"] == pytest.approx(0.93)
    info = body["prediction_information"]
    assert info["prediction_score"] == pytest.approx(0.93)
    assert info["is_test_fixture"] is True
    assert body["is_test_fixture"] is True
    assert body["report"]["prediction_information"]["prediction_score"] == pytest.approx(0.93)
    assert body["report"]["is_test_fixture"] is True
