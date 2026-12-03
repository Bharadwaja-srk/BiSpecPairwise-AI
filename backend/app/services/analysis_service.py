"""
Analysis orchestration: Backend -> ML -> RAG -> structured response.

Route handlers stay thin; all logic lives here.
DB persistence is best-effort (degrade gracefully when Postgres is down).
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Optional

logger = logging.getLogger(__name__)


def _discretize_local(features: dict[str, float]) -> dict[str, str]:
    """Fallback discretization using ML Table-5 bins without importing ml internals."""
    try:
        from ml.explainability.feature_importance import discretize

        return {k: discretize(k, float(v)) for k, v in features.items()}
    except Exception:
        return {k: str(v) for k, v in features.items()}


def _json_safe(obj):
    """Recursively convert NaN/Inf floats to None so Starlette JSONResponse never crashes.

    Missing features are still explicitly listed in `missing_features` + `feature_status`.
    """
    import math

    if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
        return None
    if isinstance(obj, dict):
        return {k: _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    return obj


async def run_analysis(
    target1: str,
    target2: str,
    supplied_features: Optional[dict[str, float]] = None,
    session=None,
    *,
    query: Optional[str] = None,
    cancer_type: Optional[str] = None,
    top_k: int = 5,
    is_test_fixture: bool = False,
    feature_record: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    from app.api.dependencies import normalize_pair
    from app.services.ml_service import get_ml_service
    from app.services.target_store import feature_status, resolve_feature_record

    t1, t2 = normalize_pair(target1, target2)
    resolved = feature_record or resolve_feature_record(
        t1, t2, supplied_features, indication=cancer_type
    )
    features = resolved["features"]
    missing = resolved["missing_features"]
    source = resolved["feature_source"]

    ml = get_ml_service()
    ml_resp = await ml.predict(t1, t2, features, indication=resolved.get("indication"))

    status = feature_status(missing)
    # If caller gave partial features but ML echoed NaNs, extend missing list
    import math

    nan_keys = [k for k, v in ml_resp.features.items() if isinstance(v, float) and math.isnan(v)]
    all_missing = sorted(set(missing) | set(nan_keys))
    status = feature_status(all_missing)

    discretized = _discretize_local(ml_resp.features)
    importance = ml_resp.sorted_importance()

    # The ML snapshot is forwarded verbatim (NaN -> null); the LLM may only
    # interpret it. Mock-model output is always labelled a test fixture.
    model_name = str(ml_resp.model or "")
    fixture = bool(is_test_fixture or model_name.startswith("mock"))
    prediction_information = _json_safe(
        {
            "available": True,
            "is_test_fixture": fixture,
            "prediction_score": ml_resp.prediction_score,
            "rank": ml_resp.rank,
            "model": model_name or None,
            "model_version": model_name or None,
            "features": ml_resp.features,
            "feature_importance": ml_resp.feature_importance,
        }
    )
    research_query = (query or "").strip() or (
        f"Assess bispecific antibody target pair {t1} + {t2}"
        + (f" in {cancer_type}" if cancer_type else "")
    )

    # RAG (degrade gracefully)
    report: Optional[dict[str, Any]] = None
    evidence: list[dict[str, Any]] = []
    rag_error: Optional[str] = None
    try:
        from app.services.rag_service import get_rag_service

        rag = get_rag_service()
        payload = {
            "target1": t1,
            "target2": t2,
            "prediction": {
                "prediction_score": ml_resp.prediction_score,
                "rank": ml_resp.rank,
                "model": ml_resp.model,
            },
            "prediction_information": prediction_information,
            "features": _json_safe(dict(ml_resp.features)),
            "feature_importance": _json_safe(dict(ml_resp.feature_importance)),
            "discretized_features": discretized,
            "query": research_query,
            "cancer_type": cancer_type,
            "top_k": top_k,
            "is_test_fixture": fixture,
        }
        report = await rag.generate_report(payload)
        evidence = report.get("retrieved_evidence", []) if isinstance(report, dict) else []
        if isinstance(report, dict):
            # Never let a provider change the authoritative ML snapshot.
            report["prediction_information"] = prediction_information
            report["is_test_fixture"] = fixture
            report.setdefault("query", research_query)
            report.setdefault("cancer_type", cancer_type)
    except Exception as e:
        logger.warning("RAG report failed for %s-%s: %s", t1, t2, e)
        code = getattr(e, "code", None)
        rag_error = f"{code}: {e}" if code else f"RAG unavailable: {type(e).__name__}: {e}"

    now = datetime.now(timezone.utc)
    response: dict[str, Any] = {
        "target1": t1,
        "target2": t2,
        "status": "completed",
        "prediction": {
            "prediction_score": ml_resp.prediction_score,
            "rank": ml_resp.rank,
            "features": ml_resp.features,
            "discretized_features": discretized,
            "missing_features": all_missing,
            "feature_status": status,
            "feature_source": source,
            "indication": resolved.get("indication"),
            "feature_provenance": resolved.get("provenance"),
            "feature_store": resolved.get("store_metadata"),
            "feature_importance": importance,
            "model": ml_resp.model,
        },
        "retrieved_evidence": evidence,
        "report": report,
        "prediction_information": prediction_information,
        "is_test_fixture": fixture,
        "rag_error": rag_error,
        "persistence": "skipped",
        "created_at": now.isoformat(),
        "completed_at": now.isoformat(),
    }

    # Best-effort DB persistence
    if session is not None:
        try:
            from app.services.persistence import persist_analysis

            analysis_id = await persist_analysis(session, t1, t2, ml_resp, report, evidence)
            response["analysis_id"] = str(analysis_id)
            response["persistence"] = "persisted"
        except Exception as e:
            logger.warning("DB persistence skipped: %s", e)
            response["persistence"] = "skipped"

    return _json_safe(response)
