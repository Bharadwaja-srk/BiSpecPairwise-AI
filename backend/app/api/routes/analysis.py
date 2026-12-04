"""Analysis routes: POST /api/analyze."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import normalize_pair  # noqa: F401 (re-export for tests)
from app.schemas.analysis import AnalysisRequest
from app.services.ml_service import MLServiceError
from app.services.target_store import FeatureStoreError, resolve_feature_record

router = APIRouter()


def _json_safe_features(record: dict) -> dict:
    import math

    features = {}
    for name, value in record.get("features", {}).items():
        features[name] = value if math.isfinite(float(value)) else None
    return features


def _feature_detail(record: dict, code: str, message: str) -> dict:
    return {
        "code": code,
        "message": message,
        "indication": record.get("indication"),
        "target_pair": {"target1": record["target1"], "target2": record["target2"]},
        "feature_status": record.get("feature_status"),
        "readiness_status": record.get("readiness_status"),
        "provenance_status": record.get("provenance_status"),
        "provenance_assessment": record.get("provenance_assessment"),
        "pathway_source_status": record.get("pathway_source_status"),
        "review_reasons": record.get("review_reasons", []),
        "feature_source": record.get("feature_source"),
        "features": _json_safe_features(record),
        "missing_features": record.get("missing_features", []),
        "store_metadata": record.get("store_metadata"),
        "provenance": record.get("provenance"),
    }


def _get_session_optional():
    # Optional DB: degrade gracefully when Postgres is down.
    async def _dep():
        try:
            from app.database.connection import db_manager

            async with db_manager.session() as session:
                yield session
        except Exception:
            yield None

    return _dep


@router.post("/analyze")
async def analyze(req: AnalysisRequest):
    try:
        t1, t2 = req.normalized_pair()
    except ValueError as e:
        raise HTTPException(422, str(e)) from e
    try:
        feature_record = resolve_feature_record(
            t1, t2, req.features, indication=req.cancer_type
        )
    except FeatureStoreError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail={"code": exc.code, "message": str(exc),
                    "indication": req.cancer_type, "target_pair": {"target1": t1, "target2": t2}},
        ) from exc

    # Indication-matched incomplete records are not sent to ML or RAG.
    if feature_record.get("indication") and feature_record["feature_status"] != "complete":
        code = "features_incomplete"
        raise HTTPException(
            status_code=503,
            detail=_feature_detail(
                feature_record,
                code,
                f"{feature_record['indication']} feature data are incomplete; no prediction was requested.",
            ),
        )
    if feature_record.get("indication") and feature_record.get("readiness_status") == "review_required":
        reasons = "; ".join(feature_record.get("review_reasons", []))
        raise HTTPException(
            status_code=503,
            detail=_feature_detail(
                feature_record,
                "feature_provenance_review_required",
                f"{feature_record['indication']} feature provenance requires review; no prediction was requested. {reasons}",
            ),
        )
    from app.services.analysis_service import run_analysis
    from app.database.connection import db_manager

    session = None
    try:
        # Try to enter a session; fall back to None (persistence skipped).
        cm = db_manager.session()
        session = await cm.__aenter__()
    except Exception:
        session = None

    try:
        result = await run_analysis(
            t1,
            t2,
            req.features,
            session=session,
            query=req.query,
            cancer_type=req.cancer_type,
            top_k=req.top_k,
            is_test_fixture=req.is_test_fixture,
            feature_record=feature_record,
        )
        if session is not None:
            try:
                await session.commit()
            except Exception:
                pass
        return result
    except MLServiceError as e:
        code = getattr(e, "code", None) or "ml_service_error"
        raise HTTPException(
            status_code=e.status_code,
            detail=_feature_detail(feature_record, code, str(e)),
        ) from e
    finally:
        if session is not None:
            try:
                await session.close()
            except Exception:
                pass
