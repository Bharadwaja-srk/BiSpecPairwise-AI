"""First-class research route: POST /api/research.

Separate from `/api/analyze` because it needs no trained ML model. The RAG
service may still be unavailable or misconfigured; in that case the caller
receives an explicit, structured error — never a fabricated report.
"""

from __future__ import annotations

import logging
import math
import re
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError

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
    invalid_fields = [
        name
        for name, valid in (
            ("report_id", isinstance(report.get("report_id"), str)),
            ("final_summary", isinstance(report.get("final_summary"), str)),
            ("supporting_sources", isinstance(report.get("supporting_sources"), list)),
            ("claims_and_citations", isinstance(report.get("claims_and_citations"), list)),
            ("limitations", isinstance(report.get("limitations"), list)),
            ("generation_metadata", isinstance(report.get("generation_metadata"), dict)),
        )
        if not valid
    ]
    if invalid_fields:
        raise HTTPException(
            status_code=502,
            detail={
                "code": "rag_invalid_response",
                "message": f"RAG report has invalid field types: {', '.join(invalid_fields)}",
            },
        )

    # Reject an indication contradiction before replacing any generated value
    # or persisting the report. A silent overwrite would conceal downstream drift.
    requested_indication = req.cancer_type
    generated_indication = report.get("cancer_type")
    if (
        requested_indication
        and generated_indication
        and str(generated_indication).strip().upper() != requested_indication
    ):
        raise HTTPException(
            status_code=502,
            detail={
                "code": "rag_indication_mismatch",
                "message": (
                    f"RAG returned indication {str(generated_indication).strip().upper()} "
                    f"for a request scoped to {requested_indication}; report was not saved."
                ),
            },
        )

    # Keep the requested context explicit in the persisted JSON and relational column.
    report["query"] = req.query
    if requested_indication:
        report["cancer_type"] = requested_indication
        report["requested_cancer_type"] = requested_indication

    # The ML snapshot is authoritative: re-assert it even if a provider echoed
    # something else. The LLM must never alter scores or ranks.
    if req.prediction_information is not None:
        report["prediction_information"] = req.prediction_information
    generation_metadata = report.get("generation_metadata")
    generation_metadata = generation_metadata if isinstance(generation_metadata, dict) else {}
    prediction_information = req.prediction_information or report.get("prediction_information")
    prediction_fixture = (
        isinstance(prediction_information, dict) and prediction_information.get("is_test_fixture")
    )
    provider = str(report.get("provider") or generation_metadata.get("provider") or "")
    model = str(report.get("model") or generation_metadata.get("model") or "")
    if (
        isinstance(rag, MockRAGService)
        or req.is_test_fixture
        or prediction_fixture
        or generation_metadata.get("is_test_fixture")
        or generation_metadata.get("status") == "mock"
        or provider.lower().startswith("mock")
        or model.lower().startswith("mock")
        or report.get("is_test_fixture")
    ):
        report["is_test_fixture"] = True

    report = _json_safe(report)
    report_id = report.get("report_id")
    if not isinstance(report_id, str) or not re.fullmatch(r"[A-Za-z0-9._:-]{1,100}", report_id):
        raise HTTPException(
            status_code=502,
            detail={"code": "rag_invalid_response", "message": "RAG returned an invalid report_id"},
        )

    from app.database.connection import db_manager
    from app.services.research_persistence import ResearchReportConflict, persist_research_report

    try:
        async with db_manager.session() as session:
            saved = await persist_research_report(session, report)
        report["persistence"] = "persisted"
        report["created_at"] = saved.created_at.isoformat() if saved.created_at else None
    except ResearchReportConflict as exc:
        raise HTTPException(
            status_code=409,
            detail={"code": "research_report_id_conflict", "message": str(exc)},
        ) from exc
    except IntegrityError as exc:
        logger.exception("Research report persistence constraint failed")
        raise HTTPException(
            status_code=409,
            detail={"code": "research_report_id_conflict", "message": "Research report ID already exists."},
        ) from exc
    except Exception as exc:
        logger.exception("Research report persistence failed")
        raise HTTPException(
            status_code=503,
            detail={
                "code": "research_report_persistence_unavailable",
                "message": "The research report was generated but could not be saved. Retry after database connectivity is restored.",
            },
        ) from exc

    return report



class CitationChallengeRequest(BaseModel):
    quote: str = Field(max_length=300)


@router.post("/research/citation-challenge")
async def citation_challenge(req: CitationChallengeRequest) -> dict:
    from app.services.rag_service import get_rag_service

    rag = get_rag_service()
    if isinstance(rag, MockRAGService):
        raise HTTPException(503, detail={"code": "rag_unavailable", "message": "Start the RAG service to run the citation challenge."})
    try:
        return await rag.citation_challenge(req.quote)
    except RAGServiceError as exc:
        raise HTTPException(exc.status_code, detail={"code": exc.code, "message": str(exc)}) from exc
