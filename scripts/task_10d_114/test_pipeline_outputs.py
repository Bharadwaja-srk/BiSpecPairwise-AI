"""Pytest checks for Task 10D.114 outputs (read-only, no network)."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "processed" / "experiments" / "NSCLC_task_10d_114"
DOCS = ROOT / "docs"


@pytest.fixture(scope="module")
def crosswalk() -> pd.DataFrame:
    return pd.read_csv(OUT / "nsclc_patient_crosswalk.csv", dtype=str)


def test_crosswalk_completeness(crosswalk: pd.DataFrame) -> None:
    assert len(crosswalk) == 58
    assert crosswalk["geo_accession"].nunique() == 58
    assert crosswalk["sample_id"].nunique() == 58
    assert crosswalk["patient_id"].nunique() == 44
    assert crosswalk["patient_id"].str.fullmatch(r"P\d{4}").all()
    assert crosswalk["patient_id"].notna().all()


def test_crosswalk_cell_totals(crosswalk: pd.DataFrame) -> None:
    assert crosswalk["canonical_cells"].astype(int).sum() == 208505
    assert crosswalk["raw_annotation_cells"].astype(int).sum() == 208506


def test_crosswalk_replication_structure(crosswalk: pd.DataFrame) -> None:
    per_patient = crosswalk.groupby("patient_id")["sample_id"].nunique()
    assert (per_patient == 1).sum() == 30
    assert (per_patient == 2).sum() == 14
    assert (per_patient > 2).sum() == 0


def test_existing_22_row_crosswalk_consistent(crosswalk: pd.DataFrame) -> None:
    sub = crosswalk[crosswalk["existing_v2_crosswalk"] == "yes"]
    assert len(sub) == 22
    assert (sub["patient_id"] == sub["existing_v2_patient_id"]).all()


def test_cluster_summary_denominators() -> None:
    cs = pd.read_csv(OUT / "cluster_patient_summary.csv")
    assert len(cs) == 29
    assert cs["cells"].sum() == 208505
    assert (cs["top_patient_cells"] <= cs["cells"]).all()
    assert ((cs["top_patient_share"] - cs["top_patient_cells"] / cs["cells"]).abs() < 1e-3).all()


def test_patient_flags_match_definition() -> None:
    cs = pd.read_csv(OUT / "cluster_patient_summary.csv")
    expected = (cs["top_patient_share"] > 0.60) & (cs["patients_ge20_cells"] < 3)
    assert (cs["patient_concentration_flag"] == expected).all()
    assert set(cs.loc[expected, "cluster"].astype(int)) == {11, 12, 17, 18, 19, 21, 24, 25}


def test_reproduces_task_10d_90() -> None:
    cmp = pd.read_csv(OUT / "consistency_vs_10d90.csv")
    assert cmp["cells_match"].all()
    assert cmp["samples_match"].all()
    assert cmp["patients_match"].all()
    assert cmp["patients_ge20_match"].all()
    assert cmp["top_patient_match"].all()


def test_lopo_invariants() -> None:
    lopo = pd.read_csv(OUT / "patient_sensitivity_lopo.csv")
    assert (lopo["remaining_cells"] <= lopo["baseline_cells"]).all()
    assert lopo.loc[lopo["remaining_cells"] > 0, "remaining_top_patient_share"].between(0, 1).all()
    assert set(lopo.loc[lopo["baseline_flag"], "cluster"].astype(int)) == {11, 12, 17, 18, 19, 21, 24, 25}


def test_marker_detection_bounds() -> None:
    md = pd.read_csv(OUT / "marker_detection_by_cluster.csv")
    assert len(md) == 29 * 27
    assert md["detection_fraction"].between(0, 1).all()
    assert md["detected_cells"].ge(0).all()
    assert (md["detected_cells"] <= md["cluster_cells"]).all()
    assert md.groupby("cluster")["cluster_cells"].nunique().eq(1).all()
    assert md.drop_duplicates("cluster")["cluster_cells"].sum() == 208505


def test_published_crosswalk_matches_output() -> None:
    a = (DOCS / "task_10d_114_nsclc_patient_crosswalk.csv").read_bytes()
    b = (OUT / "nsclc_patient_crosswalk.csv").read_bytes()
    assert a == b


def test_no_cluster_labels_modified() -> None:
    cs = pd.read_csv(OUT / "cluster_patient_summary.csv")
    assert sorted(cs["cluster"].astype(int)) == list(range(29))
