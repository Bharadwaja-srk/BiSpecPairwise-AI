#!/usr/bin/env python
"""Isolated PDAC 200k-cell downsampling experiment.

STRICT SCOPE:
  - Reads ONLY the PDAC HVG checkpoint.
  - Selects exactly 200,000 cells by proportional per-sample sampling.
  - Writes a separate experimental .h5ad + JSON report.
  - Does NOT run PCA, normalization, scaling, clustering, neighbors,
    feature extraction, model training, or feature-store generation.
  - Does NOT modify any source checkpoint.

Sample identity:
  The PDAC checkpoint's obs["sample"] contains only the 3 processing batches
  (0/1/2). The 27 biological samples are encoded in obs_names as
  "<GSM accession>_<Pxx>_<barcode>", e.g. GSM6204109_P01_AAAC.... This prefix
  matches the 27 GSM/Pxx triplets in GSE205013_RAW.tar exactly.

Promotion note (2026-11-30):
  `data/processed/experiments/pdac_200k.h5ad` is the canonical active PDAC
  checkpoint. `data/processed/pancreatic_f32.stage_hvg.h5ad` is retained only as
  a byte-identical compatibility copy. To keep this experiment reproducible,
  SOURCE_DEFAULT points to the preserved full 282,767-cell backup instead of the
  active output. PCA/clustering remain PENDING on the 200k subset.

Usage (from repository root):
    python scripts/experiments/pdac_downsample_200k.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import anndata as ad
import numpy as np
import pandas as pd
import scipy.sparse as sp

SOURCE_DEFAULT = Path("data/processed/backups/pancreatic_f32.stage_hvg.full_282767_pre_pdac200k.h5ad")
OUTDIR_DEFAULT = Path("data/processed/experiments")
OUT_DEFAULT = OUTDIR_DEFAULT / "pdac_200k.h5ad"
REPORT_DEFAULT = OUTDIR_DEFAULT / "pdac_200k_report.json"
TARGET_CELLS_DEFAULT = 200_000
SEED_DEFAULT = 42

SAMPLE_RE = re.compile(r"^(GSM\d+)_(P\d+)_")


def sha256_file(path: Path, chunk_size: int = 8 * 1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(chunk_size), b""):
            h.update(chunk)
    return h.hexdigest()


def derive_sample_ids(obs_names) -> np.ndarray:
    """Return "<GSM>_<Pxx>" for every cell; fail loudly on unexpected IDs."""
    out = []
    bad = []
    for name in obs_names:
        m = SAMPLE_RE.match(str(name))
        if m:
            out.append(f"{m.group(1)}_{m.group(2)}")
        else:
            bad.append(str(name))
    if bad:
        raise ValueError(
            "Sample identifier could not be reliably derived from obs_names. "
            f"First unexpected IDs: {bad[:5]} (n={len(bad)})"
        )
    return np.asarray(out, dtype=object)


def allocate_proportional(counts: dict[str, int], target: int) -> tuple[dict[str, int], dict[str, float]]:
    """Largest-remainder proportional allocation summing exactly to target."""
    total = sum(counts.values())
    if target > total:
        raise ValueError(f"target {target} exceeds total cells {total}")
    ids = sorted(counts)
    if target < len(ids):
        raise ValueError("target too small to preserve every sample")

    quotas = {sid: counts[sid] * target / total for sid in ids}
    alloc = {sid: int(math.floor(quotas[sid])) for sid in ids}

    # Guarantee at least one cell per sample; target >= n_samples here.
    for sid in ids:
        if alloc[sid] < 1:
            alloc[sid] = 1

    diff = target - sum(alloc.values())

    # Correct any over-allocation caused by the min-1 guard.
    if diff < 0:
        for sid in sorted(ids, key=lambda s: (-alloc[s], s)):
            while diff < 0 and alloc[sid] > 1:
                alloc[sid] -= 1
                diff += 1
            if diff == 0:
                break

    # Distribute remaining cells by largest fractional remainder.
    if diff > 0:
        by_remainder = sorted(
            ids,
            key=lambda s: (-(quotas[s] - math.floor(quotas[s])), s),
        )
        i = 0
        while diff > 0:
            sid = by_remainder[i % len(by_remainder)]
            if alloc[sid] < counts[sid]:
                alloc[sid] += 1
                diff -= 1
            i += 1
            if i > len(ids) * max(1, target):
                raise RuntimeError("proportional allocation failed to converge")

    if sum(alloc.values()) != target:
        raise AssertionError("allocation does not sum to target")
    for sid in ids:
        if not (1 <= alloc[sid] <= counts[sid]):
            raise AssertionError(f"invalid allocation for {sid}: {alloc[sid]} of {counts[sid]}")
    return alloc, quotas


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", type=Path, default=SOURCE_DEFAULT)
    ap.add_argument("--out", type=Path, default=OUT_DEFAULT)
    ap.add_argument("--report", type=Path, default=REPORT_DEFAULT)
    ap.add_argument("--target-cells", type=int, default=TARGET_CELLS_DEFAULT)
    ap.add_argument("--seed", type=int, default=SEED_DEFAULT)
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()

    if not args.source.exists():
        print(f"ERROR: source checkpoint not found: {args.source}", file=sys.stderr)
        return 2
    if args.out.exists() and not args.overwrite:
        print(f"ERROR: output exists (use --overwrite): {args.out}", file=sys.stderr)
        return 3
    if args.report.exists() and not args.overwrite:
        print(f"ERROR: report exists (use --overwrite): {args.report}", file=sys.stderr)
        return 3

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)

    print(f"source: {args.source}")
    source_hash_before = sha256_file(args.source)
    print(f"source sha256: {source_hash_before}")

    print("loading source checkpoint ...")
    adata = ad.read_h5ad(args.source)
    print(f"loaded shape: {adata.shape}")

    # Hard guards: this experiment must only ever touch the expected PDAC matrix.
    if adata.n_obs != 282_767 or adata.n_vars != 2_000:
        raise ValueError(f"unexpected source shape {adata.shape}; expected (282767, 2000)")
    if not sp.isspmatrix_csr(adata.X):
        raise TypeError(f"expected sparse CSR X, got {type(adata.X)!r}")
    if adata.X.dtype != np.float32:
        raise TypeError(f"expected float32 X, got {adata.X.dtype}")

    sample_ids = derive_sample_ids(adata.obs_names)
    sample_counts = Counter(sample_ids.tolist())
    if len(sample_counts) != 27:
        raise ValueError(f"expected 27 samples, found {len(sample_counts)}")
    print(f"samples identified: {len(sample_counts)}")
    for sid in sorted(sample_counts):
        print(f"  {sid}: {sample_counts[sid]}")

    alloc, quotas = allocate_proportional(dict(sample_counts), args.target_cells)
    print(f"target: {args.target_cells} cells, seed={args.seed}")

    # Add an explicit 27-sample column to the EXPERIMENTAL output only.
    adata.obs["sample_id"] = pd.Categorical(sample_ids, categories=sorted(sample_counts))

    rng = np.random.default_rng(args.seed)
    selected_parts: list[np.ndarray] = []
    per_sample: dict[str, dict] = {}
    for sid in sorted(sample_counts):
        idx = np.flatnonzero(sample_ids == sid)
        k = alloc[sid]
        if k > len(idx):
            raise AssertionError(f"{sid}: allocation {k} exceeds cells {len(idx)}")
        if k == len(idx):
            pick = idx.copy()
        else:
            pick = rng.choice(idx, size=k, replace=False)
        pick.sort()
        selected_parts.append(pick)
        per_sample[sid] = {
            "original_cells": int(len(idx)),
            "selected_cells": int(k),
            "allocation_quota": round(float(quotas[sid]), 6),
            "fraction_of_original": round(float(k / len(idx)), 8),
            "fraction_of_target": round(float(k / args.target_cells), 8),
        }

    selected = np.sort(np.concatenate(selected_parts))
    if len(selected) != args.target_cells:
        raise AssertionError(f"selected {len(selected)} cells, expected {args.target_cells}")
    if len(np.unique(selected)) != args.target_cells:
        raise AssertionError("duplicate cells selected")

    print("subsetting AnnData ...")
    out = adata[selected].copy()
    if not sp.isspmatrix_csr(out.X):
        out.X = sp.csr_matrix(out.X)
    out.X = out.X.astype(np.float32, copy=False)

    created_utc = datetime.now(timezone.utc).isoformat()
    out.uns["pdac_downsample_experiment"] = {
        "source_checkpoint": str(args.source),
        "original_cell_count": int(adata.n_obs),
        "selected_cell_count": int(out.n_obs),
        "random_seed": int(args.seed),
        "sample_identifier": "obs_names prefix <GSM>_<Pxx>",
        "selection_method": "proportional per-sample; without replacement",
        "created_utc": created_utc,
    }

    print(f"writing {args.out} ...")
    out.write_h5ad(args.out, compression="gzip")

    # Verify the written file by reloading it.
    print("verifying written checkpoint ...")
    chk = ad.read_h5ad(args.out)
    if chk.n_obs != args.target_cells:
        raise AssertionError(f"written n_obs={chk.n_obs}, expected {args.target_cells}")
    if chk.n_vars != 2_000:
        raise AssertionError(f"written n_vars={chk.n_vars}, expected 2000")
    if list(chk.var_names) != list(adata.var_names):
        raise AssertionError("HVG var_names changed")
    if not sp.isspmatrix_csr(chk.X):
        raise AssertionError(f"written X is not CSR: {type(chk.X)!r}")
    if chk.X.dtype != np.float32:
        raise AssertionError(f"written X dtype={chk.X.dtype}, expected float32")

    chk_counts = Counter(chk.obs["sample_id"].astype(str).tolist())
    if len(chk_counts) != 27:
        raise AssertionError(f"written samples={len(chk_counts)}, expected 27")
    if sum(chk_counts.values()) != args.target_cells:
        raise AssertionError("written sample counts do not sum to target")
    expected_counts = Counter({sid: v["selected_cells"] for sid, v in per_sample.items()})
    if chk_counts != expected_counts:
        raise AssertionError("written per-sample counts differ from plan")

    # Full matrix equality against the source subset.
    expected_x = adata.X[selected]
    actual_x = chk.X
    if expected_x.shape != actual_x.shape:
        raise AssertionError("X shape mismatch")
    if expected_x.nnz != actual_x.nnz:
        raise AssertionError("X nnz mismatch")
    if not np.array_equal(expected_x.indptr, actual_x.indptr):
        raise AssertionError("X indptr mismatch")
    if not np.array_equal(expected_x.indices, actual_x.indices):
        raise AssertionError("X indices mismatch")
    if not np.array_equal(expected_x.data, actual_x.data):
        raise AssertionError("X data mismatch")

    source_hash_after = sha256_file(args.source)
    if source_hash_after != source_hash_before:
        raise AssertionError("SOURCE CHECKPOINT CHANGED during experiment")

    report = {
        "experiment": "pdac_200k_cell_downsample",
        "created_utc": created_utc,
        "source_checkpoint": str(args.source),
        "output_checkpoint": str(args.out),
        "report_path": str(args.report),
        "original_cell_count": int(adata.n_obs),
        "selected_cell_count": int(chk.n_obs),
        "target_cell_count": int(args.target_cells),
        "random_seed": int(args.seed),
        "selection_method": "proportional per-sample downsampling; without replacement; sorted global indices",
        "sample_identifier": {
            "derived_from": "obs_names",
            "pattern": "<GSM accession>_<Pxx>_<barcode>",
            "note": "obs['sample'] is the 3 processing batches (0/1/2), not the 27 biological samples; obs['sample_id'] was added to the experimental output.",
        },
        "n_samples_original": int(len(sample_counts)),
        "n_samples_selected": int(len(chk_counts)),
        "hvgs_preserved": int(chk.n_vars),
        "x_format": "csr_matrix",
        "x_dtype": "float32",
        "source_sha256_before": source_hash_before,
        "source_sha256_after": source_hash_after,
        "source_unchanged": True,
        "sample_counts": per_sample,
        "totals": {
            "original": int(adata.n_obs),
            "selected": int(chk.n_obs),
            "overall_fraction": round(float(chk.n_obs / adata.n_obs), 8),
        },
        "verification": {
            "exactly_target_cells": True,
            "all_27_samples_present": True,
            "no_duplicate_cells": True,
            "hvgs_unchanged": True,
            "csr_float32_preserved": True,
            "x_matches_source_subset": True,
            "source_hash_unchanged": True,
        },
        "warnings": [
            "var-level aggregate statistics (n_cells, mean_counts, etc.) are inherited unchanged from the source checkpoint; they were NOT recomputed for this 200k subset.",
            "obs['sample'] remains the original 3 processing batches; use obs['sample_id'] for the 27 biological samples.",
            "This is an experimental checkpoint only. No PCA, normalization, scaling, clustering, neighbors, feature extraction, model training, or feature-store generation was run.",
        ],
        "excluded_operations": [
            "PCA",
            "normalization",
            "scaling",
            "Leiden clustering",
            "neighbor graph construction",
            "feature extraction",
            "ML model training/modification",
            "feature-store generation/modification",
        ],
    }

    args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print("\nDONE")
    print(f"  original cells : {adata.n_obs}")
    print(f"  selected cells : {chk.n_obs}")
    print(f"  samples        : {len(chk_counts)}")
    print(f"  HVGs           : {chk.n_vars}")
    print(f"  output         : {args.out}")
    print(f"  report         : {args.report}")
    print("  source unchanged (sha256 match)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
