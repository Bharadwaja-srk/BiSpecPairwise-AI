"""Task 10D.114 step 3: sample- and patient-level cluster composition.

Reads canonical `nsclc.h5ad` obs only (no expression matrix) and the verified
58-row crosswalk. Cluster labels are used as-is and are not modified.

Denominators are explicit: every share is cells-in-cluster / cluster total cells.
"""
from __future__ import annotations

import json
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "processed" / "experiments" / "NSCLC_task_10d_114"
CANONICAL = ROOT / "data" / "processed" / "nsclc.h5ad"
CROSSWALK = ROOT / "docs" / "task_10d_114_nsclc_patient_crosswalk.csv"

# Values transcribed from Task 10D.90 Section 5 (documented GEO-derived map),
# used only to test whether this independent recomputation reproduces them.
T10D90 = {
    0: (38577, 57, 43, 41, "P1013", 8.3, 39.0), 1: (23162, 56, 42, 37, "P1013", 11.9, 40.6),
    2: (19126, 58, 44, 42, "P0031", 9.1, 31.8), 3: (17048, 58, 44, 40, "P1012", 13.0, 28.9),
    4: (14755, 58, 44, 30, "P0034", 12.4, 66.8), 5: (13733, 35, 24, 15, "P0020", 24.2, 86.1),
    6: (10216, 58, 44, 40, "P1012", 13.2, 36.5), 7: (7142, 53, 40, 19, "P3013", 21.1, 62.0),
    8: (6577, 35, 30, 13, "P3004", 18.6, 39.5), 9: (6402, 56, 42, 38, "P0020", 8.7, 38.1),
    10: (5393, 29, 19, 14, "P0030", 19.2, 55.6), 11: (5193, 6, 6, 1, "P3007", 99.9, 99.9),
    12: (4623, 7, 7, 1, "P1028", 99.9, 99.9), 13: (4133, 56, 42, 20, "P0031", 32.7, 41.7),
    14: (3826, 58, 44, 29, "P0031", 11.2, 39.9), 15: (3652, 45, 35, 9, "P1064", 44.9, 87.8),
    16: (3614, 52, 40, 17, "P0019", 17.0, 50.8), 17: (2832, 6, 6, 1, "P3012", 99.6, 99.9),
    18: (2718, 3, 3, 1, "P3003", 99.9, 99.9), 19: (2433, 9, 8, 1, "P0034", 99.3, 99.7),
    20: (2265, 49, 39, 16, "P0019", 25.0, 58.9), 21: (2206, 1, 1, 1, "P3017", 100.0, 100.0),
    22: (1962, 56, 43, 23, "P1013", 26.8, 41.2), 23: (1686, 30, 28, 3, "P1006", 82.3, 80.7),
    24: (1368, 3, 3, 1, "P3013", 99.8, 99.8), 25: (1290, 1, 1, 1, "P1051", 100.0, 100.0),
    26: (960, 29, 22, 11, "P0018", 17.8, 71.2), 27: (890, 49, 35, 16, "P1011", 15.4, 33.1),
    28: (723, 8, 8, 6, "P3016", 54.6, 100.0),
}


def cats_and_codes(f, key):
    g = f["obs"][key]
    cats = [x.decode() if isinstance(x, bytes) else x for x in g["categories"][:]]
    return np.asarray(cats), g["codes"][:]


def main() -> int:
    cw = pd.read_csv(CROSSWALK, dtype={"patient_id": str, "geo_accession": str})
    patient_of = dict(zip(cw["sample_id"], cw["patient_id"], strict=True))

    with h5py.File(CANONICAL, "r") as f:
        samples, s_codes = cats_and_codes(f, "Sample")
        origins, o_codes = cats_and_codes(f, "Sample_Origin")
        clusters, c_codes = cats_and_codes(f, "leiden")
        labels, l_codes = cats_and_codes(f, "Cell_type")
        total = f["obs"]["total_counts"][:]

    df = pd.DataFrame({
        "sample": samples[s_codes],
        "origin": origins[o_codes],
        "cluster": clusters[c_codes].astype(int),
        "author_label": labels[l_codes],
        "total_counts": total,
    })
    df["patient"] = df["sample"].map(patient_of)
    if df["patient"].isna().any():
        raise SystemExit("unmapped samples present")

    cluster_cells = df.groupby("cluster").size()

    # ---- cluster x patient ----
    cp = df.groupby(["cluster", "patient"]).size().rename("cells").reset_index()
    cp["share_of_cluster"] = cp["cells"] / cp["cluster"].map(cluster_cells)
    cp.to_csv(OUT / "cluster_patient_counts.csv", index=False, encoding="utf-8")

    # ---- cluster x sample ----
    cs = df.groupby(["cluster", "sample", "patient", "origin"]).size().rename("cells").reset_index()
    cs["share_of_cluster"] = cs["cells"] / cs["cluster"].map(cluster_cells)
    cs.to_csv(OUT / "cluster_sample_counts.csv", index=False, encoding="utf-8")

    # ---- cluster x origin ----
    co = df.groupby(["cluster", "origin"]).size().unstack(fill_value=0)
    co.to_csv(OUT / "cluster_origin_counts.csv", encoding="utf-8")

    # ---- cluster x author label (same-study, descriptive only) ----
    cl = df.groupby(["cluster", "author_label"]).size().unstack(fill_value=0)
    cl.to_csv(OUT / "cluster_author_label_counts.csv", encoding="utf-8")

    rows = []
    for c in sorted(cluster_cells.index):
        sub = df[df["cluster"] == c]
        n = len(sub)
        pcounts = sub["patient"].value_counts()
        scounts = sub["sample"].value_counts()
        ocounts = sub["origin"].value_counts()
        lcounts = sub["author_label"].value_counts()
        shares = pcounts / n
        top_p = pcounts.index[0]
        top_o = ocounts.index[0]
        rows.append({
            "cluster": c,
            "cells": n,
            "samples": int(sub["sample"].nunique()),
            "patients": int(sub["patient"].nunique()),
            "patients_ge20_cells": int((pcounts >= 20).sum()),
            "patients_ge20_share": round(float((pcounts >= 20).sum()) / sub["patient"].nunique(), 4),
            "top_patient": top_p,
            "top_patient_cells": int(pcounts.iloc[0]),
            "top_patient_share": round(float(shares.iloc[0]), 4),
            "top2_patient_share": round(float(shares.iloc[:2].sum()), 4),
            "effective_patients_hhi": round(float(1.0 / (shares ** 2).sum()), 2),
            "top_sample": scounts.index[0],
            "top_sample_cells": int(scounts.iloc[0]),
            "top_sample_share": round(float(scounts.iloc[0]) / n, 4),
            "top_origin": top_o,
            "top_origin_cells": int(ocounts.iloc[0]),
            "top_origin_share": round(float(ocounts.iloc[0]) / n, 4),
            "origin_categories_present": int(sub["origin"].nunique()),
            "dominant_author_label": lcounts.index[0],
            "dominant_author_label_share": round(float(lcounts.iloc[0]) / n, 4),
        })
    summ = pd.DataFrame(rows).sort_values("cluster").reset_index(drop=True)
    summ["share_gt60_single_patient"] = summ["top_patient_share"] > 0.60
    summ["patient_concentration_flag"] = (
        (summ["top_patient_share"] > 0.60) & (summ["patients_ge20_cells"] < 3)
    )
    summ["c5_origin_gt80_flag"] = summ["top_origin_share"] > 0.80
    summ.to_csv(OUT / "cluster_patient_summary.csv", index=False, encoding="utf-8")

    # ---- reproducibility check against Task 10D.90 Table 5 ----
    checks = []
    for _, r in summ.iterrows():
        exp = T10D90[int(r["cluster"])]
        checks.append({
            "cluster": int(r["cluster"]),
            "cells_match": int(r["cells"]) == exp[0],
            "samples_match": int(r["samples"]) == exp[1],
            "patients_match": int(r["patients"]) == exp[2],
            "patients_ge20_match": int(r["patients_ge20_cells"]) == exp[3],
            "top_patient_match": r["top_patient"] == exp[4],
            "top_patient_share_delta_pp": round(float(r["top_patient_share"]) * 100 - exp[5], 2),
            "top_origin_share_delta_pp": round(float(r["top_origin_share"]) * 100 - exp[6], 2),
        })
    cmp = pd.DataFrame(checks)
    cmp.to_csv(OUT / "consistency_vs_10d90.csv", index=False, encoding="utf-8")

    summary = {
        "n_cells": int(len(df)),
        "n_samples": int(df["sample"].nunique()),
        "n_patients": int(df["patient"].nunique()),
        "n_clusters": int(df["cluster"].nunique()),
        "recomputed_vs_10d90": {
            "cells_all_match": bool(cmp["cells_match"].all()),
            "samples_all_match": bool(cmp["samples_match"].all()),
            "patients_all_match": bool(cmp["patients_match"].all()),
            "patients_ge20_all_match": bool(cmp["patients_ge20_match"].all()),
            "top_patient_all_match": bool(cmp["top_patient_match"].all()),
            "max_abs_top_patient_share_delta_pp": float(cmp["top_patient_share_delta_pp"].abs().max()),
            "max_abs_top_origin_share_delta_pp": float(cmp["top_origin_share_delta_pp"].abs().max()),
        },
        "patient_concentration_flag_clusters": summ.loc[summ["patient_concentration_flag"], "cluster"].tolist(),
        "share_gt60_single_patient_clusters": summ.loc[summ["share_gt60_single_patient"], "cluster"].tolist(),
        "c5_origin_gt80_flag_clusters": summ.loc[summ["c5_origin_gt80_flag"], "cluster"].tolist(),
        "patients_per_sample_count": cw.groupby("patient_id")["sample_id"].nunique().value_counts().to_dict(),
    }
    (OUT / "cluster_composition_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print("\ncluster summary:")
    print(summ[["cluster", "cells", "samples", "patients", "patients_ge20_cells",
                "top_patient", "top_patient_share", "top_origin", "top_origin_share",
                "patient_concentration_flag", "c5_origin_gt80_flag"]].to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
