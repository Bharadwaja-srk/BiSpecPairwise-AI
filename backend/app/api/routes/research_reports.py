"""History and retrieval endpoints for standalone RAG research reports."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Path, Query
from sqlalchemy import select

from app.models.database import ResearchReport

router = APIRouter()
_REPORT_ID = r"^[A-Za-z0-9._:-]+$"


def _history_item(row: ResearchReport) -> dict:
    metadata = row.report_data.get("generation_metadata", {})
    return {
        "report_id": row.report_id,
        "query": row.query,
        "cancer_type": row.cancer_type,
        "created_at": row.created_at.isoformat() if row.created_at else None,
        "is_test_fixture": row.is_test_fixture,
        "provider": row.provider,
        "model": row.model_name,
        "source_count": len(row.source_references or []),
        "citation_validation": row.citation_validation,
        "generation_metadata": metadata,
    }


@router.get("/research-reports")
async def list_research_reports(
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    from app.database.connection import db_manager

    try:
        async with db_manager.session() as session:
            result = await session.execute(
                select(ResearchReport)
                .order_by(ResearchReport.created_at.desc(), ResearchReport.report_id.asc())
                .limit(limit)
                .offset(offset)
            )
            rows = result.scalars().all()
            return {"items": [_history_item(row) for row in rows], "limit": limit, "offset": offset}
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail={"code": "research_report_store_unavailable", "message": "Research report history is unavailable."},
        ) from exc


@router.get("/research-reports/{report_id}")
async def get_research_report(
    report_id: str = Path(..., min_length=1, max_length=100, pattern=_REPORT_ID),
):
    from app.database.connection import db_manager

    try:
        async with db_manager.session() as session:
            result = await session.execute(
                select(ResearchReport).where(ResearchReport.report_id == report_id)
            )
            row = result.scalar_one_or_none()
            if row is None:
                raise HTTPException(
                    status_code=404,
                    detail={"code": "research_report_not_found", "message": "Research report not found."},
                )
            return {
                "report_id": row.report_id,
                "query": row.query,
                "cancer_type": row.cancer_type,
                "created_at": row.created_at.isoformat() if row.created_at else None,
                "is_test_fixture": row.is_test_fixture,
                "provider": row.provider,
                "model": row.model_name,
                "supporting_sources": row.source_references or [],
                "citation_validation": row.citation_validation,
                "report": row.report_data,
            }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail={"code": "research_report_store_unavailable", "message": "Research report retrieval is unavailable."},
        ) from exc
