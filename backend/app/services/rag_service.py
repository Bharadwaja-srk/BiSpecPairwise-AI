"""RAG Service HTTP client for BSPAI Backend.

Talks to the standalone RAG service (rag/app.py) over HTTP:
  POST /research        {query,cancer_type?,target1?,target2?,top_k?,prediction_information?}
  POST /generate-report {target1,target2,prediction,features,feature_importance,...}
  POST /retrieve        {target1,target2,top_k}
  GET  /health

RAG failure must degrade gracefully for /api/analyze (report=null + rag_error)
but /api/research returns an explicit error: never a fabricated report.
"""

from __future__ import annotations

import logging
from typing import Any, Optional

import httpx

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class RAGServiceError(Exception):
    """Controlled RAG-service error with a stable code and HTTP status."""

    def __init__(self, message: str, code: str = "rag_error", status_code: int = 502):
        super().__init__(message)
        self.code = code
        self.status_code = status_code


class RAGService:
    def __init__(self, base_url: str, timeout: float = 60.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._client: Optional[httpx.AsyncClient] = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=httpx.Timeout(self.timeout),
                headers={"Content-Type": "application/json"},
            )
        return self._client

    async def close(self) -> None:
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None

    def _raise_for_response(self, response: httpx.Response, op: str) -> None:
        if response.status_code < 400:
            return
        code, message = "rag_error", f"RAG service error ({op}) HTTP {response.status_code}"
        try:
            body = response.json()
            error = body.get("error", body)
            if isinstance(error, dict):
                code = str(error.get("code") or code)
                message = str(error.get("message") or message)
            elif isinstance(error, str):
                message = error
        except Exception:
            pass
        status = 429 if response.status_code == 429 else (response.status_code if response.status_code in (503, 504) else 502)
        raise RAGServiceError(message, code, status)

    async def _post(self, path: str, payload: dict[str, Any], op: str, timeout: float | None = None) -> dict[str, Any]:
        client = await self._get_client()
        try:
            response = await client.post(path, json=payload, timeout=timeout or self.timeout)
        except httpx.TimeoutException as exc:
            raise RAGServiceError(f"RAG service timeout after {timeout or self.timeout}s ({op})", "rag_timeout", 504) from exc
        except httpx.ConnectError as exc:
            raise RAGServiceError(f"RAG service unreachable at {self.base_url}", "rag_unavailable", 503) from exc
        except httpx.HTTPError as exc:
            raise RAGServiceError(f"RAG transport error ({op}): {type(exc).__name__}", "rag_unavailable", 503) from exc
        self._raise_for_response(response, op)
        try:
            return response.json()
        except Exception as exc:
            raise RAGServiceError("RAG returned a non-JSON response", "rag_invalid_response", 502) from exc

    async def generate_report(self, payload: dict[str, Any]) -> dict[str, Any]:
        # LLM-backed: use the same long timeout as /research, otherwise a local
        # model would be cut off at the general 60 s RAG timeout.
        settings = get_settings()
        return await self._post(
            "/generate-report", payload, "generate-report", timeout=settings.RAG_RESEARCH_TIMEOUT
        )

    async def research(self, payload: dict[str, Any]) -> dict[str, Any]:
        settings = get_settings()
        return await self._post(
            "/research", payload, "research", timeout=settings.RAG_RESEARCH_TIMEOUT
        )

    async def citation_challenge(self, quote: str) -> dict[str, Any]:
        return await self._post("/citation-challenge", {"quote": quote}, "citation-challenge", timeout=5.0)

    async def retrieve(self, target1: str, target2: str, top_k: int = 5) -> list[dict[str, Any]]:
        data = await self._post(
            "/retrieve", {"target1": target1, "target2": target2, "top_k": top_k}, "retrieve"
        )
        return data.get("results", data.get("evidence", []))

    async def health_check(self) -> bool:
        try:
            client = await self._get_client()
            response = await client.get("/health", timeout=5.0)
            return response.status_code == 200
        except Exception:
            return False


class MockRAGService(RAGService):
    """Deterministic mock — clearly labelled, no fabricated citations."""

    def __init__(self):
        self.base_url = "mock"
        self.timeout = 0

    async def generate_report(self, payload: dict[str, Any]) -> dict[str, Any]:
        t1, t2 = payload.get("target1", "?"), payload.get("target2", "?")
        pred = payload.get("prediction", {})
        return {
            "report_id": "mock-report",
            "query": payload.get("query") or f"Assess {t1} + {t2}",
            "cancer_type": payload.get("cancer_type"),
            "target_pair": {"target1": t1, "target2": t2},
            "prediction_information": payload.get("prediction_information"),
            "summary": f"Mock interpretation of {t1}+{t2} (score {pred.get('prediction_score')}).",
            "prediction": {"score": pred.get("prediction_score"), "rank": pred.get("rank", 0)},
            "evidence_summary": "Mock: no retrieved evidence.",
            "biological_rationale": "Mock: feature-driven interpretation placeholder — not real biology.",
            "cancer_relevance": "Mock: cancer relevance placeholder.",
            "mechanism": "Mock: mechanistic rationale placeholder.",
            "biological_interpretation": "Mock: feature-driven interpretation placeholder — not real biology.",
            "mechanistic_rationale": "Mock: mechanistic rationale placeholder.",
            "safety_considerations": "Mock: safety must be assessed from real tumor/normal expression; no claim made.",
            "clinical_evidence": "Mock: no retrieved clinical trials; no efficacy claimed.",
            "supporting_sources": [],
            "claims_and_citations": [],
            "llm_interpretation": "Mock interpretation.",
            "retrieved_evidence": [],
            "limitations": ["Mock RAG — no real biomedical evidence retrieved.", "ML score is not a clinical probability."],
            "final_summary": "Mock summary.",
            "confidence": "low",
            "provider": "mock",
            "model": "mock-llm",
            "model_name": "mock-llm",
            "generation_metadata": {"provider": "mock", "model": "mock-llm", "status": "mock"},
            "is_test_fixture": True,
        }

    async def research(self, payload: dict[str, Any]) -> dict[str, Any]:
        query = payload.get("query", "")
        return {
            "report_id": "mock-report",
            "query": query,
            "cancer_type": payload.get("cancer_type"),
            "target_pair": (
                {"target1": payload["target1"], "target2": payload["target2"]}
                if payload.get("target1") and payload.get("target2")
                else None
            ),
            "prediction_information": payload.get("prediction_information"),
            "summary": "Mock research summary — not real biomedical evidence.",
            "evidence_summary": "Mock: retrieval was not performed.",
            "biological_rationale": "Mock: not real biology.",
            "cancer_relevance": "Mock: no real evidence.",
            "mechanism": "Mock: no mechanism established.",
            "biological_interpretation": "Mock: not real biology.",
            "mechanistic_rationale": "Mock: no mechanism established.",
            "safety_considerations": "Mock: no safety assessment.",
            "clinical_evidence": "Mock: no clinical evidence.",
            "supporting_sources": [],
            "claims_and_citations": [],
            "llm_interpretation": "Mock interpretation only.",
            "retrieved_evidence": [],
            "limitations": ["Mock RAG — no retrieval.", "Configure a real provider for evidence-backed reports."],
            "final_summary": "Mock research summary.",
            "confidence": "low",
            "provider": "mock",
            "model": "mock-llm",
            "model_name": "mock-llm",
            "generation_metadata": {"provider": "mock", "model": "mock-llm", "status": "mock"},
            "is_test_fixture": True,
        }

    async def retrieve(self, target1: str, target2: str, top_k: int = 5) -> list[dict[str, Any]]:
        return []

    async def health_check(self) -> bool:
        return True

    async def close(self) -> None:
        pass


_rag_service: Optional[RAGService] = None


def get_rag_service() -> RAGService:
    global _rag_service
    if _rag_service is None:
        settings = get_settings()
        if settings.ENABLE_MOCK_RAG or settings.ENABLE_MOCK_LLM:
            logger.info("Using mock RAG service")
            _rag_service = MockRAGService()
        else:
            _rag_service = RAGService(settings.RAG_SERVICE_URL, settings.RAG_SERVICE_TIMEOUT)
    return _rag_service


async def close_rag_service() -> None:
    global _rag_service
    if _rag_service:
        await _rag_service.close()
        _rag_service = None
