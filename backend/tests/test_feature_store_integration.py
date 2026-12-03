"""Read-only tests for indication-specific backend feature-store integration."""

from __future__ import annotations

import math
import os
import sys

import pytest
from fastapi import HTTPException

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.api.routes import analysis as analysis_route  # noqa: E402
from app.api.routes import features as features_route  # noqa: E402
from app.api.routes import ranking as ranking_route  # noqa: E402
from app.schemas.analysis import AnalysisRequest  # noqa: E402
from app.services.ml_service import MLServiceError  # noqa: E402
from app.services.target_store import (  # noqa: E402
    FEATURE_ORDER,
    FeatureStoreError,
    get_feature_stores_summary,
    resolve_feature_record,
)


def test_indication_stores_match_schema_and_keep_missing_metadata():
    for indication in ("HCC", "HNSCC", "NSCLC"):
        record = resolve_feature_record("CD274", "CTLA4", indication=indication)
        assert record["indication"] == indication
        assert list(record["features"]) == FEATURE_ORDER
        assert record["store_metadata"]["tumor"] == indication
        assert record["provenance"]

    hcc = resolve_feature_record("CD274", "CTLA4", indication="HCC")
    nsclc = resolve_feature_record("CD274", "CTLA4", indication="NSCLC")
    hnscc = resolve_feature_record("CD274", "CTLA4", indication="HNSCC")
    assert hcc["feature_status"] == "complete"
    assert nsclc["feature_status"] == "complete"
    assert all(math.isfinite(value) for value in hcc["features"].values())
    assert all(math.isfinite(value) for value in nsclc["features"].values())
    assert hnscc["feature_status"] == "incomplete"
    assert hnscc["missing_features"] == ["safety_score"]
    assert math.isnan(hnscc["features"]["safety_score"])


def test_pair_lookup_is_order_independent_and_orients_target_activity():
    forward = resolve_feature_record("CD274", "CTLA4", indication="NSCLC")
    reverse = resolve_feature_record("CTLA4", "CD274", indication="NSCLC")

    assert reverse["store_metadata"] == forward["store_metadata"]
    assert reverse["features"]["target_activity_1"] == forward["features"]["target_activity_2"]
    assert reverse["features"]["target_activity_2"] == forward["features"]["target_activity_1"]
    for name in FEATURE_ORDER[2:]:
        assert reverse["features"][name] == forward["features"][name]


def test_pdac_is_structured_unavailable_and_store_summary_reports_it():
    with pytest.raises(FeatureStoreError) as exc:
        resolve_feature_record("CD274", "CTLA4", indication="PDAC")
    assert exc.value.status_code == 503
    assert exc.value.code == "feature_store_unavailable"

    summary = get_feature_stores_summary()
    assert summary["feature_order"] == FEATURE_ORDER
    assert summary["stores"]["HCC"]["complete_rows"] == 9
    assert summary["stores"]["NSCLC"]["complete_rows"] == 9
    assert summary["stores"]["HNSCC"]["status"] == "incomplete"
    assert summary["stores"]["HNSCC"]["missing_features"] == ["safety_score"]
    assert summary["stores"]["PDAC"]["available"] is False


def test_explicit_indication_cannot_be_overridden_by_caller_features():
    supplied = {name: 0.25 for name in FEATURE_ORDER}

    hnscc = resolve_feature_record(
        "CD274", "CTLA4", supplied=supplied, indication="HNSCC"
    )
    assert hnscc["feature_status"] == "incomplete"
    assert hnscc["missing_features"] == ["safety_score"]
    assert math.isnan(hnscc["features"]["safety_score"])

    with pytest.raises(FeatureStoreError) as exc:
        resolve_feature_record("CD274", "CTLA4", supplied=supplied, indication="PDAC")
    assert exc.value.code == "feature_store_unavailable"


def _drive_without_suspension(coroutine):
    try:
        yielded = coroutine.send(None)
    except StopIteration as result:
        return result.value
    raise AssertionError(f"workflow unexpectedly suspended on {yielded!r}")


def test_features_stores_endpoint_returns_current_readiness():
    body = features_route.get_feature_stores()
    assert body["stores"]["HCC"]["status"] == "complete"
    assert body["stores"]["HNSCC"]["status"] == "incomplete"
    assert body["stores"]["PDAC"]["error"]["code"] == "feature_store_unavailable"


def test_analyze_returns_hnscc_and_pdac_feature_errors_before_ml(monkeypatch):
    import app.services.ml_service as ml_service_module

    monkeypatch.setattr(
        ml_service_module,
        "get_ml_service",
        lambda: pytest.fail("incomplete/unavailable indication must not reach ML"),
    )
    for indication, expected_code in (
        ("HNSCC", "features_incomplete"),
        ("PDAC", "feature_store_unavailable"),
    ):
        request = AnalysisRequest(target1="CD274", target2="CTLA4", cancer_type=indication)
        with pytest.raises(HTTPException) as exc:
            _drive_without_suspension(analysis_route.analyze(request))
        assert exc.value.status_code == 503
        assert exc.value.detail["code"] == expected_code


def test_analyze_returns_verified_vector_without_claiming_prediction(monkeypatch):
    from app.database.connection import db_manager
    import app.services.ml_service as ml_service_module

    class EmptySessionContext:
        async def __aenter__(self):
            return None

        async def __aexit__(self, *args):
            return False

    class MissingModelClient:
        async def predict(self, target1, target2, features, indication=None):
            assert indication == "HCC"
            assert list(features) == FEATURE_ORDER
            assert all(math.isfinite(value) for value in features.values())
            raise MLServiceError("model artifact unavailable", 503, "model_unavailable")

    monkeypatch.setattr(db_manager, "session", lambda: EmptySessionContext())
    monkeypatch.setattr(ml_service_module, "get_ml_service", lambda: MissingModelClient())
    request = AnalysisRequest(target1="CD274", target2="CTLA4", cancer_type="HCC")

    with pytest.raises(HTTPException) as exc:
        _drive_without_suspension(analysis_route.analyze(request))

    detail = exc.value.detail
    assert exc.value.status_code == 503
    assert detail["code"] == "model_unavailable"
    assert detail["feature_status"] == "complete"
    assert list(detail["features"]) == FEATURE_ORDER
    assert all(value is not None for value in detail["features"].values())
    assert detail["provenance"]


def test_ranking_uses_selected_store_and_returns_features_when_model_missing(monkeypatch):
    import app.services.ml_service as ml_service_module

    class MissingModelClient:
        async def rank_candidates(self, candidates, top_k=None):
            assert len(candidates) == 1
            assert candidates[0]["indication"] == "NSCLC"
            assert list(candidates[0]["features"]) == FEATURE_ORDER
            assert all(math.isfinite(v) for v in candidates[0]["features"].values())
            raise MLServiceError("model artifact unavailable", 503, "model_unavailable")

    monkeypatch.setattr(ml_service_module, "get_ml_service", lambda: MissingModelClient())
    with pytest.raises(HTTPException) as exc:
        _drive_without_suspension(
            ranking_route.get_ranking(candidate=["CD274:CTLA4"], indication="NSCLC", top_k=1)
        )

    detail = exc.value.detail
    assert exc.value.status_code == 503
    assert detail["code"] == "model_unavailable"
    assert detail["feature_results"][0]["feature_status"] == "complete"
    assert detail["feature_results"][0]["provenance"]


def test_ranking_blocks_hnscc_and_pdac_before_ml(monkeypatch):
    import app.services.ml_service as ml_service_module

    monkeypatch.setattr(
        ml_service_module,
        "get_ml_service",
        lambda: pytest.fail("incomplete/unavailable indication must not reach ML"),
    )
    for indication, expected_code in (
        ("HNSCC", "features_incomplete"),
        ("PDAC", "feature_store_unavailable"),
    ):
        with pytest.raises(HTTPException) as exc:
            _drive_without_suspension(
                ranking_route.get_ranking(
                    candidate=["CD274:CTLA4"], indication=indication, top_k=1
                )
            )
        assert exc.value.status_code == 503
        assert exc.value.detail["code"] == expected_code


@pytest.mark.parametrize(
    ("indication", "endpoint"),
    [("HCC", "analyze"), ("HCC", "ranking"), ("NSCLC", "analyze"), ("NSCLC", "ranking")],
)
def test_complete_route_to_ml_api_returns_structured_model_unavailable(
    monkeypatch, tmp_path, indication, endpoint
):
    """Exercise route -> store -> backend ML client -> actual ML API handler."""
    import httpx

    import app.services.ml_service as ml_service_module
    import app.services.rag_service as rag_service_module
    from app.database.connection import db_manager
    from app.services.ml_service import MLService
    from ml.service import app as ml_app
    from ml.service.app import PredictRequest, RankRequest

    monkeypatch.setenv("MODEL_PATH", str(tmp_path / "missing-model.pkl"))
    ml_app._bundle = None
    transport_calls = []
    rag_calls = []

    class InProcessMLTransport:
        async def post(self, path, json):
            transport_calls.append((path, json))
            try:
                if path == "/predict":
                    response = ml_app.predict(PredictRequest.model_validate(json))
                elif path == "/rank":
                    response = ml_app.rank(RankRequest.model_validate(json))
                else:
                    raise AssertionError(f"unexpected ML path: {path}")
            except HTTPException as exc:
                return httpx.Response(exc.status_code, json={"detail": exc.detail})
            return httpx.Response(200, json=response)

    transport = InProcessMLTransport()

    async def get_client(_self):
        return transport

    monkeypatch.setattr(MLService, "_get_client", get_client)
    monkeypatch.setattr(
        ml_service_module,
        "get_ml_service",
        lambda: MLService("http://in-process-ml"),
    )

    class RagSpy:
        async def generate_report(self, payload):
            rag_calls.append(payload)
            return {}

    monkeypatch.setattr(rag_service_module, "get_rag_service", lambda: RagSpy())

    class EmptySessionContext:
        async def __aenter__(self):
            return None

        async def __aexit__(self, *args):
            return False

    monkeypatch.setattr(db_manager, "session", lambda: EmptySessionContext())

    if endpoint == "analyze":
        request = AnalysisRequest(target1="CD274", target2="CTLA4", cancer_type=indication)
        call = analysis_route.analyze(request)
    else:
        call = ranking_route.get_ranking(
            candidate=["CD274:CTLA4"], indication=indication, top_k=1
        )

    try:
        with pytest.raises(HTTPException) as exc:
            _drive_without_suspension(call)
    finally:
        ml_app._bundle = None

    assert exc.value.status_code == 503
    assert exc.value.detail["code"] == "model_unavailable"
    assert len(transport_calls) == 1
    path, payload = transport_calls[0]
    assert path == ("/predict" if endpoint == "analyze" else "/rank")
    candidate = payload if path == "/predict" else payload["candidates"][0]
    assert candidate["indication"] == indication
    assert list(candidate["features"]) == FEATURE_ORDER
    expected = resolve_feature_record("CD274", "CTLA4", indication=indication)
    assert candidate["features"] == expected["features"]
    assert rag_calls == []
