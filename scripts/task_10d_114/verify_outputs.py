"""Verify Task 10D.114 outputs and write a SHA-256 manifest.

Checks are independent of the analysis code: they re-read outputs and assert
documented invariants. Exit code 0 only if all checks pass.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "processed" / "experiments" / "NSCLC_task_10d_114"
DOCS_CROSSWALK = ROOT / "docs" / "task_10d_114_nsclc_patient_crosswalk.csv"

REQUIRED = [
    "geo_gsm_metadata.csv",
    "crosswalk_validation.json",
    "nsclc_patient_crosswalk.csv",
    "cluster_patient_counts.csv",
    "cluster_sample_counts.csv",
    "cluster_origin_counts.csv",
    "cluster_author_label_counts.csv",
    "cluster_patient_summary.csv",
    "consistency_vs_10d90.csv",
    "cluster_composition_summary.json",
    "patient_sensitivity_lopo.csv",
    "patient_sensitivity_summary.csv",
    "origin_exclusion_sensitivity.csv",
    "origin_exclusion_summary.csv",
    "patient_sensitivity_summary.json",
    "marker_detection_by_cluster.csv",
    "marker_detection_overall.csv",
    "marker_pair_codetection_by_cluster.csv",
    "marker_patient_detection_counts.csv",
    "marker_feasibility_summary.json",
    "marker_cluster_top5.csv",
    "marker_group_presence_by_cluster.csv",
    "marker_patient_recurrence_feasibility.csv",
    "marker_summary_stats.json",
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    checks: dict[str, object] = {}
    checks["missing_required"] = [f for f in REQUIRED if not (OUT / f).exists()]

    geo = pd.read_csv(OUT / "geo_gsm_metadata.csv", dtype=str)
    checks["geo_rows"] = len(geo)
    checks["geo_unique_patients"] = int(geo["patient_id"].nunique())
    checks["geo_blank_fields"] = int(geo[["sample_title", "patient_id", "tissue_origin_geo", "tumor_stage"]].isna().sum().sum())

    cw = pd.read_csv(OUT / "nsclc_patient_crosswalk.csv", dtype=str)
    checks["crosswalk_rows"] = len(cw)
    checks["crosswalk_unique_patients"] = int(cw["patient_id"].nunique())
    checks["crosswalk_unique_samples"] = int(cw["sample_id"].nunique())
    checks["crosswalk_canonical_cells"] = int(cw["canonical_cells"].astype(int).sum())
    checks["crosswalk_raw_cells"] = int(cw["raw_annotation_cells"].astype(int).sum())
    per_patient = cw.groupby("patient_id")["sample_id"].nunique().value_counts().to_dict()
    checks["crosswalk_samples_per_patient"] = {int(k): int(v) for k, v in per_patient.items()}
    checks["crosswalk_sha256"] = sha256(OUT / "nsclc_patient_crosswalk.csv")
    checks["docs_crosswalk_matches_output"] = (
        DOCS_CROSSWALK.exists() and sha256(DOCS_CROSSWALK) == checks["crosswalk_sha256"]
    )

    cs = pd.read_csv(OUT / "cluster_patient_summary.csv")
    checks["cluster_rows"] = len(cs)
    checks["cluster_cells_sum"] = int(cs["cells"].sum())
    checks["strict_patient_flags"] = sorted(cs.loc[cs["patient_concentration_flag"], "cluster"].astype(int).tolist())
    checks["gt60_single_patient"] = sorted(cs.loc[cs["share_gt60_single_patient"], "cluster"].astype(int).tolist())
    checks["c5_origin_flags"] = sorted(cs.loc[cs["c5_origin_gt80_flag"], "cluster"].astype(int).tolist())

    cmp = pd.read_csv(OUT / "consistency_vs_10d90.csv")
    checks["consistent_with_10d90"] = bool(
        cmp[["cells_match", "samples_match", "patients_match", "patients_ge20_match", "top_patient_match"]].all().all()
        and cmp["top_patient_share_delta_pp"].abs().max() <= 0.1
        and cmp["top_origin_share_delta_pp"].abs().max() <= 0.1
    )

    md = pd.read_csv(OUT / "marker_detection_by_cluster.csv")
    checks["marker_rows"] = len(md)
    checks["marker_fraction_in_range"] = bool(md["detection_fraction"].between(0, 1).all())
    checks["marker_denominators_ok"] = bool((md.groupby("cluster")["cluster_cells"].nunique() == 1).all())
    checks["marker_denominator_sum"] = int(md.drop_duplicates("cluster")["cluster_cells"].sum())

    lopo = pd.read_csv(OUT / "patient_sensitivity_lopo.csv")
    checks["lopo_rows"] = len(lopo)
    checks["lopo_flagged_clusters"] = sorted(lopo.loc[lopo["baseline_flag"], "cluster"].unique().astype(int).tolist())

    raw_files = list((OUT / "geo_raw").glob("GSM*.txt"))
    checks["geo_raw_files"] = len(raw_files)

    ok = (
        not checks["missing_required"]
        and checks["geo_rows"] == 58
        and checks["geo_unique_patients"] == 44
        and checks["geo_blank_fields"] == 0
        and checks["crosswalk_rows"] == 58
        and checks["crosswalk_unique_patients"] == 44
        and checks["crosswalk_canonical_cells"] == 208505
        and checks["crosswalk_raw_cells"] == 208506
        and checks["docs_crosswalk_matches_output"]
        and checks["cluster_rows"] == 29
        and checks["cluster_cells_sum"] == 208505
        and checks["consistent_with_10d90"]
        and checks["marker_rows"] == 29 * 27
        and checks["marker_fraction_in_range"]
        and checks["marker_denominator_sum"] == 208505
        and checks["geo_raw_files"] == 58
    )
    checks["all_checks_pass"] = bool(ok)

    manifest = {
        "task": "10D.114",
        "generated_by": "scripts/task_10d_114/verify_outputs.py",
        "checks": checks,
        "files": {f: sha256(OUT / f) for f in REQUIRED if (OUT / f).exists()},
    }
    (OUT / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(checks, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
