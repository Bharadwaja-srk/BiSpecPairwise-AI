"""Automated tests for Task 10D.121 HNSCC safety_score evidence and audit."""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import anndata as ad
import numpy as np
import pandas as pd
import pytest

from feature_engineering.biological_features.safety import (
    calculate_safety_score,
    safety_score,
)
from feature_engineering.feature_schema import FEATURE_ORDER
from feature_engineering.provenance import (
    population_annotation_status,
    validate_normal_reference_configuration,
)
from ml.data.feature_contract import load_feature_store
from scripts.task_10d_121.audit_hnscc_safety_score import (
    HNSCC_BIO_STATUS,
    run_audit,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
STORE_PATH = REPO_ROOT / "data/precomputed_features_hnscc.json"
MANIFEST_PATH = REPO_ROOT / "data/hnscc_geo_fraction_manifest.csv"
AUDIT_JSON_PATH = REPO_ROOT / "docs/task_10d_121_hnscc_safety_score_audit.json"
AUDIT_CSV_PATH = REPO_ROOT / "docs/task_10d_121_hnscc_safety_score_evidence_matrix.csv"


def test_canonical_safety_score_contract_and_formula() -> None:
    assert len(FEATURE_ORDER) == 11
    assert FEATURE_ORDER[5] == "safety_score"

    missing = calculate_safety_score(1.2, float("nan"), 0.8, float("nan"))
    assert missing.status == "unavailable"
    assert math.isnan(missing.value)
    assert math.isnan(safety_score(1.2, float("nan"), 0.8, float("nan")))

    zero_sum = calculate_safety_score(1.5, 1.0, 0.5, 1.0)
    assert zero_sum.status == "calculated"
    assert zero_sum.value == 0.0

    valid = calculate_safety_score(2.0, 0.5, 1.5, 0.5)
    assert valid.status == "calculated"
    assert math.isclose(valid.value, (1.5 * 1.0) / (1.5 + 1.0), rel_tol=1e-9)


@pytest.mark.parametrize("bad_selector", ["sample:PBL", "tissue:peripheral blood", "origin:Whole Blood"])
def test_pbl_and_blood_rejected_as_normal_reference(bad_selector: str) -> None:
    with pytest.raises(ValueError, match="PBL/peripheral blood"):
        validate_normal_reference_configuration(
            normal_selector=bad_selector,
            tumor_selector="sample:CD45-",
            reference_type="adjacent_tissue",
            source="GSE164690 manifest",
        )


def test_hnscc_leiden_population_status_requires_review() -> None:
    status = population_annotation_status("HNSCC", "leiden")
    assert status["status"] == "review_required"
    assert "cluster identifiers" in status["reason"]


def test_hnscc_feature_store_preserves_nan_and_blocks_training() -> None:
    raw = json.loads(STORE_PATH.read_text(encoding="utf-8"))
    assert raw["tumor"] == "HNSCC"
    assert raw["dataset"] == "GSE164690"
    assert raw["feature_order"] == FEATURE_ORDER
    assert len(raw["rows"]) == 9

    for row in raw["rows"]:
        assert row["feature_status"] == "incomplete"
        assert row["missing_features"] == ["safety_score"]
        assert not math.isfinite(float(row["features"]["safety_score"]))
        assert row["provenance"]["normal_split"] == "unavailable"

    snap = load_feature_store(
        STORE_PATH,
        indication="HNSCC",
        biological_validation_status=HNSCC_BIO_STATUS,
    )
    assert snap.training_ready is False
    assert len(snap.complete_pairs) == 0
    assert len(snap.incomplete_pairs) == 9
    assert snap.provenance_issues


def test_hnscc_manifest_has_zero_normal_tissue_and_exact_fraction_counts() -> None:
    df = pd.read_csv(MANIFEST_PATH)
    assert len(df) == 51
    assert df["case_id"].nunique() == 18
    counts = df["fraction"].value_counts().to_dict()
    assert counts == {"PBL": 18, "CD45+": 18, "CD45-": 15}
    all_cases = set(df["case_id"])
    cd45_neg_cases = set(df.loc[df["fraction"] == "CD45-", "case_id"])
    assert sorted(all_cases - cd45_neg_cases) == ["HN02", "HN03", "HN04"]


def test_generated_audit_artifacts_match_verified_facts() -> None:
    audit = json.loads(AUDIT_JSON_PATH.read_text(encoding="utf-8"))
    meta = audit["feature_contract_and_store"]["store_metadata"]
    assert meta["row_count"] == 9
    assert meta["complete_rows"] == 0
    assert meta["incomplete_rows"] == 9
    assert meta["safety_score_nan_count"] == 9
    assert meta["safety_score_finite_count"] == 0
    assert meta["other_10_features_finite_row_count"] == 9
    assert meta["training_ready"] is False

    h5 = audit["h5ad_summary"]
    assert h5["scanned"] is True
    assert h5["shape"] == [143441, 33545]
    assert h5["fraction_cell_counts"] == {"CD45+": 63202, "CD45-": 42457, "PBL": 37782}
    assert sum(h5["fraction_cell_counts"].values()) == 143441
    assert h5["unmatched_cells"] == 0
    assert h5["rows_with_pbl_contamination"] == 8
    assert all(row["cell_count_exact_match"] for row in h5["row_fraction_details"])

    verdict = audit["computability_verdict"]
    assert verdict["computable_from_existing_evidence"] is False
    assert verdict["computable_only_after_approved_external_reference_data"] is True
    assert verdict["scientifically_undefined_without_owner_resolution"] is True

    presence = audit["external_dataset_assessment"]["repo_presence"]
    for accession in ("GSE103322", "GSE172577", "GSE181919"):
        assert presence[accession]["local_data_file_count"] == 0

    with AUDIT_CSV_PATH.open("r", encoding="utf-8", newline="") as handle:
        matrix = list(csv.DictReader(handle))
    assert len(matrix) == 12
    by_id = {row["entity_id"]: row for row in matrix}
    assert by_id["LOC-GSE164690-PBL"]["eligible_as_hnscc_normal_reference"] == "no"
    assert by_id["EXT-GSE103322"]["eligible_as_hnscc_normal_reference"] == "no"
    assert by_id["EXT-GSE172577"]["eligible_as_hnscc_normal_reference"] == "no"
    assert by_id["EXT-GSE181919"]["eligible_as_hnscc_normal_reference"] == "yes_conditional"
    assert by_id["ALT-ZERO-IMPUTE"]["eligibility_status"] == "FORBIDDEN"
    assert by_id["ALT-PBL-AS-NORMAL"]["eligibility_status"] == "FORBIDDEN"


def test_run_audit_end_to_end_with_synthetic_h5ad_fixture(tmp_path: Path) -> None:
    store = {
        "version": "build_feature_store/1.0",
        "created": "2026-10-16T00:00:00Z",
        "tumor": "HNSCC",
        "dataset": "GSE164690",
        "feature_order": FEATURE_ORDER,
        "rows": [
            {
                "target1": "EGFR",
                "target2": "MET",
                "tumor": "HNSCC",
                "features": {k: (float("nan") if k == "safety_score" else 0.25) for k in FEATURE_ORDER},
                "missing_features": ["safety_score"],
                "feature_status": "incomplete",
                "provenance": {
                    "dataset": "GSE164690",
                    "matrix": "fixture.h5ad",
                    "populations": ["1"],
                    "population_column": "leiden",
                    "cells_used": 3,
                    "normal_split": "unavailable",
                },
            }
        ],
    }
    store_file = tmp_path / "store.json"
    store_file.write_text(json.dumps(store), encoding="utf-8")

    manifest_df = pd.DataFrame(
        [
            {"geo_accession": "GSM1", "case_id": "HN01", "fraction": "PBL", "evidence_url": "https://example/1"},
            {"geo_accession": "GSM2", "case_id": "HN01", "fraction": "CD45+", "evidence_url": "https://example/2"},
            {"geo_accession": "GSM3", "case_id": "HN01", "fraction": "CD45-", "evidence_url": "https://example/3"},
        ]
    )
    manifest_file = tmp_path / "manifest.csv"
    manifest_df.to_csv(manifest_file, index=False)

    X = np.array(
        [
            [0.0, 0.0, 10.0],
            [0.0, 2.0, 8.0],
            [5.0, 1.0, 4.0],
        ],
        dtype=np.float32,
    )
    obs = pd.DataFrame(
        {
            "sample": ["GSM1_HN01", "GSM2_HN01", "GSM3_HN01"],
            "leiden": ["1", "1", "1"],
        },
        index=["c1", "c2", "c3"],
    )
    var = pd.DataFrame(index=["EGFR", "MET", "GAPDH"])
    h5_file = tmp_path / "fixture.h5ad"
    ad.AnnData(X=X, obs=obs, var=var).write_h5ad(h5_file)

    payload, matrix = run_audit(
        store_path=store_file,
        manifest_path=manifest_file,
        h5ad_path=h5_file,
        skip_h5ad=False,
    )
    assert payload["h5ad_summary"]["scanned"] is True
    assert payload["h5ad_summary"]["rows_with_pbl_contamination"] == 1
    assert payload["h5ad_summary"]["row_fraction_details"][0]["cell_count_exact_match"] is True
    egfr = next(p for p in payload["h5ad_summary"]["target_fraction_profiles"] if p["gene_symbol"] == "EGFR")
    assert egfr["pbl_det_pct"] == 0.0
    assert egfr["cd45_neg_det_pct"] == 100.0
    assert len(matrix) == 12
