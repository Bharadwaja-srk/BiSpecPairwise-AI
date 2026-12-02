"""HTTP surface: /research, /retrieve, /ingest, health and structured errors."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

import rag.app as rag_app
from rag.retrieval import retriever
from rag.retrieval.vector_store import VectorStore


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "mock")
    monkeypatch.setenv("EMBEDDING_PROVIDER", "hashing")
    monkeypatch.setenv("EMBEDDING_DIM", "128")
    monkeypatch.delenv("VECTOR_STORE_PATH", raising=False)
    retriever._store = VectorStore()
    with TestClient(rag_app.app) as c:
        yield c
    retriever._store = None


def test_health_reports_provider_and_counts(client):
    body = client.get("/health").json()
    assert body["status"] == "ok"
    assert body["llm"]["provider"] == "mock"
    assert body["documents"] == 0
    assert body["embedding"]["index_matches_config"] is True


def test_health_flags_stale_embedding_index(client, monkeypatch):
    client.post(
        "/ingest",
        json={
            "documents": [
                {
                    "text": "CD274 and CTLA4 dual blockade evidence in HCC. " * 20,
                    "title": "HCC paper",
                    "source": "paper",
                    "source_id": "PMID:111",
                }
            ]
        },
    )
    monkeypatch.setenv("EMBEDDING_DIM", "256")
    body = client.get("/health").json()
    assert body["status"] == "degraded"
    assert body["embedding"]["index_matches_config"] is False
    assert body["embedding"]["fingerprint_active"] != body["fingerprints"][0]


def test_ingest_preserves_source_id_and_documents_endpoint(client):
    r = client.post(
        "/ingest",
        json={
            "documents": [
                {
                    "text": "CD274 and CTLA4 dual blockade evidence in HCC. " * 20,
                    "title": "HCC paper",
                    "source": "paper",
                    "url": "https://pubmed.ncbi.nlm.nih.gov/111",
                    "source_id": "PMID:111",
                    "metadata": {"journal": "J"},
                }
            ],
            "chunk_size": 100,
            "overlap": 10,
        },
    )
    assert r.status_code == 200, r.text
    assert r.json()["chunks"] >= 1
    docs = client.get("/documents").json()
    assert docs["total"] >= 1
    assert all(d["source_id"] == "PMID:111" for d in docs["items"])


def test_research_returns_mock_report_with_retrieved_sources(client):
    client.post(
        "/ingest",
        json={
            "documents": [
                {
                    "text": "Dual blockade of CD274 and CTLA4 improved survival in HCC.",
                    "title": "HCC paper",
                    "source": "paper",
                    "source_id": "PMID:111",
                }
            ]
        },
    )
    r = client.post(
        "/research",
        json={"query": "CD274 CTLA4 HCC evidence", "cancer_type": "HCC", "top_k": 3},
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["provider"] == "mock"
    assert body["supporting_sources"][0]["source_id"] == "PMID:111"
    assert body["generation_metadata"]["retrieved_source_ids"] == ["PMID:111"]
    assert body["claims_and_citations"] == []  # mock invents no citations


def test_research_unset_provider_is_explicit_503(client, monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    r = client.post("/research", json={"query": "CD274 CTLA4 evidence"})
    assert r.status_code == 503
    error = r.json()["error"]
    assert error["code"] == "config_error"
    assert "LLM_PROVIDER" in error["message"]


def test_too_many_documents_is_structured_413(client):
    documents = [{"text": "x", "title": f"d{i}"} for i in range(51)]
    r = client.post("/ingest", json={"documents": documents})
    assert r.status_code == 413
    assert r.json()["error"]["code"] == "too_many_documents"


def test_validation_error_is_not_a_report(client):
    r = client.post("/research", json={"query": "ab"})
    assert r.status_code == 422


def test_retrieve_uses_target_pair_query(client):
    client.post(
        "/ingest",
        json={
            "documents": [
                {
                    "text": "Bispecific antibody CD274 CTLA4 clinical trial in cancer.",
                    "title": "trial",
                    "source": "trial-registry",
                    "source_id": "NCT1",
                }
            ]
        },
    )
    body = client.post("/retrieve", json={"target1": "CD274", "target2": "CTLA4"}).json()
    assert body["results"] and body["results"][0]["source_id"] == "NCT1"
