"""Backend RAG client: structured errors, payloads, and mock labelling."""

from __future__ import annotations

import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "backend"))


@pytest.mark.asyncio
async def test_research_posts_to_rag_and_parses_report():
    import respx
    from httpx import Response

    from app.services.rag_service import RAGService

    report = {
        "report_id": "r1",
        "query": "q",
        "evidence_summary": "e",
        "supporting_sources": [],
        "claims_and_citations": [],
        "limitations": ["l"],
        "final_summary": "s",
        "generation_metadata": {},
    }
    with respx.mock(base_url="http://rag:8002") as mock:
        route = mock.post("/research").mock(return_value=Response(200, json=report))
        service = RAGService("http://rag:8002", timeout=5.0)
        out = await service.research({"query": "q", "top_k": 3})
        assert out["report_id"] == "r1"
        body = json.loads(route.calls[0].request.content)
        assert body == {"query": "q", "top_k": 3}
        await service.close()


@pytest.mark.asyncio
async def test_rag_error_body_is_preserved():
    import respx
    from httpx import Response

    from app.services.rag_service import RAGService, RAGServiceError

    payload = {"error": {"code": "config_error", "message": "LLM_PROVIDER is not set"}}
    with respx.mock(base_url="http://rag:8002") as mock:
        mock.post("/research").mock(return_value=Response(503, json=payload))
        service = RAGService("http://rag:8002", timeout=5.0)
        with pytest.raises(RAGServiceError) as exc:
            await service.research({"query": "q"})
        assert exc.value.code == "config_error"
        assert exc.value.status_code == 503
        assert "LLM_PROVIDER" in str(exc.value)
        await service.close()


@pytest.mark.asyncio
async def test_rag_unreachable_maps_to_503():
    import respx
    from httpx import ConnectError

    from app.services.rag_service import RAGService, RAGServiceError

    with respx.mock(base_url="http://rag:8002") as mock:
        mock.post("/research").mock(side_effect=ConnectError("no route"))
        service = RAGService("http://rag:8002", timeout=5.0)
        with pytest.raises(RAGServiceError) as exc:
            await service.research({"query": "q"})
        assert exc.value.code == "rag_unavailable"
        assert exc.value.status_code == 503
        await service.close()


@pytest.mark.asyncio
async def test_generate_report_uses_research_timeout(monkeypatch):
    from app.core.config import get_settings
    from app.services.rag_service import RAGService

    monkeypatch.setattr(get_settings(), "RAG_RESEARCH_TIMEOUT", 777.0)
    captured = {}

    async def fake_post(self, path, payload, op, timeout=None):
        captured.update(path=path, timeout=timeout)
        return {}

    monkeypatch.setattr(RAGService, "_post", fake_post)
    service = RAGService("http://rag:8002", timeout=5.0)
    await service.generate_report({"target1": "CD274", "target2": "CTLA4"})
    assert captured == {"path": "/generate-report", "timeout": 777.0}


@pytest.mark.asyncio
async def test_mock_research_is_flagged_fixture():
    from app.services.rag_service import MockRAGService

    out = await MockRAGService().research({"query": "q"})
    assert out["provider"] == "mock"
    assert out["is_test_fixture"] is True
    assert out["claims_and_citations"] == []
    assert out["supporting_sources"] == []
