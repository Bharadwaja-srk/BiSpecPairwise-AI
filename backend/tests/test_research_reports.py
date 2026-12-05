"""Research-report persistence and route behavior with a fake async session."""

from __future__ import annotations

import asyncio
import os
import sys
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi import HTTPException

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "backend"))


class Result:
    def __init__(self, scalar=None, rows=None):
        self.scalar = scalar
        self.rows = rows or []

    def scalar_one_or_none(self):
        return self.scalar

    def scalars(self):
        return self

    def all(self):
        return self.rows


class FakeSession:
    def __init__(self, results=None):
        self.results = list(results or [])
        self.added = []

    async def execute(self, statement):
        return self.results.pop(0) if self.results else Result()

    def add(self, obj):
        self.added.append(obj)
        if getattr(obj, "created_at", None) is None and hasattr(obj, "report_data"):
            obj.created_at = datetime.now(timezone.utc)

    async def flush(self):
        return None

    async def commit(self):
        return None


def install_session(monkeypatch, session=None, error=None):
    from app.database.connection import db_manager

    @asynccontextmanager
    async def fake_session():
        if error:
            raise error
        yield session or FakeSession()

    monkeypatch.setattr(db_manager, "session", fake_session)


def report_payload(report_id="report-001", fixture=False):
    return {
        "report_id": report_id,
        "query": "Evidence for the requested target combination",
        "cancer_type": "NSCLC",
        "requested_cancer_type": "NSCLC",
        "target_pair": {"target1": "CD274", "target2": "CTLA4"},
        "evidence_summary": "Only the returned source evidence is summarized.",
        "biological_rationale": "Interpretation from the configured service.",
        "cancer_relevance": "Relevance assessment.",
        "mechanism": "Mechanistic interpretation.",
        "supporting_sources": [{
            "source_id": "PMID:123", "source_title": "Study 123", "source_type": "paper",
            "source_url": "https://example.org/study", "snippet": "A source snippet returned by RAG.",
            "relevance_score": 0.8,
        }],
        "claims_and_citations": [{
            "claim_id": "claim-1", "claim": "Source-backed statement", "nature": "evidence",
            "source_ids": ["PMID:123"], "support_status": "verified",
        }],
        "limitations": ["Limited source coverage."],
        "final_summary": "Cautious returned summary.",
        "provider": "ollama", "model": "qwen3:8b",
        "generation_metadata": {"provider": "ollama", "model": "qwen3:8b", "validation": {"status": "passed", "warnings": []}},
        "is_test_fixture": fixture,
    }


def install_rag(monkeypatch, report):
    import app.services.rag_service as rag_service

    class FakeRAG:
        async def research(self, payload):
            print("fake rag", flush=True)
            assert payload["query"] == report["query"]
            return dict(report)

    monkeypatch.setattr(rag_service, "_rag_service", FakeRAG())


def test_research_persists_full_report_using_original_id_and_fixture_flag(monkeypatch):
    from app.api.routes.research import research
    from app.schemas.research import ResearchRequest

    payload = report_payload("fixture-report-7", fixture=True)
    install_rag(monkeypatch, payload)
    session = FakeSession([Result()])  # no existing report with this identifier
    install_session(monkeypatch, session)

    response = asyncio.run(research(ResearchRequest(query=payload["query"], cancer_type="NSCLC")))

    assert response["report_id"] == "fixture-report-7"
    assert response["persistence"] == "persisted"
    assert response["created_at"]
    saved = session.added[0]
    assert saved.report_id == "fixture-report-7"
    assert saved.query == payload["query"]
    assert saved.cancer_type == "NSCLC"
    assert saved.source_references[0]["source_id"] == "PMID:123"
    assert saved.citation_validation["status"] == "passed"
    assert saved.provider == "ollama" and saved.model_name == "qwen3:8b"
    assert saved.is_test_fixture is True
    assert saved.report_data["final_summary"] == payload["final_summary"]
    assert saved.report_data["requested_cancer_type"] == "NSCLC"


def test_history_lists_saved_research_reports(monkeypatch):
    from app.api.routes.research_reports import list_research_reports
    from app.models.database import ResearchReport

    report = report_payload("history-1", fixture=True)
    row = ResearchReport(
        report_id="history-1", query="Question", cancer_type="HCC", report_data=report,
        source_references=report["supporting_sources"], citation_validation={"status": "passed"},
        provider="ollama", model_name="qwen3:8b", is_test_fixture=True,
    )
    row.created_at = datetime(2026, 12, 3, tzinfo=timezone.utc)
    install_session(monkeypatch, FakeSession([Result(rows=[row])]))

    response = asyncio.run(list_research_reports(limit=25, offset=0))
    item = response["items"][0]
    assert item["report_id"] == "history-1"
    assert item["query"] == "Question" and item["cancer_type"] == "HCC"
    assert item["is_test_fixture"] is True
    assert item["source_count"] == 1
    assert item["citation_validation"]["status"] == "passed"


def test_research_report_detail_and_unknown_ids(monkeypatch):
    from app.api.routes.research_reports import get_research_report
    from app.models.database import ResearchReport

    report = report_payload("detail-1")
    row = ResearchReport(
        report_id="detail-1", query=report["query"], cancer_type="NSCLC", report_data=report,
        source_references=report["supporting_sources"], citation_validation=report["generation_metadata"]["validation"],
        provider="ollama", model_name="qwen3:8b", is_test_fixture=False,
    )
    row.created_at = datetime.now(timezone.utc)
    install_session(monkeypatch, FakeSession([Result(scalar=row)]))
    response = asyncio.run(get_research_report("detail-1"))
    assert response["report_id"] == "detail-1"
    assert response["report"]["final_summary"] == report["final_summary"]
    assert response["requested_cancer_type"] == "NSCLC"
    assert response["indication_consistency"]["status"] == "consistent"
    assert response["supporting_sources"][0]["source_id"] == "PMID:123"

    install_session(monkeypatch, FakeSession([Result(scalar=None)]))
    with pytest.raises(HTTPException) as error:
        asyncio.run(get_research_report("not-found"))
    assert error.value.status_code == 404
    assert error.value.detail["code"] == "research_report_not_found"


def test_legacy_report_with_query_indication_conflict_is_flagged_on_retrieval(monkeypatch):
    from app.api.routes.research_reports import get_research_report
    from app.models.database import ResearchReport

    report = report_payload("legacy-indication-mismatch")
    report["query"] = "Investigate CD274 + CTLA4 in HCC"
    report.pop("requested_cancer_type")
    row = ResearchReport(
        report_id="legacy-indication-mismatch", query=report["query"], cancer_type="PDAC", report_data=report,
        source_references=report["supporting_sources"], citation_validation={}, provider="ollama",
        model_name="qwen3:8b", is_test_fixture=False,
    )
    row.created_at = datetime.now(timezone.utc)
    install_session(monkeypatch, FakeSession([Result(scalar=row)]))

    response = asyncio.run(get_research_report("legacy-indication-mismatch"))
    assert response["indication_consistency"]["status"] == "mismatch"
    assert response["indication_consistency"]["query_mentions"] == ["HCC"]
    assert response["requested_cancer_type"] is None


def test_generated_indication_mismatch_is_rejected_before_persistence(monkeypatch):
    from app.api.routes.research import research
    from app.schemas.research import ResearchRequest

    payload = report_payload("mismatched-report")
    payload["cancer_type"] = "PDAC"
    payload["query"] = "CD274 + CTLA4 evidence"
    install_rag(monkeypatch, payload)
    session = FakeSession([Result()])
    install_session(monkeypatch, session)

    request = ResearchRequest(query="CD274 + CTLA4 evidence", cancer_type="HCC")
    with pytest.raises(HTTPException) as error:
        asyncio.run(research(request))
    assert error.value.status_code == 502
    assert error.value.detail["code"] == "rag_indication_mismatch"
    assert session.added == []


def test_database_failure_is_explicit_for_persistence_and_history(monkeypatch):
    from app.api.routes.research import research
    from app.api.routes.research_reports import list_research_reports
    from app.schemas.research import ResearchRequest

    payload = report_payload("db-failure")
    install_rag(monkeypatch, payload)
    install_session(monkeypatch, error=RuntimeError("database unavailable"))
    with pytest.raises(HTTPException) as post_error:
        asyncio.run(research(ResearchRequest(query=payload["query"])))
    assert post_error.value.status_code == 503
    assert post_error.value.detail["code"] == "research_report_persistence_unavailable"

    with pytest.raises(HTTPException) as list_error:
        asyncio.run(list_research_reports())
    assert list_error.value.status_code == 503
    assert list_error.value.detail["code"] == "research_report_store_unavailable"


def test_existing_ml_analysis_report_route_stays_compatible(monkeypatch):
    from app.api.routes.reports import get_report

    analysis_id = uuid4()
    analysis = SimpleNamespace(id=analysis_id, status=SimpleNamespace(value="completed"))
    prediction = SimpleNamespace(prediction_score=0.7, rank=3, model_version="xgb-pairwise")
    saved_report = SimpleNamespace(
        summary="ML-linked report", biological_interpretation="Interpretation", mechanistic_rationale="Rationale",
        safety_considerations="Safety unavailable", clinical_evidence="Evidence", retrieved_evidence=[],
        limitations=[], confidence="low", query="question", cancer_type="HCC", evidence_summary="Summary",
        biological_rationale="Bio rationale", cancer_relevance="Relevance", mechanism="Mechanism",
        ml_prediction_interpretation="Model interpretation", claims_and_citations=[], prediction_information=None,
        generation_metadata={}, is_test_fixture=False, model_name="model-v1",
    )
    install_session(monkeypatch, FakeSession([Result(scalar=analysis), Result(scalar=prediction), Result(scalar=saved_report)]))

    response = asyncio.run(get_report(analysis_id))
    assert response["analysis_id"] == str(analysis_id)
    assert response["prediction"]["model"] == "xgb-pairwise"
    assert response["report"]["summary"] == "ML-linked report"


def test_reused_report_id_does_not_overwrite_existing_row(monkeypatch):
    from app.api.routes.research import research
    from app.schemas.research import ResearchRequest

    payload = report_payload("existing-id")
    install_rag(monkeypatch, payload)
    install_session(monkeypatch, FakeSession([Result(scalar="existing-id")]))
    with pytest.raises(HTTPException) as error:
        asyncio.run(research(ResearchRequest(query=payload["query"])))
    assert error.value.status_code == 409
    assert error.value.detail["code"] == "research_report_id_conflict"
