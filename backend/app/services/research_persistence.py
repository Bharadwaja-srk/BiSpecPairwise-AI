"""Persistence operations for standalone RAG research reports."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from app.models.database import ResearchReport


class ResearchReportConflict(Exception):
    """A provider reused an already persisted report identifier."""


async def persist_research_report(session, report: dict[str, Any]) -> ResearchReport:
    report_id = report["report_id"]
    existing = await session.execute(
        select(ResearchReport.report_id).where(ResearchReport.report_id == report_id)
    )
    if existing.scalar_one_or_none() is not None:
        raise ResearchReportConflict(f"research report ID already exists: {report_id}")

    metadata = report.get("generation_metadata")
    metadata = metadata if isinstance(metadata, dict) else {}
    provider = report.get("provider") or metadata.get("provider")
    model = report.get("model") or report.get("model_name") or metadata.get("model")
    prediction = report.get("prediction_information")
    fixture = bool(
        report.get("is_test_fixture")
        or metadata.get("is_test_fixture")
        or metadata.get("status") == "mock"
        or (isinstance(prediction, dict) and prediction.get("is_test_fixture"))
        or str(provider or "").lower().startswith("mock")
        or str(model or "").lower().startswith("mock")
    )
    validation = metadata.get("validation")
    row = ResearchReport(
        report_id=report_id,
        query=str(report["query"]),
        cancer_type=report.get("cancer_type"),
        report_data=report,
        source_references=report.get("supporting_sources", []),
        citation_validation=validation if isinstance(validation, dict) else None,
        provider=str(provider) if provider is not None else None,
        model_name=str(model) if model is not None else None,
        is_test_fixture=fixture,
    )
    session.add(row)
    await session.flush()
    return row
