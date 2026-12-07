"""Task 10D.114 step 6: compact descriptive summaries of the marker feasibility probe.

Produces reviewer-facing tables only; no identity assignment or classification.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "processed" / "experiments" / "NSCLC_task_10d_114"

GROUPS = {
    "epithelial": ["EPCAM", "KRT8", "KRT18", "KRT19"],
    "T": ["CD3D", "CD3E", "CD2", "TRAC", "CD4", "IL7R", "CD8A"],
    "NK_cytotoxic": ["NKG7", "GNLY"],
    "B": ["MS4A1", "CD79A"],
    "plasma": ["MZB1", "JCHAIN"],
    "myeloid": ["LYZ", "CD68", "C1QA"],
    "stromal": ["COL1A1", "DCN"],
    "endothelial": ["PECAM1", "VWF"],
    "mast": ["TPSAB1", "HDC"],
    "proliferation": ["MKI67"],
}


def main() -> int:
    md = pd.read_csv(OUT / "marker_detection_by_cluster.csv")
    pairs = pd.read_csv(OUT / "marker_pair_codetection_by_cluster.csv")
    pc = pd.read_csv(OUT / "marker_patient_detection_counts.csv")

    rows = []
    for c, g in md.groupby("cluster"):
        g = g.sort_values("detection_fraction", ascending=False)
        top = g.head(5)
        rows.append({
            "cluster": int(c),
            "cluster_cells": int(g["cluster_cells"].iloc[0]),
            "n_markers_ge20pct": int((g["detection_fraction"] >= 0.20).sum()),
            "top1": f"{top['marker'].iloc[0]}:{top['detection_fraction'].iloc[0]:.3f}",
            "top2": f"{top['marker'].iloc[1]}:{top['detection_fraction'].iloc[1]:.3f}",
            "top3": f"{top['marker'].iloc[2]}:{top['detection_fraction'].iloc[2]:.3f}",
            "top4": f"{top['marker'].iloc[3]}:{top['detection_fraction'].iloc[3]:.3f}",
            "top5": f"{top['marker'].iloc[4]}:{top['detection_fraction'].iloc[4]:.3f}",
        })
    top_df = pd.DataFrame(rows)
    top_df.to_csv(OUT / "marker_cluster_top5.csv", index=False, encoding="utf-8")

    grows = []
    for c, g in md.groupby("cluster"):
        rec = {"cluster": int(c), "cluster_cells": int(g["cluster_cells"].iloc[0])}
        for name, genes in GROUPS.items():
            sub = g[g["marker"].isin(genes)]
            rec[f"{name}_max_pct"] = round(float(sub["detection_fraction"].max()) * 100, 1)
            rec[f"{name}_n_ge20pct"] = int((sub["detection_fraction"] >= 0.20).sum())
        grows.append(rec)
    gd = pd.DataFrame(grows)
    gd.to_csv(OUT / "marker_group_presence_by_cluster.csv", index=False, encoding="utf-8")

    # patient-level recurrence feasibility: patients with >=20 detected cells per cluster/marker
    pr = []
    for (c, m), g in pc.groupby(["cluster", "marker"]):
        pr.append({
            "cluster": int(c), "marker": m,
            "patients_with_any_detection": int(g["patient_id"].nunique()),
            "patients_with_ge20_detected_cells": int((g["detected_cells"] >= 20).sum()),
            "max_detected_cells_in_one_patient": int(g["detected_cells"].max()),
        })
    # include marker/cluster combinations with zero detection
    clusters = sorted(md["cluster"].unique())
    markers = sorted(md["marker"].unique())
    full = pd.MultiIndex.from_product([clusters, markers], names=["cluster", "marker"]).to_frame(index=False)
    pdf = full.merge(pd.DataFrame(pr), on=["cluster", "marker"], how="left").fillna(0)
    pdf[["patients_with_any_detection", "patients_with_ge20_detected_cells", "max_detected_cells_in_one_patient"]] = \
        pdf[["patients_with_any_detection", "patients_with_ge20_detected_cells", "max_detected_cells_in_one_patient"]].astype(int)
    pdf.to_csv(OUT / "marker_patient_recurrence_feasibility.csv", index=False, encoding="utf-8")

    summary = {
        "markers_with_any_detection": int((md.groupby("marker")["detected_cells"].sum() > 0).sum()),
        "clusters_with_ge1_marker_ge20pct": int((top_df["n_markers_ge20pct"] >= 1).sum()),
        "clusters_with_ge2_markers_ge20pct": int((top_df["n_markers_ge20pct"] >= 2).sum()),
        "max_pair_codetection_fraction_per_cluster": {
            str(int(c)): round(float(g["co_detection_fraction"].max()), 4) for c, g in pairs.groupby("cluster")
        },
    }
    (OUT / "marker_summary_stats.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print("overall marker detection:")
    ov = pd.read_csv(OUT / "marker_detection_overall.csv").sort_values("detection_fraction", ascending=False)
    print(ov.to_string(index=False))
    print("\ncluster top5:")
    print(top_df.to_string(index=False))
    print("\ngroup presence (max percent per cluster):")
    print(gd.to_string(index=False))
    print("\nsummary:", json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
