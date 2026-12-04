"""Ranking routes: GET /api/ranking."""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from app.services.ml_service import MLServiceError
from app.services.target_store import FeatureStoreError, resolve_feature_record

router = APIRouter()

# Small dev candidate set (NOT real biology) used when caller supplies no pairs.
_DEV_CANDIDATES = [
    ("CD274", "CTLA4"),
    ("PDCD1", "CTLA4"),
    ("EGFR", "ERBB2"),
    ("CD47", "ERBB2"),
]


def _candidate_feature_detail(record: dict) -> dict:
    import math

    return {
        "target1": record["target1"],
        "target2": record["target2"],
        "indication": record.get("indication"),
        "feature_status": record.get("feature_status"),
        "readiness_status": record.get("readiness_status"),
        "provenance_status": record.get("provenance_status"),
        "provenance_assessment": record.get("provenance_assessment"),
        "pathway_source_status": record.get("pathway_source_status"),
        "review_reasons": record.get("review_reasons", []),
        "feature_source": record.get("feature_source"),
        "features": {
            name: value if math.isfinite(float(value)) else None
            for name, value in record.get("features", {}).items()
        },
        "missing_features": record.get("missing_features", []),
        "store_metadata": record.get("store_metadata"),
        "provenance": record.get("provenance"),
    }


@router.get("/ranking")
async def get_ranking(
    top_k: int = Query(default=10, ge=1, le=100),
    candidate: Optional[list[str]] = Query(default=None, description="Repeatable 'T1:T2' pairs"),
    indication: Optional[str] = Query(default=None, description="HCC, HNSCC, NSCLC, or PDAC"),
):
    from app.services.ml_service import get_ml_service

    pairs: list[tuple[str, str]] = []
    for c in candidate or []:
        if ":" in c:
            a, b = c.split(":", 1)
            a, b = a.strip().upper(), b.strip().upper()
            if a and b and a != b:
                pairs.append((a, b))
    # Per docs/api/api.md: caller-supplied pairs are scored as given; with no
    # params a small clearly-marked dev set is used (never real biology).
    source = "caller-supplied"
    if not pairs:
        pairs = _DEV_CANDIDATES[:]
        source = "dev-candidates (NOT real biology)"

    candidates = []
    records = []
    response_indication = indication.strip().upper() if indication and indication.strip() else None
    for a, b in pairs[:top_k]:
        try:
            record = resolve_feature_record(a, b, indication=indication)
        except FeatureStoreError as exc:
            raise HTTPException(
                status_code=exc.status_code,
                detail={"code": exc.code, "message": str(exc), "indication": response_indication,
                        "target_pair": {"target1": a, "target2": b}},
            ) from exc
        if indication and record["feature_status"] != "complete":
            raise HTTPException(
                status_code=503,
                detail={"code": "features_incomplete", "indication": record["indication"],
                        "message": f"{record['indication']} feature data are incomplete; no ranking was requested.",
                        "candidate": _candidate_feature_detail(record)},
            )
        if indication and record.get("readiness_status") == "review_required":
            raise HTTPException(
                status_code=503,
                detail={
                    "code": "feature_provenance_review_required",
                    "indication": record["indication"],
                    "message": f"{record['indication']} feature provenance requires review; no ranking was requested.",
                    "candidate": _candidate_feature_detail(record),
                },
            )
        records.append(record)
        candidates.append({"target1": a, "target2": b, "features": record["features"],
                           "indication": record.get("indication")})

    ml = get_ml_service()
    try:
        ranked = await ml.rank_candidates(candidates, top_k=top_k)
    except MLServiceError as e:
        raise HTTPException(
            status_code=e.status_code,
            detail={"code": getattr(e, "code", None) or "ml_service_error",
                    "message": str(e),
                    "indication": response_indication,
                    "feature_results": [_candidate_feature_detail(record) for record in records]},
        ) from e
    return {
        "items": [
            {
                "rank": r.rank,
                "target1": r.target1,
                "target2": r.target2,
                "prediction_score": r.prediction_score,
                "model": r.model,
            }
            for r in ranked.results
        ],
        "total": len(ranked.results),
        "source": source,
    }
