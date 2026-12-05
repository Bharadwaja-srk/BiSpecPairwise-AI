"""Strict ML HTTP input validation tests; no real model or biology used."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from feature_engineering.feature_schema import FEATURE_ORDER
from ml.service import app as ml_app
from ml.service.app import PredictRequest, RankRequest
from ml.prediction.predict import predict_target_pair

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from app.services.ml_service import (  # noqa: E402
    MLServiceError,
    _require_finite_features,
    _require_ready_indication,
)


def _features() -> dict[str, float]:
    return {name: 0.25 for name in FEATURE_ORDER}


_DEFAULT_FEATURES = object()


def _predict_payload(features=_DEFAULT_FEATURES) -> dict:
    return {
        "target1": "CD274",
        "target2": "CTLA4",
        "indication": "HCC",
        "features": _features() if features is _DEFAULT_FEATURES else features,
    }


@pytest.fixture(autouse=True)
def _reset_model_cache():
    ml_app._bundle = None
    yield
    ml_app._bundle = None


def test_valid_feature_payload_accepted_by_predict_and_rank_schemas():
    payload = _predict_payload()
    predict_request = PredictRequest.model_validate(payload)
    rank_request = RankRequest.model_validate({"candidates": [payload], "top_k": 1})

    assert list(predict_request.features) == FEATURE_ORDER
    assert list(rank_request.candidates[0].features) == FEATURE_ORDER
    assert all(math.isfinite(value) for value in predict_request.features.values())


@pytest.mark.parametrize("endpoint", ["/predict", "/rank"])
def test_missing_model_returns_explicit_unavailable_response(tmp_path, monkeypatch, endpoint):
    monkeypatch.setenv("MODEL_PATH", str(tmp_path / "missing-model.pkl"))
    # Exercise the artifact check independently of the readiness gate.
    monkeypatch.setattr(ml_app, "_require_indication_ready", lambda _indication: None)
    body = _predict_payload()
    if endpoint == "/rank":
        body = {"candidates": [body], "top_k": 1}

    with pytest.raises(HTTPException) as exc:
        if endpoint == "/predict":
            ml_app.predict(PredictRequest.model_validate(body))
        else:
            ml_app.rank(RankRequest.model_validate(body))

    assert exc.value.status_code == 503
    assert exc.value.detail["code"] == "model_unavailable"


@pytest.mark.parametrize(
    ("indication", "code"),
    [
        ("NSCLC", "feature_provenance_review_required"),
        ("PDAC", "feature_store_unavailable"),
        ("HNSCC", "features_incomplete"),
        ("HCC", "feature_provenance_review_required"),
    ],
)
def test_incomplete_or_unavailable_indication_is_blocked(indication, code, monkeypatch, tmp_path):
    monkeypatch.setenv("MODEL_PATH", str(tmp_path / "must-not-be-loaded.pkl"))
    request = PredictRequest.model_validate({**_predict_payload(), "indication": indication})

    with pytest.raises(HTTPException) as exc:
        ml_app.predict(request)

    assert exc.value.status_code == 503
    assert exc.value.detail["code"] == code


@pytest.mark.parametrize(
    ("indication", "code"),
    [
        ("NSCLC", "feature_provenance_review_required"),
        ("PDAC", "feature_store_unavailable"),
        ("HNSCC", "features_incomplete"),
        ("HCC", "feature_provenance_review_required"),
    ],
)
def test_ranking_blocks_incomplete_or_unavailable_indications(indication, code):
    request = RankRequest.model_validate(
        {"candidates": [{**_predict_payload(), "indication": indication}]}
    )

    with pytest.raises(HTTPException) as exc:
        ml_app.rank(request)

    assert exc.value.status_code == 503
    assert exc.value.detail["code"] == code


@pytest.mark.parametrize(
    ("features", "message"),
    [
        ({name: 0.25 for name in FEATURE_ORDER[:-1]}, "missing features"),
        ({**_features(), "safety_score": float("nan")}, "finite"),
        ({**_features(), "safety_score": float("inf")}, "finite"),
        ({**_features(), "safety_score": "unknown"}, "numeric"),
        ({**_features(), "unexpected": 0.25}, "unknown features"),
        (dict(reversed(list(_features().items()))), "wrong order"),
    ],
)
def test_predict_rejects_invalid_feature_payloads(features, message):
    with pytest.raises(ValidationError) as exc:
        PredictRequest.model_validate(_predict_payload(features))

    assert message in str(exc.value).lower()


@pytest.mark.parametrize("malformed", [None, [], "features", True])
def test_predict_rejects_malformed_feature_container(malformed):
    with pytest.raises(ValidationError, match="features must be an object"):
        PredictRequest.model_validate(_predict_payload(malformed))


def test_rank_rejects_incomplete_candidate_features():
    incomplete = {name: 0.25 for name in FEATURE_ORDER}
    incomplete.pop("safety_score")

    with pytest.raises(ValidationError) as exc:
        RankRequest.model_validate({"candidates": [_predict_payload(incomplete)]})

    assert "missing features" in str(exc.value).lower()


@pytest.mark.parametrize("bad_value", [float("nan"), float("inf")])
def test_prediction_function_rejects_nonfinite_values_without_imputation(bad_value):
    class NeverCalledModel:
        def predict_proba(self, _features):
            raise AssertionError("invalid input must be rejected before model inference")

    features = _features()
    features["safety_score"] = bad_value
    model_bundle = {
        "model": NeverCalledModel(),
        "features": FEATURE_ORDER,
        "kind": "xgboost_pairwise",
        "reference": [0.0] * len(FEATURE_ORDER),
    }

    with pytest.raises(ValueError, match="must be finite"):
        predict_target_pair("CD274", "CTLA4", features, model_bundle)


def test_backend_validation_still_rejects_incomplete_inputs_and_indications():
    incomplete = _features()
    incomplete.pop("safety_score")
    with pytest.raises(MLServiceError, match="safety_score"):
        _require_finite_features(incomplete, "test")
    with pytest.raises(MLServiceError, match="HNSCC"):
        _require_ready_indication("HNSCC", "test")
    with pytest.raises(MLServiceError, match="PDAC"):
        _require_ready_indication("PDAC", "test")
    with pytest.raises(MLServiceError, match="NSCLC"):
        _require_ready_indication("NSCLC", "test")
    with pytest.raises(MLServiceError, match="HCC"):
        _require_ready_indication("HCC", "test")

    _require_finite_features(_features(), "test")
