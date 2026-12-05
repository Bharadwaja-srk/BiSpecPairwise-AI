from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
import pytest
from scipy import sparse

from feature_engineering.nsclc_v2_pipeline import (
    aggregate_patient_features,
    extract_target_expression,
    normalize_csr_block,
    normalize_h5ad_chunked,
    patient_tissue_specimens,
    validate_crosswalk,
    validate_feature_values,
    validate_gene_ids,
)
from feature_engineering.feature_schema import FEATURE_ORDER
from feature_engineering.feature_builder import build_features


def _project_root() -> Path:
    return Path(__file__).resolve().parents[2]


@pytest.mark.external_artifact
def test_source_crosswalk_is_complete_and_matches_feature_subset():
    root = _project_root()
    source = __import__("anndata").read_h5ad(
        root / "data/processed/nsclc_feat.h5ad", backed="r"
    )
    try:
        origins = {}
        for sample in source.obs["Sample"].astype(str).unique():
            values = source.obs.loc[source.obs["Sample"].astype(str) == sample, "Sample_Origin"].astype(str).unique()
            assert len(values) == 1
            origins[sample] = values[0]
        with open(root / "data/processed/nsclc_v2/specimen_patient_crosswalk.csv", newline="", encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        validated = validate_crosswalk(rows, origins)
        assert len(validated) == 22
        assert len({row["patient_id"] for row in validated}) == 12
        assert sum(row["match_status"] == "matched" for row in validated) == 20
        assert sum(row["match_status"] == "normal_only" for row in validated) == 1
        assert sum(row["match_status"] == "tumor_only" for row in validated) == 1
    finally:
        source.file.close()


@pytest.mark.external_artifact
def test_crosswalk_rejects_duplicate_or_wrong_tissue_mapping():
    root = _project_root()
    with open(root / "data/processed/nsclc_v2/specimen_patient_crosswalk.csv", newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    origins = {row["sample_id"]: row["tissue_origin"] for row in rows}
    duplicate = rows + [dict(rows[0])]
    with pytest.raises(ValueError, match="duplicate"):
        validate_crosswalk(duplicate, origins)
    wrong = [dict(row) for row in rows]
    wrong[0]["tissue_origin"] = "tLung"
    with pytest.raises(ValueError, match="origin mismatch"):
        validate_crosswalk(wrong, origins)


def test_normalization_is_sparse_log1p_and_does_not_mutate_counts():
    raw = sparse.csr_matrix(np.array([[1, 3], [0, 0], [2, 0]], dtype=np.int32))
    original = raw.copy()
    result = normalize_csr_block(raw, target_sum=100.0)
    np.testing.assert_array_equal(raw.toarray(), original.toarray())
    assert sparse.isspmatrix_csr(result)
    assert result.dtype == np.float32
    recovered = result.copy()
    recovered.data = np.expm1(recovered.data)
    np.testing.assert_allclose(np.asarray(recovered.sum(axis=1)).ravel(), [100, 0, 100], atol=1e-4)
    assert np.isfinite(result.data).all()
    assert np.all(result.data >= 0)


def test_normalization_rejects_noninteger_negative_and_nonfinite_input():
    for invalid in (
        sparse.csr_matrix([[1.5, 0.0]]),
        sparse.csr_matrix([[-1, 0]], dtype=np.int32),
        sparse.csr_matrix([[np.inf, 0.0]]),
    ):
        with pytest.raises(ValueError, match="finite, nonnegative integer"):
            normalize_csr_block(invalid)


def test_target_gene_validation_rejects_duplicate_and_missing_symbols():
    assert validate_gene_ids(["EGFR", "MET"], ["EGFR", "MET"]) == {"EGFR": 0, "MET": 1}
    with pytest.raises(ValueError, match="not unique"):
        validate_gene_ids(["EGFR", "egfr"], ["EGFR"])
    with pytest.raises(ValueError, match="missing"):
        validate_gene_ids(["EGFR"], ["EGFR", "MET"])


def test_target_expression_extraction_maps_symbols_to_compact_columns():
    matrix = sparse.csr_matrix(np.array([[1, 2, 3], [4, 5, 6]], dtype=np.float32))
    class Matrix:
        n_obs = 2
        X = matrix
    result, compact = extract_target_expression(
        Matrix(), {"EGFR": 2, "MET": 0}, ["EGFR", "MET"], chunk_rows=1
    )
    assert compact == {"EGFR": 0, "MET": 1}
    np.testing.assert_array_equal(result, np.array([[3, 1], [6, 4]], dtype=np.float32))


@pytest.mark.external_artifact
def test_patient_tissue_selection_keeps_unmatched_normal_out_of_tumor_features():
    root = _project_root()
    with open(root / "data/processed/nsclc_v2/specimen_patient_crosswalk.csv", newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert patient_tissue_specimens(rows, "P0006") == ("LUNG_T06", "LUNG_N06")
    assert patient_tissue_specimens(rows, "P0025") == ("LUNG_T25", None)
    assert patient_tissue_specimens(rows, "P0001") == (None, "LUNG_N01")


def test_patient_feature_aggregation_is_equal_weight_and_preserves_missingness():
    rows = [
        {"features": {name: 1.0 for name in FEATURE_ORDER}},
        {"features": {name: 3.0 for name in FEATURE_ORDER}},
    ]
    rows[0]["features"]["safety_score"] = None
    rows[1]["features"]["safety_score"] = 5.0
    result = aggregate_patient_features(rows)
    assert result["target_activity_1"] == 2.0
    assert result["safety_score"] == 5.0
    rows[0]["features"]["safety_score"] = None
    rows[1]["features"]["safety_score"] = None
    assert aggregate_patient_features(rows)["safety_score"] is None


def test_feature_builder_is_reproducible_for_fixed_patient_expression():
    args = (
        "A", "B", np.array([0.0, 1.0, 2.0, 0.0]),
        np.array([1.0, 0.0, 2.0, 0.0]), 1.0, 0.5, 1.2, 0.4,
    )
    kwargs = {
        "pathways": {"P1": {"A", "B"}, "P2": {"A"}},
        "embeddings": {"A": np.array([1.0, 0.0]), "B": np.array([0.0, 1.0])},
    }
    first = build_features(*args, **kwargs)["features"]
    second = build_features(*args, **kwargs)["features"]
    assert first == second
    validate_feature_values(first)


def test_feature_range_validation_preserves_only_documented_safety_missingness():
    values = {name: 0.5 for name in FEATURE_ORDER}
    values["safety_score"] = None
    validate_feature_values(values, allow_missing_safety=True)
    with pytest.raises(ValueError, match="missing"):
        validate_feature_values(values)
    values["safety_score"] = 0.5
    values["double_positive"] = 1.5
    with pytest.raises(ValueError, match="above expected range"):
        validate_feature_values(values)


@pytest.mark.external_artifact
def test_chunked_h5ad_writer_roundtrips_normalized_counts_and_patient_metadata(tmp_path):
    import anndata as ad

    root = _project_root()
    crosswalk = root / "data/processed/nsclc_v2/specimen_patient_crosswalk.csv"
    with open(crosswalk, newline="", encoding="utf-8") as stream:
        mapping = list(csv.DictReader(stream))
    sample_names = [row["sample_id"] for row in mapping]
    obs = __import__("pandas").DataFrame(
        {
            "Sample": sample_names,
            "Sample_Origin": [row["tissue_origin"] for row in mapping],
        },
        index=[f"cell-{i}" for i in range(len(sample_names))],
    )
    source = tmp_path / "source.h5ad"
    output = tmp_path / "normalized.h5ad"
    ad.AnnData(
        X=sparse.csr_matrix(np.tile(np.array([[2, 3]], dtype=np.int32), (22, 1))),
        obs=obs,
        var=__import__("pandas").DataFrame(index=["EGFR", "MET"]),
    ).write_h5ad(source)
    result = normalize_h5ad_chunked(
        source, output, crosswalk, {"EGFR", "MET"}, chunk_rows=5, target_sum=100.0
    )
    assert result["shape"] == [22, 2]
    assert result["nnz"] == 44
    normalized = ad.read_h5ad(output, backed="r")
    try:
        assert normalized.shape == (22, 2)
        assert normalized.obs["patient_id"].notna().all()
        assert set(normalized.obs["Sample_Origin"]) == {"nLung", "tLung"}
        inverse = normalized.X[:].tocsr()
        inverse.data = np.expm1(inverse.data)
        np.testing.assert_allclose(np.asarray(inverse.sum(axis=1)).ravel(), 100.0, atol=1e-4)
    finally:
        normalized.file.close()


def test_chunked_h5ad_writer_refuses_existing_output(tmp_path):
    output = tmp_path / "already_there.h5ad"
    output.write_text("preserve", encoding="utf-8")
    with pytest.raises(FileExistsError, match="refusing to overwrite"):
        normalize_h5ad_chunked(
            tmp_path / "missing.h5ad",
            output,
            tmp_path / "missing.csv",
            {"EGFR"},
        )
    assert output.read_text(encoding="utf-8") == "preserve"

