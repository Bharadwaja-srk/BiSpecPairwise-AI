"""Unit tests for safe PDAC target-preserving preprocessing inputs."""

from __future__ import annotations

import pytest
import numpy as np
import pandas as pd
import scipy.sparse as sp

from feature_engineering.pdac_preprocessing import (
    annotation_readiness,
    inspect_target_coverage,
    normal_reference_readiness,
    parse_10x_feature_table,
    preprocess_target_preserving_adata,
    pdac_feature_readiness,
    read_target_symbols,
    select_sample_ids,
    target_and_hvg_mask,
    validate_sample_metadata,
    write_versioned_output,
)
from feature_engineering.feature_schema import FEATURE_ORDER


def test_10x_feature_parser_preserves_identifiers_symbols_and_rejects_duplicate_ids():
    rows = parse_10x_feature_table([
        "ENSG000001\tCD274\tGene Expression\n",
        "ENSG000002\tCTLA4\tGene Expression\n",
    ])
    assert rows[0] == {
        "gene_id": "ENSG000001", "gene_symbol": "CD274", "feature_type": "Gene Expression"
    }
    with pytest.raises(ValueError, match="duplicate gene identifiers"):
        parse_10x_feature_table(["ENSG000001\tA\n", "ENSG000001\tB\n"])


def test_target_universe_reads_symbols_and_reports_source_mapping_status(tmp_path):
    csv_path = tmp_path / "targets.csv"
    csv_path.write_text("gene_symbol\nCD274\nCTLA4\n", encoding="utf-8")
    targets = read_target_symbols(csv_path)
    report = inspect_target_coverage([
        {"gene_id": "ENSG1", "gene_symbol": "CD274"},
        {"gene_id": "ENSG2", "gene_symbol": "CTLA4"},
    ], targets)
    assert report["status"] == "complete"
    assert report["symbol_to_gene_id"] == {"CD274": "ENSG1", "CTLA4": "ENSG2"}
    assert "nonzero expression" in report["evidence_scope"]

    missing = inspect_target_coverage([{"gene_id": "ENSG1", "gene_symbol": "CD274"}], targets)
    assert missing["status"] == "incomplete"
    assert missing["missing_symbols"] == ["CTLA4"]
    assert "CTLA4" not in missing["symbol_to_gene_id"]


def test_hvgs_and_required_targets_are_unioned_without_filling_missing_genes():
    selected, report = target_and_hvg_mask(
        ["ENSG_HVG", "ENSG_TARGET", "ENSG_OTHER"],
        ["HVG", "CD274", "OTHER"],
        [True, False, False],
        ["CD274", "CTLA4"],
    )
    assert selected == [True, True, False]
    assert report["retained_unique_targets"] == ["CD274"]
    assert report["missing_targets"] == ["CTLA4"]
    assert report["selected_gene_count"] == 2


def test_duplicate_gene_ids_fail_and_duplicate_target_symbols_stay_ambiguous():
    with pytest.raises(ValueError, match="duplicate gene identifiers"):
        inspect_target_coverage([
            {"gene_id": "ENSG1", "gene_symbol": "CD274"},
            {"gene_id": "ENSG1", "gene_symbol": "CTLA4"},
        ], ["CD274"])

    selected, report = target_and_hvg_mask(
        ["ENSG1", "ENSG2"], ["CD274", "CD274"], [False, False], ["CD274"]
    )
    assert selected == [True, True]
    assert report["ambiguous_targets"] == {"CD274": ["ENSG1", "ENSG2"]}
    assert report["retained_unique_count"] == 0


def _sample_rows():
    return [
        {"sample_id": "GSM1_P01", "geo_accession": "GSM1", "patient_id": "P01", "tissue_origin": "primary_pancreatic",
         "treatment_status": "pre_treatment", "metadata_source": "GEO GSM1"},
        {"sample_id": "GSM2_P02", "geo_accession": "GSM2", "patient_id": "P02", "tissue_origin": "liver_metastasis",
         "treatment_status": "pre_treatment", "metadata_source": "GEO GSM2"},
        {"sample_id": "GSM3_P03", "geo_accession": "GSM3", "patient_id": "P03", "tissue_origin": "primary_pancreatic",
         "treatment_status": "post_treatment", "metadata_source": "GEO GSM3"},
    ]


def test_sample_origin_and_treatment_are_validated_and_filtered_explicitly():
    ids = ["GSM1_P01", "GSM2_P02", "GSM3_P03"]
    audit = validate_sample_metadata(ids, _sample_rows())
    assert audit["status"] == "verified"
    selection = select_sample_ids(audit)
    assert selection["selected_sample_ids"] == ["GSM1_P01"]
    assert selection["excluded_sample_ids"] == ["GSM2_P02", "GSM3_P03"]
    assert selection["criteria"] == {
        "tissue_origin": "primary_pancreatic", "treatment_status": "pre_treatment"
    }


def test_missing_or_ambiguous_sample_metadata_blocks_selection():
    ids = ["GSM1_P01", "GSM2_P02"]
    missing = validate_sample_metadata(ids, _sample_rows()[:1])
    assert missing["status"] == "review_required"
    assert missing["missing_records"] == ["GSM2_P02"]
    with pytest.raises(ValueError, match="metadata is incomplete"):
        select_sample_ids(missing)

    ambiguous_rows = _sample_rows()[:1]
    ambiguous_rows[0]["treatment_status"] = "unknown"
    ambiguous = validate_sample_metadata(["GSM1_P01"], ambiguous_rows)
    assert ambiguous["status"] == "review_required"
    assert ambiguous["unresolved_samples"][0]["sample_id"] == "GSM1_P01"


def test_sample_ids_are_not_cell_annotations_and_annotations_remain_unverified():
    sample_only = annotation_readiness(["sample", "sample_id", "n_genes"], "sample_id")
    assert sample_only["status"] == "review_required"
    assert annotation_readiness(["sample_id", "leiden"], "leiden")["status"] == "review_required"
    annotation = annotation_readiness(["cell_type"], "cell_type", "local note", verified=False)
    assert annotation["status"] == "unverified"


def test_no_normal_pancreas_and_liver_metastasis_never_make_safety_available():
    assert normal_reference_readiness()["status"] == "unavailable"
    liver = normal_reference_readiness("liver_metastasis", "GSE205013 liver tumor")
    assert liver["status"] == "unsupported"
    assert "not normal pancreas" in liver["reason"]


def test_versioned_writer_refuses_existing_output(tmp_path):
    existing = tmp_path / "already-built.h5ad"
    existing.write_text("preserve", encoding="utf-8")
    with pytest.raises(FileExistsError, match="refusing to overwrite"):
        write_versioned_output(None, existing)
    assert existing.read_text(encoding="utf-8") == "preserve"
    with pytest.raises(ValueError, match="pdac_target_preserving_v1"):
        write_versioned_output(None, tmp_path / "new-output.h5ad")


def test_feature_readiness_preserves_missing_inputs_and_canonical_order():
    readiness = pdac_feature_readiness(
        expression_source_available=True,
        sample_metadata_status="review_required",
        cell_annotation_status="review_required",
        normal_reference_status="unavailable",
        pathway_resource_status="available",
        embedding_resource_status="available",
        target_coverage_status="complete",
        pathway_target_coverage_status="complete",
        embedding_target_coverage_status="complete",
    )
    assert list(readiness) == FEATURE_ORDER
    assert readiness["safety_score"]["status"] == "unavailable"
    assert readiness["target_activity_1"]["status"] == "unavailable"
    assert "verified cell-population annotations" in readiness["target_activity_1"]["missing_inputs"]
    assert readiness["pathway_similarity"]["status"] == "inputs_available_not_calculated"
    assert readiness["pathway_similarity"]["calculated"] is False

    partial = pdac_feature_readiness(
        expression_source_available=True,
        sample_metadata_status="review_required",
        cell_annotation_status="review_required",
        normal_reference_status="unavailable",
        pathway_resource_status="available",
        embedding_resource_status="available",
        target_coverage_status="complete",
        pathway_target_coverage_status="complete",
        embedding_target_coverage_status="partial",
    )
    assert partial["gene_embedding_distance"]["status"] == "partially_available"


def test_synthetic_preprocessing_keeps_target_outside_hvg_and_records_limits():
    anndata = pytest.importorskip("anndata")
    x = sp.csr_matrix(np.array([
        [1, 0, 2], [0, 1, 1], [2, 1, 0], [0, 0, 3], [1, 2, 0], [0, 1, 2],
    ], dtype=np.float32))
    obs = pd.DataFrame({
        "sample_id": ["S1"] * 6,
        "geo_accession": ["GSM1"] * 6,
        "patient_id": ["P1"] * 6,
    }, index=[f"S1_C{i}" for i in range(6)])
    var = pd.DataFrame({"gene_symbol": ["HVG", "CD274", "OTHER"]},
                       index=["ENSG_HVG", "ENSG_CD274", "ENSG_OTHER"])
    adata = anndata.AnnData(X=x, obs=obs, var=var)

    class FakePP:
        @staticmethod
        def calculate_qc_metrics(matrix, qc_vars, percent_top, inplace):
            matrix.obs["pct_counts_mt"] = 0.0
            matrix.obs["n_genes_by_counts"] = 2

        @staticmethod
        def filter_cells(matrix, min_genes):
            return None

        @staticmethod
        def normalize_total(matrix, target_sum):
            return None

        @staticmethod
        def log1p(matrix):
            return None

        @staticmethod
        def highly_variable_genes(matrix, n_top_genes, subset):
            matrix.var["highly_variable"] = [True, False, False]

    sample_metadata = {
        "status": "verified",
        "samples": {"S1": {"geo_accession": "GSM1", "tissue_origin": "primary_pancreatic", "treatment_status": "pre_treatment"}},
    }
    selection = {
        "status": "selected", "policy": "primary_pre_treatment",
        "criteria": {"tissue_origin": "primary_pancreatic", "treatment_status": "pre_treatment"},
        "selected_sample_ids": ["S1"],
    }
    output = preprocess_target_preserving_adata(
        adata, ["CD274"], selection, sample_metadata=sample_metadata,
        n_top_genes=1, min_genes=1, scanpy_module=type("FakeScanpy", (), {"pp": FakePP}),
    )
    assert list(output.var_names) == ["ENSG_HVG", "ENSG_CD274"]
    assert output.var["bspai_required_target"].tolist() == [False, True]
    provenance = output.uns["bspai_pdac_target_preserving"]
    assert provenance["dimensions_before"] == {"cells": 6, "genes": 3}
    assert provenance["dimensions_after"] == {"cells": 6, "genes": 2}
    assert provenance["retained_target_detections"] == {
        "ENSG_CD274": {"symbol": "CD274", "cells_with_detected_expression": 4},
    }
    assert provenance["safety_score_status"] == "unavailable"
    assert provenance["feature_readiness"]["target_activity_1"]["calculated"] is False


def test_all_five_pdac_clinical_targets_are_uniquely_mapped_and_preserved_outside_hvg():
    targets = ["CD274", "CTLA4", "ERBB2", "ERBB3", "PDCD1"]
    features = [
        {"gene_id": f"ENSG_PDac_{index}", "gene_symbol": symbol}
        for index, symbol in enumerate(targets, start=1)
    ]
    coverage = inspect_target_coverage(features, targets)
    selected, selection = target_and_hvg_mask(
        [row["gene_id"] for row in features],
        [row["gene_symbol"] for row in features],
        [False] * len(features),
        targets,
    )

    assert coverage["status"] == "complete"
    assert coverage["uniquely_mapped_count"] == 5
    assert selection["retained_unique_targets"] == targets
    assert selected == [True] * 5


def test_noncanonical_alias_is_not_silently_mapped_to_a_required_target():
    coverage = inspect_target_coverage(
        [{"gene_id": "ENSG_ALIAS", "gene_symbol": "PD-L1"}],
        ["CD274"],
    )
    assert coverage["status"] == "incomplete"
    assert coverage["missing_symbols"] == ["CD274"]
    assert coverage["symbol_to_gene_id"] == {}


def test_target_preserving_normalization_is_deterministic_and_keeps_patient_provenance():
    anndata = pytest.importorskip("anndata")
    targets = ["CD274", "CTLA4", "ERBB2", "ERBB3", "PDCD1"]
    x = sp.csr_matrix(np.array([
        [1, 2, 3, 4, 5],
        [2, 1, 0, 3, 4],
        [0, 1, 2, 1, 3],
    ], dtype=np.float32))
    obs = pd.DataFrame({
        "sample_id": ["GSM6204109_P01"] * 3,
        "geo_accession": ["GSM6204109"] * 3,
        "patient_id": ["P01"] * 3,
    }, index=[f"P01_cell_{index}" for index in range(3)])
    var = pd.DataFrame(
        {"gene_symbol": targets},
        index=[f"ENSG_PDac_{index}" for index in range(1, 6)],
    )
    source = anndata.AnnData(X=x, obs=obs, var=var)
    sample_metadata = {
        "status": "verified",
        "samples": {
            "GSM6204109_P01": {
                "geo_accession": "GSM6204109",
                "patient_id": "P01",
                "tissue_origin": "primary_pancreatic",
                "treatment_status": "pre_treatment",
            }
        },
    }
    selection = {
        "status": "selected",
        "policy": "primary_pre_treatment",
        "criteria": {
            "tissue_origin": "primary_pancreatic",
            "treatment_status": "pre_treatment",
        },
        "selected_sample_ids": ["GSM6204109_P01"],
    }

    class FakePP:
        @staticmethod
        def calculate_qc_metrics(matrix, qc_vars, percent_top, inplace):
            matrix.obs["pct_counts_mt"] = 0.0

        @staticmethod
        def filter_cells(matrix, min_genes):
            return None

        @staticmethod
        def normalize_total(matrix, target_sum):
            totals = np.asarray(matrix.X.sum(axis=1)).ravel()
            matrix.X = (sp.diags(target_sum / totals) @ matrix.X).tocsr()

        @staticmethod
        def log1p(matrix):
            matrix.X.data = np.log1p(matrix.X.data)

        @staticmethod
        def highly_variable_genes(matrix, n_top_genes, subset):
            matrix.var["highly_variable"] = False

    fake_scanpy = type("FakeScanpy", (), {"pp": FakePP})
    outputs = [
        preprocess_target_preserving_adata(
            source.copy(), targets, selection, sample_metadata=sample_metadata,
            n_top_genes=2, min_genes=1, target_sum=1000, scanpy_module=fake_scanpy,
        )
        for _ in range(2)
    ]

    assert list(outputs[0].var["gene_symbol"]) == targets
    assert list(outputs[0].var["bspai_required_target"]) == [True] * 5
    assert set(outputs[0].obs["patient_id"]) == {"P01"}
    assert set(outputs[0].obs["geo_accession"]) == {"GSM6204109"}
    np.testing.assert_allclose(outputs[0].X.toarray(), outputs[1].X.toarray())
    np.testing.assert_allclose(outputs[0].X.toarray()[0, 0], np.log1p(1000 / 15))
