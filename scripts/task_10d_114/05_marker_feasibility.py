"""Task 10D.114 step 5: UMI-based marker detection feasibility probe.

This is NOT a re-run of the defective 52/123-token panel and NOT formal C1-C3
screening. It streams a task-defined set of 27 standard lineage markers from the
existing full-gene filtered UMI matrix to test whether block-wise detection and
same-cell co-detection are technically feasible on this machine.

No cluster labels, classifications, or decisions are changed.
"""
from __future__ import annotations

import json
import time
import tracemalloc
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "processed" / "experiments" / "NSCLC_task_10d_114"
FILTERED = ROOT / "data" / "processed" / "nsclc.stage_filtered.h5ad"
CANONICAL = ROOT / "data" / "processed" / "nsclc.h5ad"
CROSSWALK = ROOT / "docs" / "task_10d_114_nsclc_patient_crosswalk.csv"

MARKERS = [
    # epithelial
    "EPCAM", "KRT8", "KRT18", "KRT19",
    # T
    "CD3D", "CD3E", "CD2", "TRAC", "CD4", "IL7R", "CD8A",
    # NK / cytotoxic
    "NKG7", "GNLY",
    # B / plasma
    "MS4A1", "CD79A", "MZB1", "JCHAIN",
    # myeloid
    "LYZ", "CD68", "C1QA",
    # stromal / endothelial
    "COL1A1", "DCN", "PECAM1", "VWF",
    # mast
    "TPSAB1", "HDC",
    # proliferation
    "MKI67",
]

PAIRS = [
    ("CD3D", "CD3E"), ("CD3D", "TRAC"), ("CD3E", "CD2"), ("CD8A", "NKG7"),
    ("NKG7", "GNLY"), ("MS4A1", "CD79A"), ("MZB1", "JCHAIN"), ("LYZ", "CD68"),
    ("CD68", "C1QA"), ("COL1A1", "DCN"), ("PECAM1", "VWF"), ("EPCAM", "KRT8"),
    ("TPSAB1", "HDC"), ("CD4", "IL7R"), ("KRT8", "KRT18"),
]

BLOCK = 5000


def cats_and_codes(f, key):
    g = f["obs"][key]
    cats = [x.decode() if isinstance(x, bytes) else x for x in g["categories"][:]]
    return np.asarray(cats), g["codes"][:]


def strings(f, key):
    g = f["obs"][key]
    if isinstance(g, h5py.Group):
        cats, codes = cats_and_codes(f, key)
        return cats[codes]
    d = g[:]
    return np.array([x.decode() if isinstance(x, bytes) else x for x in d])


def main() -> int:
    cw = pd.read_csv(CROSSWALK, dtype=str)
    patient_of = dict(zip(cw["sample_id"], cw["patient_id"], strict=True))
    patients = sorted(cw["patient_id"].unique())
    p_index = {p: i for i, p in enumerate(patients)}

    with h5py.File(CANONICAL, "r") as f:
        canon_scats, canon_s = cats_and_codes(f, "Sample")
        _, canon_c = cats_and_codes(f, "leiden")
        canon_bc = strings(f, "Barcode")
        canon_tc = f["obs"]["total_counts"][:]

    with h5py.File(FILTERED, "r") as f:
        var = [x.decode() if isinstance(x, bytes) else x for x in f["var"]["_index"][:]]
        _, filt_s = cats_and_codes(f, "Sample")
        filt_bc = strings(f, "Barcode")
        filt_tc = f["obs"]["total_counts"][:]
        indptr = f["X"]["indptr"][:]
        shape = tuple(f["X"].attrs["shape"])
    gene_index = {g: i for i, g in enumerate(var)}
    missing = [g for g in MARKERS if g not in gene_index]
    if missing:
        raise SystemExit(f"markers absent from filtered matrix: {missing}")

    checks = {
        "filtered_shape": [int(x) for x in shape],
        "n_genes": len(var),
        "barcodes_identical": bool(np.array_equal(canon_bc, filt_bc)),
        "sample_codes_identical": bool(np.array_equal(canon_s, filt_s)),
        "total_counts_identical": bool(np.array_equal(canon_tc, filt_tc)),
        "markers_requested": len(MARKERS),
        "markers_present": len(MARKERS) - len(missing),
        "missing_markers": missing,
    }
    if not (checks["barcodes_identical"] and checks["sample_codes_identical"] and checks["total_counts_identical"]):
        raise SystemExit(f"filtered matrix is not aligned with canonical obs: {checks}")

    n_cells = shape[0]
    n_clusters = int(canon_c.max()) + 1
    n_markers = len(MARKERS)
    n_patients = len(patients)
    row_cluster = canon_c.astype(np.int32)
    row_patient = np.array([p_index[patient_of[s]] for s in canon_scats[canon_s]], dtype=np.int16)
    del canon_bc, filt_bc

    marker_col = np.full(len(var), -1, dtype=np.int16)
    for slot, g in enumerate(MARKERS):
        marker_col[gene_index[g]] = slot
    pair_ids = [(MARKERS.index(a), MARKERS.index(b)) for a, b in PAIRS]

    det = np.zeros(n_clusters * n_markers, dtype=np.int64)
    det_patient = np.zeros(n_clusters * n_patients * n_markers, dtype=np.int64)
    pair_counts = np.zeros((n_clusters, len(PAIRS)), dtype=np.int64)
    cluster_cells = np.bincount(row_cluster, minlength=n_clusters).astype(np.int64)

    tracemalloc.start()
    t0 = time.time()
    blocks = 0
    with h5py.File(FILTERED, "r") as f:
        idx_ds = f["X"]["indices"]
        for r0 in range(0, n_cells, BLOCK):
            r1 = min(r0 + BLOCK, n_cells)
            start, end = int(indptr[r0]), int(indptr[r1])
            idx = idx_ds[start:end]
            lengths = np.diff(indptr[r0:r1 + 1])
            rows = np.repeat(np.arange(r1 - r0, dtype=np.int32), lengths)
            m = marker_col[idx]
            keep = m >= 0
            rows_k = rows[keep]
            m_k = m[keep]
            if len(rows_k):
                cl = row_cluster[r0:r1][rows_k].astype(np.int64)
                key = cl * n_markers + m_k
                det += np.bincount(key, minlength=n_clusters * n_markers)
                pat = row_patient[r0:r1][rows_k].astype(np.int64)
                keyp = (cl * n_patients + pat) * n_markers + m_k
                det_patient += np.bincount(keyp, minlength=n_clusters * n_patients * n_markers)
                presence = np.zeros((r1 - r0, n_markers), dtype=bool)
                presence[rows_k, m_k] = True
                cl_block = row_cluster[r0:r1]
                for j, (a, b) in enumerate(pair_ids):
                    both = presence[:, a] & presence[:, b]
                    if both.any():
                        pair_counts[:, j] += np.bincount(cl_block[both], minlength=n_clusters)
            blocks += 1
            if blocks % 10 == 0:
                print(f"  block {blocks} rows={r1}/{n_cells}")
    elapsed = time.time() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    # ---- outputs ----
    d = det.reshape(n_clusters, n_markers)
    long_rows = []
    for c in range(n_clusters):
        for j, g in enumerate(MARKERS):
            long_rows.append({
                "cluster": c, "marker": g, "detected_cells": int(d[c, j]),
                "cluster_cells": int(cluster_cells[c]),
                "detection_fraction": round(float(d[c, j]) / int(cluster_cells[c]), 4),
            })
    md = pd.DataFrame(long_rows)
    md.to_csv(OUT / "marker_detection_by_cluster.csv", index=False, encoding="utf-8")

    overall = pd.DataFrame({
        "marker": MARKERS,
        "detected_cells": d.sum(axis=0),
        "total_cells": n_cells,
    })
    overall["detection_fraction"] = (overall["detected_cells"] / n_cells).round(4)
    overall.to_csv(OUT / "marker_detection_overall.csv", index=False, encoding="utf-8")

    pair_rows = []
    for c in range(n_clusters):
        for j, (a, b) in enumerate(PAIRS):
            pair_rows.append({
                "cluster": c, "marker_a": a, "marker_b": b,
                "cells_with_both": int(pair_counts[c, j]),
                "cluster_cells": int(cluster_cells[c]),
                "co_detection_fraction": round(float(pair_counts[c, j]) / int(cluster_cells[c]), 4),
            })
    pd.DataFrame(pair_rows).to_csv(OUT / "marker_pair_codetection_by_cluster.csv", index=False, encoding="utf-8")

    dp = det_patient.reshape(n_clusters, n_patients, n_markers)
    pr = []
    for c in range(n_clusters):
        for pi in range(n_patients):
            for j, g in enumerate(MARKERS):
                v = int(dp[c, pi, j])
                if v:
                    pr.append({"cluster": c, "patient_id": patients[pi], "marker": g,
                               "detected_cells": v})
    pd.DataFrame(pr).to_csv(OUT / "marker_patient_detection_counts.csv", index=False, encoding="utf-8")

    top = {}
    for c in range(n_clusters):
        order = np.argsort(d[c])[::-1][:3]
        top[str(c)] = [{"marker": MARKERS[j], "detection_fraction": round(float(d[c, j]) / int(cluster_cells[c]), 4)}
                       for j in order]

    summary = {
        "checks": checks,
        "runtime_seconds": round(elapsed, 1),
        "blocks": blocks,
        "block_rows": BLOCK,
        "peak_tracemalloc_mib": round(peak / 1024 / 1024, 1),
        "markers": MARKERS,
        "pairs": PAIRS,
        "total_cells": int(n_cells),
        "n_clusters": int(n_clusters),
        "top3_detected_markers_per_cluster_descriptive_only": top,
        "note": ("Descriptive UMI detection and same-cell co-detection feasibility only. "
                 "Not C1-C3 screening, not an approved panel, not cell-identity assignment."),
    }
    (OUT / "marker_feasibility_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("checks", "runtime_seconds", "blocks", "peak_tracemalloc_mib")}, indent=2))
    print("wrote marker_detection_by_cluster.csv, marker_detection_overall.csv, "
          "marker_pair_codetection_by_cluster.csv, marker_patient_detection_counts.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
