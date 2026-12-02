"""First-class research route: POST /api/research.

Separate from `/api/analyze` because it needs no trained ML model. The RAG
service may still be unavailable or misconfigured; in that case the caller
receives an explicit, structured error — never a fabricated report.
"""

from __future__ import annotations

import logging
import math
from typing import Any

from fastapi import APIRouter, HTTPException

from app.schemas.research import ResearchRequest
from app.services.rag_service import MockRAGService, RAGServiceError

logger = logging.getLogger(__name__)

router = APIRouter()

_CORE_REPORT_FIELDS = (
    "report_id",
    "query",
    "evidence_summary",
    "supporting_sources",
    "claims_and_citations",
    "limitations",
    "final_summary",
    "generation_metadata",
)


def _json_safe(value: Any) -> Any:
    """Recursively replace NaN/Inf so JSON serialisation never fails."""
    if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
        return None
    if isinstance(value, dict):
        return {k: _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    return value


@router.post("/research")
async def research(req: ResearchRequest) -> dict[str, Any]:
    from app.services.rag_service import get_rag_service

    payload = req.model_dump(exclude_none=True)
    rag = get_rag_service()
    try:
        report = await rag.research(payload)
    except RAGServiceError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail={"code": exc.code, "message": str(exc)},
        ) from exc
    except Exception as exc:  # never leak provider internals
        logger.exception("Unexpected research failure")
        raise HTTPException(
            status_code=502,
            detail={
                "code": "rag_error",
                "message": f"research backend failure: {type(exc).__name__}",
            },
        ) from exc

    if not isinstance(report, dict):
        raise HTTPException(
            status_code=502,
            detail={"code": "rag_invalid_response", "message": "RAG returned a non-object report"},
        )
    missing = [f for f in _CORE_REPORT_FIELDS if f not in report]
    if missing:
        raise HTTPException(
            status_code=502,
            detail={
                "code": "rag_invalid_response",
                "message": f"RAG report missing required fields: {', '.join(missing)}",
            },
        )

    # The ML snapshot is authoritative: re-assert it even if a provider echoed
    # something else. The LLM must never alter scores or ranks.
    if req.prediction_information is not None:
        report["prediction_information"] = req.prediction_information
    if isinstance(rag, MockRAGService):
        report["is_test_fixture"] = True
    elif req.is_test_fixture or (req.prediction_information or {}).get("is_test_fixture"):
        report["is_test_fixture"] = True

    return _json_safe(report)
