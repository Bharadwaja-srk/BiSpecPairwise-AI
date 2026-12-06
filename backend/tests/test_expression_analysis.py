"""Read-only tests for the provenance-gated descriptive analysis API."""

from __future__ import annotations

import csv
import hashlib
import json
import os
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.api.routes.expression_analysis import expression_analysis  # noqa: E402
from app.main import app  # noqa: E402
from app.schemas.expression_analysis import ExpressionAnalysisRequest  # noqa: E402
from app.services.expression_analysis import (  # noqa: E402
    ExpressionAnalysisError,
    _manifest_path,
    get_dataset_gene_coverage,
    get_expression_analysis,
)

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
def test_hcc_uses_all_gene_raw_counts_and_reports_cell_and_specimen_levels():
    result = get_expression_analysis("HCC", "CTLA4", "CD274", project_root=ROOT)

    assert result.status == "available"
    assert result.readiness_status == "review_required"
    assert (result.target1, result.target2) == ("CTLA4", "CD274")
    assert result.biological_group_count == 14
    assert result.specimen_count == 57
    assert result.source_specimen_count == 58
    assert result.excluded_specimen_count == 1
    assert result.provenance["expression_artifact"] == (
        "data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad"
    )
    assert result.provenance["gene_mapping"] == (
        "CTLA4=ENSG00000163599; CD274=ENSG00000120217"
    )
    assert "10,000" in result.provenance["normalization"]
    assert "log1p" in result.provenance["normalization"]
    assert "cell-level" in result.provenance["measurement_levels"]
    assert "not protein co-expression" in (result.coexpression_definition or "")
    assert result.available_analyses == ["expression", "coexpression", "tumor_reference"]
    assert all(record.biological_group_id != "HN1" for record in result.patient_records)
    assert all(record.tumor_specimens and record.reference_specimens for record in result.patient_records)
    assert all(record.tumor_cell_count and record.reference_cell_count for record in result.patient_records)
    assert all(record.coexpression_fraction is not None for record in result.patient_records)
    for patient in result.patient_records:
        for value in patient.target_expression:
            assert value.tumor_mean_log1p is not None
            assert value.reference_mean_log1p is not None
            assert value.tumor_minus_reference_log1p == pytest.approx(
                value.tumor_mean_log1p - value.reference_mean_log1p
            )

    p1 = next(record for record in result.patient_records if record.biological_group_id == "P1")
    ctla4 = next(value for value in p1.target_expression if value.gene == "CTLA4")
    cd274 = next(value for value in p1.target_expression if value.gene == "CD274")
    assert ctla4.tumor_mean_log1p == pytest.approx(0.10472583238077406, rel=1e-9)
    assert cd274.tumor_mean_log1p == pytest.approx(0.012606081845603209, rel=1e-9)
    assert p1.coexpression_fraction == pytest.approx(0.0014312977099236641, rel=1e-9)


def _write_hcc_raw_fixture(
    root: Path,
    *,
    counts: list[list[int]],
    patients: list[str],
    specimens: list[str],
    tissues: list[str],
    symbols: list[str],
    recorded_sha256: str | None = None,
) -> Path:
    import anndata as ad
    import numpy as np
    import pandas as pd
    from scipy import sparse

    relative = "data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad"
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    obs = pd.DataFrame({
        "patientno": patients,
        "patient_tumorsection": specimens,
        "NormalvsTumor": tissues,
    }, index=[f"cell-{index}" for index in range(len(patients))])
    var = pd.DataFrame(
        {"gene_symbol": symbols},
        index=[f"ENSG{index:011d}" for index in range(len(symbols))],
    )
    adata = ad.AnnData(X=sparse.csr_matrix(np.asarray(counts, dtype=np.int32)), obs=obs, var=var)
    adata.write_h5ad(path)
    actual_sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
    report = {
        "status": "success",
        "output": {
            "path": relative,
            "sha256": recorded_sha256 or actual_sha256,
            "shape_cells_by_genes": list(adata.shape),
        },
    }
    report_path = root / "data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_reconstruction_report.json"
    report_path.write_text(json.dumps(report), encoding="utf-8")
    return path


def _known_hcc_fixture(root: Path) -> Path:
    return _write_hcc_raw_fixture(
        root,
        counts=[
            [0, 2, 0],
            [1, 1, 0],
            [1, 0, 0],
            [0, 0, 2],
            [2, 2, 0],
            [1, 1, 1],
        ],
        patients=["P1", "P1", "P1", "P2", "P2", "HN1"],
        specimens=["P1_T1", "P1_T1", "P1_N", "P2_T1", "P2_N", "HN1_N"],
        tissues=["T", "T", "N", "T", "N", "N"],
        symbols=["GENE1", "GENE2", "CONTROL"],
    )


def test_hcc_small_known_matrix_calculates_means_and_co_detection(tmp_path):
    import numpy as np

    _known_hcc_fixture(tmp_path)
    result = get_expression_analysis("HCC", "GENE1", "GENE2", project_root=tmp_path)

    assert result.status == "available"
    assert (result.target1, result.target2) == ("GENE1", "GENE2")
    assert result.dataset_accession == "GSE156625"
    assert result.biological_group_count == 2
    assert result.specimen_count == 4
    assert result.source_specimen_count == 5
    assert result.excluded_specimen_count == 1
    assert result.provenance["expression_artifact"] == (
        "data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad"
    )
    assert result.provenance["gene_mapping"] == "GENE1=ENSG00000000000; GENE2=ENSG00000000001"
    assert result.available_analyses == ["expression", "coexpression", "tumor_reference"]

    p1 = next(record for record in result.patient_records if record.biological_group_id == "P1")
    p2 = next(record for record in result.patient_records if record.biological_group_id == "P2")
    assert p1.tumor_specimens == ["P1_T1"]
    assert p1.reference_specimens == ["P1_N"]
    assert p1.tumor_cell_count == 2
    assert p1.reference_cell_count == 1
    assert p1.coexpression_fraction == pytest.approx(0.5)
    assert p2.tumor_specimens == ["P2_T1"]
    assert p2.reference_specimens == ["P2_N"]
    assert p2.coexpression_fraction == pytest.approx(0.0)
    assert all(record.biological_group_id != "HN1" for record in result.patient_records)

    gene1 = next(value for value in p1.target_expression if value.gene == "GENE1")
    gene2 = next(value for value in p1.target_expression if value.gene == "GENE2")
    assert gene1.tumor_mean_log1p == pytest.approx(np.log1p(5000) / 2)
    assert gene2.tumor_mean_log1p == pytest.approx((np.log1p(10000) + np.log1p(5000)) / 2)
    assert gene1.reference_mean_log1p == pytest.approx(np.log1p(10000))
    assert gene2.reference_mean_log1p == pytest.approx(0.0)
    assert gene1.tumor_minus_reference_log1p == pytest.approx(
        gene1.tumor_mean_log1p - gene1.reference_mean_log1p
    )


@pytest.mark.parametrize(("target1", "target2", "missing"), [
    ("GENE1", "MISSING", ["MISSING"]),
    ("MISSING_A", "MISSING_B", ["MISSING_A", "MISSING_B"]),
])
def test_hcc_missing_gene_returns_gene_not_available(tmp_path, target1, target2, missing):
    _known_hcc_fixture(tmp_path)

    with pytest.raises(ExpressionAnalysisError) as error:
        get_expression_analysis("HCC", target1, target2, project_root=tmp_path)

    assert error.value.status_code == 422
    assert error.value.code == "gene_not_available"
    for symbol in missing:
        assert symbol in str(error.value)
    assert "No synonym or other gene was substituted" in str(error.value)


def test_hcc_does_not_substitute_a_former_symbol_or_unrelated_gene(tmp_path):
    _write_hcc_raw_fixture(
        tmp_path,
        counts=[[1, 1, 0], [0, 1, 0]],
        patients=["P1", "P1"],
        specimens=["P1_T1", "P1_N"],
        tissues=["T", "N"],
        symbols=["GENE1", "C10ORF54", "CONTROL"],
    )

    with pytest.raises(ExpressionAnalysisError) as error:
        get_expression_analysis("HCC", "GENE1", "VSIR", project_root=tmp_path)

    assert error.value.code == "gene_not_available"
    assert "VSIR" in str(error.value)
    assert "C10ORF54" not in str(error.value)


def test_hcc_duplicate_target_selection_is_rejected(tmp_path):
    with pytest.raises(ExpressionAnalysisError) as error:
        get_expression_analysis("HCC", "CTLA4", "CTLA4", project_root=tmp_path)
    assert error.value.status_code == 422
    assert error.value.code == "invalid_target_pair"


def test_hcc_matrix_hash_mismatch_blocks_on_demand_calculation(tmp_path):
    _write_hcc_raw_fixture(
        tmp_path,
        counts=[[1, 1, 0], [0, 1, 0]],
        patients=["P1", "P1"],
        specimens=["P1_T1", "P1_N"],
        tissues=["T", "N"],
        symbols=["GENE1", "GENE2", "CONTROL"],
        recorded_sha256="0" * 64,
    )

    with pytest.raises(ExpressionAnalysisError) as error:
        get_expression_analysis("HCC", "GENE1", "GENE2", project_root=tmp_path)
    assert error.value.status_code == 503
    assert error.value.code == "analysis_provenance_mismatch"
    assert "SHA-256" in str(error.value)


def test_hcc_specimen_with_conflicting_patient_or_tissue_labels_is_rejected(tmp_path):
    _write_hcc_raw_fixture(
        tmp_path,
        counts=[[1, 1, 0], [0, 1, 0]],
        patients=["P1", "P2"],
        specimens=["SHARED", "SHARED"],
        tissues=["T", "N"],
        symbols=["GENE1", "GENE2", "CONTROL"],
    )

    with pytest.raises(ExpressionAnalysisError) as error:
        get_expression_analysis("HCC", "GENE1", "GENE2", project_root=tmp_path)
    assert error.value.code == "analysis_provenance_mismatch"
    assert "conflicting" in str(error.value)


def test_indication_switching_routes_hcc_separately_from_pdac_and_hnscc(monkeypatch, tmp_path):
    import app.services.expression_analysis as expression_service

    calls: list[tuple[str, str, str]] = []

    def fake_hcc(_root, target1, target2):
        calls.append(("HCC", target1, target2))
        return "hcc-result"

    def fake_on_demand(indication, _root, target1, target2):
        calls.append((indication, target1, target2))
        return f"{indication}-result"

    monkeypatch.setattr(expression_service, "_load_hcc", fake_hcc)
    monkeypatch.setattr(expression_service, "_load_on_demand_expression", fake_on_demand)

    assert expression_service.get_expression_analysis("HCC", "CTLA4", "LAG3", project_root=tmp_path) == "hcc-result"
    assert expression_service.get_expression_analysis("PDAC", "CTLA4", "LAG3", project_root=tmp_path) == "PDAC-result"
    assert expression_service.get_expression_analysis("HNSCC", "CTLA4", "LAG3", project_root=tmp_path) == "HNSCC-result"
    assert calls == [
        ("HCC", "CTLA4", "LAG3"),
        ("PDAC", "CTLA4", "LAG3"),
        ("HNSCC", "CTLA4", "LAG3"),
    ]


@pytest.mark.external_artifact
def test_hcc_gene_coverage_uses_exact_symbols_and_reports_unavailable_candidates():
    result = get_dataset_gene_coverage("HCC", project_root=ROOT)

    assert result.indication == "HCC"
    assert result.dataset_accession == "GSE156625"
    assert result.expression_artifact == (
        "data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad"
    )
    assert result.feature_count == 33694
    assert result.candidate_count > 0
    assert result.available_count == len(result.available_target_symbols)
    assert "CTLA4" in result.available_target_symbols
    assert "VSIR" in result.unavailable_target_symbols
    assert "NECTIN4" in result.unavailable_target_symbols
    assert "exact" in result.gene_identifier_format


@pytest.mark.external_artifact
@pytest.mark.parametrize(("indication", "expected_group_count", "record_label"), [
    ("PDAC", 27, "GEO sample"),
    ("HNSCC", 51, "GEO library"),
])
def test_pdac_hnscc_expression_uses_verified_artifacts_and_keeps_population_limits(
    indication, expected_group_count, record_label,
):
    result = get_expression_analysis(indication, "CTLA4", "LAG3", project_root=ROOT)

    assert result.status == "available"
    assert result.readiness_status == "review_required"
    assert result.biological_group_count == expected_group_count
    assert result.specimen_count == expected_group_count
    assert result.group_record_label == record_label
    assert "expression" in result.available_analyses
    assert "coexpression" in result.available_analyses
    assert "tumor_reference" not in result.available_analyses
    assert all(len(record.target_expression) == 2 for record in result.patient_records)
    assert all(record.group_cell_count and record.group_cell_count > 0 for record in result.patient_records)
    assert all(record.coexpression_fraction is not None for record in result.patient_records)
    assert result.provenance["feature_store_used"] == "false"
    if indication == "PDAC":
        assert "GEO sample_id" in result.biological_group_unit
        assert "not asserted as an independent patient" in result.biological_group_unit
        assert all(record.source_metadata.get("processing_batch") for record in result.patient_records)
        assert "not a tumor-cell-specific estimate" in result.population_context
    else:
        assert "GEO library" in result.biological_group_unit
        assert "not independent-patient counts" in result.biological_group_unit
        assert "not tumor-specific" in result.population_context
        assert "raw-count" in result.provenance["normalization"]


@pytest.mark.external_artifact
@pytest.mark.parametrize("indication", ["PDAC", "HNSCC"])
def test_target_gene_coverage_is_read_from_the_configured_expression_artifact(indication):
    result = get_dataset_gene_coverage(indication, project_root=ROOT)

    assert result.indication == indication
    assert result.candidate_catalogue_status == "pending_scientific_approval"
    assert result.candidate_count > 0
    assert result.available_count == len(result.available_target_symbols)
    assert result.feature_count > 0


@pytest.mark.external_artifact
def test_unknown_pair_is_not_computed_on_demand():
    with pytest.raises(ExpressionAnalysisError) as error:
        get_expression_analysis("NSCLC", "FAKE1", "FAKE2", project_root=ROOT)
    assert error.value.status_code == 404
    assert error.value.code == "pair_measurements_unavailable"


def _write_minimal_nsclc_artifacts(root: Path, matrix_bytes: bytes, recorded_matrix_hash: str) -> None:
    matrix_relative = "data/processed/nsclc_v2/test_matrix.h5ad"
    matrix_path = root / matrix_relative
    matrix_path.parent.mkdir(parents=True, exist_ok=True)
    matrix_path.write_bytes(matrix_bytes)
    crosswalk_path = root / "data/processed/nsclc_v2/specimen_patient_crosswalk.csv"
    with crosswalk_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["sample_id", "patient_id", "geo_accession", "tissue_origin"])
        writer.writeheader()
        writer.writerows([
            {"sample_id": "tumor-1", "patient_id": "patient-1", "geo_accession": "GSM-T1", "tissue_origin": "tLung"},
            {"sample_id": "normal-1", "patient_id": "patient-1", "geo_accession": "GSM-N1", "tissue_origin": "nLung"},
        ])
    feature_path = root / "data/features/nsclc_v2/nsclc_feature_store_v2.json"
    feature_path.parent.mkdir(parents=True, exist_ok=True)
    feature_path.write_text(json.dumps({
        "version": "test",
        "expression_matrix_sha256": recorded_matrix_hash,
        "expression_scale": "synthetic test fixture only",
        "rows": [{
            "target1": "CD274",
            "target2": "CTLA4",
            "patient_features": [{
                "patient_id": "patient-1",
                "tumor_specimen": "tumor-1",
                "tumor_geo_accession": "GSM-T1",
                "normal_specimen": "normal-1",
                "normal_geo_accession": "GSM-N1",
                "normal_matched": True,
                "tumor_cells": 12,
                "normal_cells": 8,
                "features": {"target_activity_1": 0.1, "target_activity_2": 0.2, "double_positive": 0.05},
            }],
        }],
    }), encoding="utf-8")
    manifest = {
        "source": {
            "crosswalk_sha256": hashlib.sha256(crosswalk_path.read_bytes()).hexdigest(),
            "output_path": matrix_relative,
            "output_sha256": recorded_matrix_hash,
        }
    }
    (root / "data/processed/nsclc_v2/processing_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")


def test_nsclc_expression_matrix_hash_is_verified_before_reading_persisted_results(tmp_path):
    import app.services.expression_analysis as expression_service

    matrix_bytes = b"synthetic test matrix"
    valid_hash = hashlib.sha256(matrix_bytes).hexdigest()
    expression_service._sha256_for_file_state.cache_clear()
    _write_minimal_nsclc_artifacts(tmp_path, matrix_bytes, valid_hash)

    result = get_expression_analysis("NSCLC", "CD274", "CTLA4", project_root=tmp_path)
    assert result.status == "available"
    assert result.provenance["expression_matrix_sha256_recorded"] == valid_hash


def test_nsclc_expression_matrix_hash_mismatch_blocks_persisted_results(tmp_path):
    import app.services.expression_analysis as expression_service

    matrix_bytes = b"changed synthetic test matrix"
    expected_hash = hashlib.sha256(b"recorded matrix").hexdigest()
    expression_service._sha256_for_file_state.cache_clear()
    _write_minimal_nsclc_artifacts(tmp_path, matrix_bytes, expected_hash)

    with pytest.raises(ExpressionAnalysisError) as error:
        get_expression_analysis("NSCLC", "CD274", "CTLA4", project_root=tmp_path)
    assert error.value.code == "analysis_provenance_mismatch"
    assert "SHA-256" in str(error.value)


def test_nsclc_unreadable_expression_matrix_returns_service_unavailable(tmp_path, monkeypatch):
    import app.services.expression_analysis as expression_service

    matrix_bytes = b"synthetic test matrix"
    expected_hash = hashlib.sha256(matrix_bytes).hexdigest()
    _write_minimal_nsclc_artifacts(tmp_path, matrix_bytes, expected_hash)

    def unreadable(_path):
        raise OSError("synthetic permission error")

    monkeypatch.setattr(expression_service, "_verified_file_sha256", unreadable)
    with pytest.raises(ExpressionAnalysisError) as error:
        get_expression_analysis("NSCLC", "CD274", "CTLA4", project_root=tmp_path)
    assert error.value.status_code == 503
    assert error.value.code == "analysis_artifact_unavailable"
    assert "could not be read" in str(error.value)


def test_api_validation_and_response_contract(monkeypatch):
    with pytest.raises(ValidationError):
        ExpressionAnalysisRequest(indication="NSCLC", target1="CD274", target2="CD274")
    import app.api.routes.expression_analysis as route_module
    from app.schemas.expression_analysis import ExpressionAnalysisResponse

    monkeypatch.setattr(route_module, "get_expression_analysis", lambda *_args: ExpressionAnalysisResponse(
        status="unavailable", readiness_status="blocked", indication="PDAC", dataset_accession="GSE205013",
        target1="CD274", target2="CTLA4", population_context="Unavailable in synthetic route test.",
        expression_unit="not applicable", biological_group_unit="not applicable", biological_group_count=0,
        specimen_count=0, available_analyses=[], unavailable_analyses=[], provenance={},
    ))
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

