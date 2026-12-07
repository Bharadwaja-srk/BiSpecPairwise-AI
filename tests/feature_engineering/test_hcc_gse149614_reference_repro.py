"""Tests for Task 10D.115 GSE149614 reference recovery and HCC concordance helpers."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "scripts" / "task_10d_115"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from hcc_validation_lib import (  # noqa: E402
    CANDIDATE_PANEL_BY_CLUSTER,
    PANELS,
    classify_cluster_v1_1,
    ordered_panel_genes,
    panel_detection_metrics,
)
from reproduce_hcc_local_concordance import (  # noqa: E402
    _evaluate_external_panel,
    _local_site_breakdown,
)


def test_panel_and_cluster_universe() -> None:
    genes = ordered_panel_genes()
    assert len(PANELS) == 10
    assert len(genes) == 54
    assert len(CANDIDATE_PANEL_BY_CLUSTER) == 21


def test_panel_detection_metrics_exact() -> None:
    detected = np.array(
        [
            [True, True, False, False],
            [True, False, True, False],
        ],
        dtype=bool,
    )
    group = np.array([True, True, False, False])
    other = ~group
    metrics = panel_detection_metrics(detected, None, group, other)
    assert metrics["expected_detection_pct"] == pytest.approx(75.0)
    assert metrics["other_detection_pct"] == pytest.approx(25.0)
    assert metrics["relative_ratio"] == pytest.approx(3.0)
    assert metrics["coexpress2_expected_pct"] == pytest.approx(50.0)
    assert metrics["coexpress2_other_pct"] == pytest.approx(0.0)


def test_classify_cluster_rules() -> None:
    pcts = {k: 5.0 for k in PANELS}
    pcts["Myeloid"] = 50.0
    label, conflict = classify_cluster_v1_1(7, "Myeloid", True, True, True, True, pcts)
    assert (label, conflict) == ("Supported", False)

    pcts_tnk = {k: 5.0 for k in PANELS}
    pcts_tnk["T_cell"] = 33.8
    pcts_tnk["NK"] = 25.1
    label_amb, conflict_amb = classify_cluster_v1_1(4, "NK", True, True, False, False, pcts_tnk)
    assert (label_amb, conflict_amb) == ("Ambiguous", True)

    label_na, conflict_na = classify_cluster_v1_1(1, "Treg", True, True, True, False, pcts)
    assert (label_na, conflict_na) == ("Not assessable", False)


def test_site_and_external_evaluation_helpers() -> None:
    d = np.array(
        [
            [True] * 25 + [False] * 25 + [True] * 25 + [False] * 25,
            [True] * 25 + [False] * 25 + [True] * 25 + [False] * 25,
        ],
        dtype=bool,
    )
    cmask = np.array([True] * 25 + [False] * 25 + [True] * 25 + [False] * 25)
    other = ~cmask
    patients = np.array(["P1"] * 50 + ["P1"] * 50)
    tissues = np.array(["Tumor"] * 50 + ["Adjacent_normal"] * 50)
    site_stats = _local_site_breakdown(cmask, other, d, patients, tissues)
    assert site_stats["Tumor"]["cluster_detection_pct"] == pytest.approx(100.0)
    assert site_stats["Tumor"]["eligible_patients_n20"] == 1
    assert site_stats["Adjacent_normal"]["patient_dir_pos_n"] == 1

    fake_ref = {
        "Myeloid": {
            "expected_detection_pct": 68.0,
            "other_detection_pct": 26.0,
            "patient_eligible_n20": 10,
            "patient_direction_positive_n": 10,
            "tumor_plus_normal": {"expected_detection_pct": 66.0, "other_detection_pct": 25.0},
            "tumor_plus_normal_patient_dir": "10/10",
            "site_results": {"Tumor": {"expected_detection_pct": 70.0, "other_detection_pct": 24.0}},
            "patient_results_by_site": {"Tumor": {"eligible_n20": 9, "direction_positive_n": 9}},
        }
    }
    res_tumor, ok_tumor = _evaluate_external_panel("Myeloid", fake_ref, site_mode="Tumor")
    assert ok_tumor is True
    assert res_tumor["site_mode"] == "Tumor"
    res_tnk, ok_tnk = _evaluate_external_panel("NK", fake_ref, site_mode="Tumor")
    assert ok_tnk is False and "pooled" in res_tnk.lower() or "broad t/nk" in res_tnk.lower()


@pytest.mark.external_artifact
def test_reproduced_gse149614_and_local_outputs() -> None:
    ref_dir = Path("data/processed/experiments/hcc_reference_gse149614_v1")
    ext_json = json.loads((ref_dir / "gse149614_reproduced_summary.json").read_text(encoding="utf-8"))
    loc_json = json.loads((ref_dir / "hcc_local_reproduced_validation.json").read_text(encoding="utf-8"))

    assert ext_json["metadata"]["rows"] == 71915
    assert ext_json["metadata"]["patients_n"] == 10
    assert ext_json["count_matrix"]["gene_rows"] == 25712
    assert ext_json["support_files"]["crosswalk_file"]["exact_cell_and_celltype_match"] is True
    assert ext_json["support_files"]["ensembl_mapping_file"]["all_panel_genes_mapped"] is True
    assert loc_json["authoritative_decision_preserved"] == "PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING"
    assert loc_json["cohort_overlap_audit"]["accession_distinct"] is True
    assert loc_json["cohort_overlap_audit"]["participant_non_overlap_proven"] is False
    assert loc_json["classification_totals"] == {
        "Partially supported": 8,
        "Supported": 5,
        "Ambiguous": 5,
        "Not assessable": 3,
    }
