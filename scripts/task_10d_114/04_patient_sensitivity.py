"""Task 10D.114 step 4: leave-one-patient-out and origin-exclusion sensitivity.

Question: do descriptive patient-concentration findings depend on single
patients, and what happens to cluster size when a patient or an entire sample
origin is removed? No cluster labels or classifications are changed.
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


def cats_and_codes(f, key):
    g = f["obs"][key]
    cats = [x.decode() if isinstance(x, bytes) else x for x in g["categories"][:]]
    return np.asarray(cats), g["codes"][:]


def flag(top_share: float, patients_ge20: int) -> bool:
    return bool(top_share > 0.60 and patients_ge20 < 3)


def main() -> int:
    cw = pd.read_csv(CROSSWALK, dtype=str)
    patient_of = dict(zip(cw["sample_id"], cw["patient_id"], strict=True))
    with h5py.File(CANONICAL, "r") as f:
        samples, s_codes = cats_and_codes(f, "Sample")
        origins, o_codes = cats_and_codes(f, "Sample_Origin")
        clusters, c_codes = cats_and_codes(f, "leiden")
    df = pd.DataFrame({
        "sample": samples[s_codes],
        "origin": origins[o_codes],
        "cluster": clusters[c_codes].astype(int),
    })
    df["patient"] = df["sample"].map(patient_of)

    # ---------- leave-one-patient-out ----------
    rows = []
    for c, sub in df.groupby("cluster"):
        n = len(sub)
        pc = sub["patient"].value_counts()
        base_share = pc.iloc[0] / n
        base_flag = flag(base_share, int((pc >= 20).sum()))
        for p in pc.index:
            rem = sub[sub["patient"] != p]
            n_rem = len(rem)
            if n_rem == 0:
                rows.append({
                    "cluster": int(c), "excluded_patient": p, "baseline_cells": n,
                    "baseline_top_patient_share": round(base_share, 4),
                    "baseline_flag": base_flag, "remaining_cells": 0,
                    "remaining_cells_share": 0.0, "remaining_patients": 0,
                    "remaining_patients_ge20": 0, "remaining_top_patient": None,
                    "remaining_top_patient_share": None, "remaining_flag": None,
                    "flag_flipped": True, "is_top_patient": p == pc.index[0],
                })
                continue
            rc = rem["patient"].value_counts()
            r_share = rc.iloc[0] / n_rem
            r_ge20 = int((rc >= 20).sum())
            r_flag = flag(r_share, r_ge20)
            rows.append({
                "cluster": int(c), "excluded_patient": p, "baseline_cells": n,
                "baseline_top_patient_share": round(base_share, 4),
                "baseline_flag": base_flag, "remaining_cells": n_rem,
                "remaining_cells_share": round(n_rem / n, 4), "remaining_patients": int(rem["patient"].nunique()),
                "remaining_patients_ge20": r_ge20, "remaining_top_patient": rc.index[0],
                "remaining_top_patient_share": round(float(r_share), 4),
                "remaining_flag": r_flag, "flag_flipped": bool(r_flag != base_flag),
                "is_top_patient": p == pc.index[0],
            })
    lopo = pd.DataFrame(rows)
    lopo.to_csv(OUT / "patient_sensitivity_lopo.csv", index=False, encoding="utf-8")

    lopo_summary = []
    for c, g in lopo.groupby("cluster"):
        flips = g[(g["flag_flipped"]) & (g["remaining_cells"] > 0)]
        top = g[g["is_top_patient"]].iloc[0]
        lopo_summary.append({
            "cluster": int(c),
            "baseline_flag": bool(g["baseline_flag"].iloc[0]),
            "baseline_top_patient_share": float(g["baseline_top_patient_share"].iloc[0]),
            "patients_tested": int(len(g)),
            "n_exclusions_flipping_flag": int(len(flips)),
            "flip_patients": ";".join(flips["excluded_patient"].tolist()),
            "n_exclusions_leaving_zero_cells": int((g["remaining_cells"] == 0).sum()),
            "exclude_top_remaining_cells": int(top["remaining_cells"]),
            "exclude_top_remaining_cells_share": float(top["remaining_cells_share"]),
            "exclude_top_remaining_top_share": top["remaining_top_patient_share"],
            "exclude_top_remaining_flag": top["remaining_flag"],
        })
    ls = pd.DataFrame(lopo_summary)
    ls.to_csv(OUT / "patient_sensitivity_summary.csv", index=False, encoding="utf-8")

    # ---------- origin exclusion ----------
    orows = []
    for origin in sorted(df["origin"].unique()):
        keep = df[df["origin"] != origin]
        for c in sorted(df["cluster"].unique()):
            base = df[df["cluster"] == c]
            sub = keep[keep["cluster"] == c]
            n0, n = len(base), len(sub)
            if n == 0:
                orows.append({
                    "excluded_origin": origin, "cluster": c, "baseline_cells": n0,
                    "remaining_cells": 0, "remaining_share": 0.0,
                    "remaining_patients": 0, "remaining_patients_ge20": 0,
                    "remaining_top_patient_share": None, "remaining_flag": None,
                    "baseline_flag": flag(base["patient"].value_counts().iloc[0] / n0,
                                          int((base["patient"].value_counts() >= 20).sum())),
                })
                continue
            pc = sub["patient"].value_counts()
            share = pc.iloc[0] / n
            ge20 = int((pc >= 20).sum())
            orows.append({
                "excluded_origin": origin, "cluster": c, "baseline_cells": n0,
                "remaining_cells": n, "remaining_share": round(n / n0, 4),
                "remaining_patients": int(sub["patient"].nunique()),
                "remaining_patients_ge20": ge20,
                "remaining_top_patient_share": round(float(share), 4),
                "remaining_flag": flag(share, ge20),
                "baseline_flag": flag(base["patient"].value_counts().iloc[0] / n0,
                                      int((base["patient"].value_counts() >= 20).sum())),
            })
    ox = pd.DataFrame(orows)
    ox.to_csv(OUT / "origin_exclusion_sensitivity.csv", index=False, encoding="utf-8")

    origin_summary = []
    for origin, g in ox.groupby("excluded_origin"):
        g10 = g[g["baseline_flag"]]
        origin_summary.append({
            "excluded_origin": origin,
            "clusters_flagged_at_baseline": int(len(g10)),
            "flagged_clusters_losing_gt50pct_cells": int((g10["remaining_share"] < 0.5).sum()),
            "flagged_clusters_remaining_lt200_cells": int(((g10["remaining_cells"] > 0) & (g10["remaining_cells"] < 200)).sum()),
            "flagged_clusters_remaining_zero_cells": int((g10["remaining_cells"] == 0).sum()),
            "flagged_clusters_still_flagged": int((g10["remaining_flag"] == True).sum()),  # noqa: E712
        })
    os_df = pd.DataFrame(origin_summary)
    os_df.to_csv(OUT / "origin_exclusion_summary.csv", index=False, encoding="utf-8")

    summary = {
        "baseline_flagged_clusters": sorted(ls.loc[ls["baseline_flag"], "cluster"].tolist()),
        "lopo": {
            "clusters_with_any_defined_flag_flip": sorted(ls.loc[ls["n_exclusions_flipping_flag"] > 0, "cluster"].tolist()),
            "max_defined_flips_for_any_cluster": int(ls["n_exclusions_flipping_flag"].max()),
            "clusters_collapsing_to_zero_cells_if_top_patient_removed": sorted(
                ls.loc[ls["exclude_top_remaining_cells"] == 0, "cluster"].tolist()
            ),
            "flip_rows_excluding_top_patient": lopo.loc[
                (lopo["flag_flipped"]) & (lopo["remaining_cells"] > 0) & (lopo["is_top_patient"]), "cluster"
            ].astype(int).tolist(),
            "flip_rows_not_top_patient": lopo.loc[
                (lopo["flag_flipped"]) & (lopo["remaining_cells"] > 0) & (~lopo["is_top_patient"]),
                ["cluster", "excluded_patient", "remaining_patients_ge20", "remaining_top_patient_share"],
            ].to_dict(orient="records"),
        },
        "origin_exclusion": os_df.to_dict(orient="records"),
    }
    (OUT / "patient_sensitivity_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print("\nLOPO summary (flagged clusters):")
    print(ls[ls["baseline_flag"]].to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
