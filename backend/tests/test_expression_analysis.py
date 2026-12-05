"""Read-only tests for the provenance-gated descriptive analysis API."""

from __future__ import annotations

import csv
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.api.routes.expression_analysis import expression_analysis  # noqa: E402
from app.main import app  # noqa: E402
from app.schemas.expression_analysis import ExpressionAnalysisRequest  # noqa: E402
from app.services.expression_analysis import ExpressionAnalysisError, _manifest_path, get_expression_analysis  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def test_windows_manifest_path_resolves_with_posix_separators(tmp_path):
    relative = r"data\processed\nsclc_v2\nsclc_log1p_norm.h5ad"
    expected = tmp_path / "data/processed/nsclc_v2/nsclc_log1p_norm.h5ad"

    assert _manifest_path(tmp_path, relative) == expected


@pytest.mark.external_artifact
def test_nsclc_patient_records_preserve_pair_orientation_and_coexpression():
    result = get_expression_analysis("NSCLC", "CTLA4", "CD274", project_root=ROOT)

    assert result.status == "available"
    assert result.readiness_status == "review_required"
    assert (result.target1, result.target2) == ("CD274", "CTLA4")
    assert result.biological_group_count == 11
    assert result.specimen_count == 21
    assert result.source_specimen_count == 22
    assert result.excluded_specimen_count == 1
    assert len({record.biological_group_id for record in result.patient_records}) == 11
    assert "mixed tumor microenvironment" in result.population_context
    assert "coexpression" in result.available_analyses
    assert all(record.coexpression_fraction is not None for record in result.patient_records)
    assert all(0 <= record.coexpression_fraction <= 1 for record in result.patient_records)
    assert all(all(value.tumor_mean_log1p is not None for value in record.target_expression)
               for record in result.patient_records)


@pytest.mark.external_artifact
def test_nsclc_does_not_relabel_combined_safety_proxy_as_reference_contrast():
    result = get_expression_analysis("NSCLC", "CD274", "CTLA4", project_root=ROOT)
    assert "tumor_reference" not in result.available_analyses
    reason = next(item.reason for item in result.unavailable_analyses if item.analysis == "tumor_reference")
    assert "combined safety proxy" in reason
    assert all(all(value.reference_mean_log1p is None for value in record.target_expression)
               for record in result.patient_records)


@pytest.mark.external_artifact
def test_hcc_uses_patientno_matched_adjacent_tissue_and_excludes_hn1():
    result = get_expression_analysis("HCC", "CTLA4", "CD274", project_root=ROOT)

    assert result.status == "available"
    assert result.readiness_status == "review_required"
    assert result.biological_group_count == 14
    assert result.specimen_count == 57
    assert result.source_specimen_count == 58
    assert result.excluded_specimen_count == 1
    assert all(record.biological_group_id != "HN1" for record in result.patient_records)
    assert all(record.tumor_specimens and record.reference_specimens for record in result.patient_records)
    assert "tumor_reference" in result.available_analyses
    assert "coexpression" not in result.available_analyses
    for patient in result.patient_records:
        for value in patient.target_expression:
            assert value.tumor_mean_log1p is not None
            assert value.reference_mean_log1p is not None
            assert value.tumor_minus_reference_log1p == pytest.approx(
                value.tumor_mean_log1p - value.reference_mean_log1p
            )


def _copy_hcc_artifacts(destination: Path) -> tuple[Path, Path, Path]:
    base = destination / "data/processed/hcc_v2"
    base.mkdir(parents=True)
    names = ("artifact_manifest.json", "patient_safety_values.csv", "sample_patient_crosswalk.csv", "preprocessing_config.json")
    for name in names:
        shutil.copy2(ROOT / "data/processed/hcc_v2" / name, base / name)
    return base / names[0], base / names[1], base / names[2]


def _refresh_manifest_hash(manifest_path: Path, artifact_name: str, artifact_path: Path) -> None:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["outputs"][artifact_name]["sha256"] = hashlib.sha256(artifact_path.read_bytes()).hexdigest()
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")


@pytest.mark.external_artifact
def test_hcc_duplicate_specimen_is_rejected_without_reading_matrix(tmp_path):
    manifest_path, _, crosswalk_path = _copy_hcc_artifacts(tmp_path)
    with crosswalk_path.open("a", encoding="utf-8", newline="") as handle:
        handle.write(crosswalk_path.read_text(encoding="utf-8").splitlines()[1] + "\n")
    _refresh_manifest_hash(manifest_path, "sample_patient_crosswalk.csv", crosswalk_path)

    with pytest.raises(ExpressionAnalysisError, match="duplicate specimen/library"):
        get_expression_analysis("HCC", "CD274", "CTLA4", project_root=tmp_path)


@pytest.mark.external_artifact
def test_missing_hcc_measurement_is_returned_as_missing_not_zero(tmp_path):
    manifest_path, values_path, _ = _copy_hcc_artifacts(tmp_path)
    with values_path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
        columns = list(rows[0])
    row = next(row for row in rows if row["target1"] == "CD274" and row["target2"] == "CTLA4")
    row["expr_tumor_1"] = ""
    with values_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    _refresh_manifest_hash(manifest_path, "patient_safety_values.csv", values_path)

    result = get_expression_analysis("HCC", "CD274", "CTLA4", project_root=tmp_path)
    patient = next(item for item in result.patient_records if item.biological_group_id == row["patientno"])
    target = next(item for item in patient.target_expression if item.gene == "CD274")
    assert target.tumor_mean_log1p is None
    assert target.tumor_minus_reference_log1p is None
    assert "CD274" in patient.missing_measurements


@pytest.mark.parametrize("indication", ["PDAC", "HNSCC"])
def test_blocked_datasets_return_explicit_unavailable_state(indication):
    result = get_expression_analysis(indication, "CD274", "CTLA4", project_root=ROOT)
    assert result.status == "unavailable"
    assert result.readiness_status == "blocked"
    assert result.patient_records == []
    assert result.available_analyses == []
    assert all("measurement is exposed" in item.reason for item in result.unavailable_analyses)


@pytest.mark.external_artifact
def test_unknown_pair_is_not_computed_on_demand():
    with pytest.raises(ExpressionAnalysisError) as error:
        get_expression_analysis("NSCLC", "FAKE1", "FAKE2", project_root=ROOT)
    assert error.value.status_code == 404
    assert error.value.code == "pair_measurements_unavailable"


def test_api_validation_and_unavailable_response():
    with pytest.raises(ValidationError):
        ExpressionAnalysisRequest(indication="NSCLC", target1="CD274", target2="CD274")
    result = expression_analysis(ExpressionAnalysisRequest(indication="PDAC", target1="CD274", target2="CTLA4"))
    body = result.model_dump()
    assert body["status"] == "unavailable"
    assert body["patient_records"] == []
    assert "not a clinical prediction" in body["disclaimer"]


@pytest.mark.parametrize("indication", ["HCC", "NSCLC"])
@pytest.mark.external_artifact
def test_descriptive_route_does_not_initialize_or_call_ml(indication, monkeypatch):
    import app.services.ml_service as ml_service_module

    monkeypatch.setattr(
        ml_service_module,
        "get_ml_service",
        lambda: pytest.fail("descriptive expression analysis must not initialize ML"),
    )
    result = expression_analysis(
        ExpressionAnalysisRequest(indication=indication, target1="CD274", target2="CTLA4")
    )
    assert result.status == "available"
    assert "expression" in result.available_analyses
    assert result.readiness_status == "review_required"


def test_expression_analysis_route_is_registered_with_typed_response():
    operation = app.openapi()["paths"]["/api/expression-analysis"]["post"]
    assert operation["responses"]["200"]["content"]["application/json"]["schema"]["$ref"].endswith("ExpressionAnalysisResponse")

