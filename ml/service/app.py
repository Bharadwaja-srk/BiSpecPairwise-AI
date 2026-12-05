"""ML HTTP service (FastAPI). Backend calls http://ml:8001 in compose."""
from __future__ import annotations

import math
import os
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, field_validator

from feature_engineering.feature_schema import FEATURE_ORDER
from ml.config import get_logger
from ml.prediction.predict import load_bundle, predict_target_pair
from ml.prediction.ranking import rank_candidates

log = get_logger("ml-service")
app = FastAPI(title="BSPAI ML service")
_bundle: dict | None = None


class PredictRequest(BaseModel):
    target1: str
    target2: str
    indication: Literal["HCC", "HNSCC", "NSCLC", "PDAC"]
    features: dict

    @field_validator("features", mode="before")
    @classmethod
    def validate_features(cls, value):
        if not isinstance(value, dict):
            raise ValueError("features must be an object with the canonical 11 features")

        keys = list(value)
        missing = [name for name in FEATURE_ORDER if name not in value]
        extra = [name for name in keys if name not in FEATURE_ORDER]
        if missing or extra:
            parts = []
            if missing:
                parts.append(f"missing features: {missing}")
            if extra:
                parts.append(f"unknown features: {extra}")
            raise ValueError("; ".join(parts))
        if keys != FEATURE_ORDER:
            raise ValueError(f"features are in the wrong order; expected: {FEATURE_ORDER}")

        for name in FEATURE_ORDER:
            feature_value = value[name]
            if isinstance(feature_value, bool) or not isinstance(feature_value, (int, float)):
                raise ValueError(f"feature '{name}' must be numeric")
            if not math.isfinite(feature_value):
                raise ValueError(f"feature '{name}' must be finite (not NaN or infinity)")
        return {name: float(value[name]) for name in FEATURE_ORDER}


class RankRequest(BaseModel):
    candidates: list[PredictRequest]
    top_k: int | None = None


def bundle() -> dict:
    global _bundle
    if _bundle is None:
        path = os.getenv("MODEL_PATH", "models/xgb_pairwise_v1.pkl")
        if not os.path.exists(path):
            raise HTTPException(
                status_code=503,
                detail={"code": "model_unavailable", "message": f"model artifact not found: {path}"},
            )
        try:
            loaded = load_bundle(path)
        except Exception as exc:
            raise HTTPException(
                status_code=503,
                detail={"code": "model_unavailable", "message": "model artifact could not be loaded"},
            ) from exc

        if not isinstance(loaded, dict) or loaded.get("model") is None:
            raise HTTPException(
                status_code=503,
                detail={"code": "model_unavailable", "message": "model artifact has no usable model"},
            )
        model_features = loaded.get("features")
        if not isinstance(model_features, list) or model_features != FEATURE_ORDER:
            raise HTTPException(
                status_code=503,
                detail={
                    "code": "model_incompatible",
                    "message": "model feature metadata does not match the canonical 11-feature order",
                },
            )
        model_feature_count = getattr(loaded.get("model"), "n_features_in_", len(FEATURE_ORDER))
        if model_feature_count != len(FEATURE_ORDER):
            raise HTTPException(
                status_code=503,
                detail={
                    "code": "model_incompatible",
                    "message": f"model expects {model_feature_count} features; expected {len(FEATURE_ORDER)}",
                },
            )
        if loaded.get("kind") == "xgboost_pairwise":
            reference = loaded.get("reference")
            try:
                import numpy as np

                reference_array = np.asarray(reference, dtype=float)
                valid_reference = (
                    reference_array.size == len(FEATURE_ORDER)
                    and np.isfinite(reference_array).all()
                )
            except (TypeError, ValueError):
                valid_reference = False
            if not valid_reference:
                raise HTTPException(
                    status_code=503,
                    detail={"code": "model_incompatible", "message": "pairwise model reference vector is invalid"},
                )
        _bundle = loaded
        log.info("loaded model %s", path)
    return _bundle


def _require_indication_ready(indication: str) -> None:
    """Fail closed until each indication passes its current scientific gate."""
    blockers = {
        "NSCLC": (
            "feature_provenance_review_required",
            "NSCLC inference is blocked pending review of expression scale, "
            "tumor/normal selection, provenance, and clinical-label policy.",
        ),
        "PDAC": (
            "feature_store_unavailable",
            "PDAC feature store is unavailable; preprocessing and biological "
            "annotation have not passed validation.",
        ),
        "HNSCC": (
            "features_incomplete",
            "HNSCC feature rows are incomplete and cell annotation/PBL "
            "provenance remain under review.",
        ),
        "HCC": (
            "feature_provenance_review_required",
            "HCC inference is blocked pending review of population annotation "
            "and specimen/patient provenance.",
        ),
    }
    code, message = blockers[indication]
    raise HTTPException(status_code=503, detail={"code": code, "message": message})


@app.get("/health")
def health() -> dict:
    model_exists = os.path.exists(os.getenv("MODEL_PATH", "models/xgb_pairwise_v1.pkl"))
    return {"status": "ok", "model_loaded": model_exists,
            "model_status": "ready" if model_exists else "unavailable"}


@app.post("/predict")
def predict(req: PredictRequest) -> dict:
    try:
        _require_indication_ready(req.indication)
        return predict_target_pair(req.target1, req.target2, req.features,
                                   bundle())
    except HTTPException:
        raise
    except (TypeError, ValueError) as e:
        raise HTTPException(422, {"code": "invalid_features", "message": str(e)}) from e
    except Exception as e:
        log.exception("Prediction failed")
        raise HTTPException(500, "prediction failed") from e


@app.post("/rank")
def rank(req: RankRequest) -> dict:
    try:
        for candidate in req.candidates:
            _require_indication_ready(candidate.indication)
        cands = [c.model_dump() for c in req.candidates]
        return {"results": rank_candidates(cands, bundle(),
                                           top_k=req.top_k)}
    except HTTPException:
        raise
    except (TypeError, ValueError) as e:
        raise HTTPException(422, {"code": "invalid_features", "message": str(e)}) from e
    except Exception as e:
        log.exception("Ranking failed")
        raise HTTPException(500, "ranking failed") from e
