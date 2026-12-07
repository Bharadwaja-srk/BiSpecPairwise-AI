"""Task 10D.114 step 0: read-only inspection of NSCLC artifacts.

Prints structural metadata only; does not load expression matrices.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import h5py
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]


def decode(values):
    return [v.decode() if isinstance(v, bytes) else v for v in values]


def inspect_h5ad(path: Path) -> None:
    print(f"\n=== {path} ===")
    with h5py.File(path, "r") as f:
        print("top-level keys:", list(f.keys()))
        print("X:", dict(f["X"].attrs))
        if isinstance(f["X"], h5py.Group):
            print("X keys:", list(f["X"].keys()))
            for k in ("shape", "data", "indices", "indptr"):
                if k in f["X"]:
                    print(f"  X/{k}:", f["X"][k].shape, f["X"][k].dtype)
        obs = f["obs"]
        print("obs keys:", list(obs.keys()))
        for key in ("Sample", "Sample_Origin", "leiden", "cluster", "cell_type", "Cell_type"):
            if key not in obs:
                continue
            g = obs[key]
            print(f"obs/{key}: attrs={dict(g.attrs)}")
            if isinstance(g, h5py.Group):  # categorical
                cats = decode(g["categories"][:])
                codes = g["codes"][:]
                print(f"  n_categories={len(cats)} min_code={codes.min()} max_code={codes.max()}")
                print("  categories:", cats[:70])
            else:
                vals = g[:]
                print("  dtype", vals.dtype, "first", vals[:3])
        if "layers" in f:
            print("layers:", list(f["layers"].keys()))
        if "uns" in f:
            print("uns keys:", list(f["uns"].keys()))


def main() -> int:
    for name in ("nsclc.h5ad", "nsclc.stage_filtered.h5ad", "nsclc_raw.h5ad"):
        p = ROOT / "data" / "processed" / name
        if not p.exists():
            print(f"MISSING: {p}")
            continue
        inspect_h5ad(p)

    cw = ROOT / "data" / "processed" / "nsclc_v2" / "specimen_patient_crosswalk.csv"
    print(f"\n=== {cw} ===")
    df = pd.read_csv(cw)
    print("shape:", df.shape)
    print("columns:", list(df.columns))
    print(df.to_string(index=False))

    ann = ROOT / "data" / "raw" / "GSE131907_Lung_Cancer_cell_annotation.txt.gz"
    print(f"\n=== {ann} ===")
    if ann.exists():
        a = pd.read_csv(ann, sep="\t", nrows=5)
        print("columns:", list(a.columns))
        print(a.head().to_string(index=False))
        full = pd.read_csv(ann, sep="\t", usecols=["Index", "Sample", "Sample_Origin"])
        print("rows:", len(full), "unique samples:", full["Sample"].nunique())
        print("origins:", full["Sample_Origin"].value_counts().to_dict())
        print("sample list:", sorted(full["Sample"].unique()))
        counts = full.groupby("Sample", observed=True).size().sort_index()
        print("\nper-sample annotation counts:")
        print(counts.to_string())
        print(json.dumps({"n_rows": len(full), "n_samples": int(full["Sample"].nunique())}))
    else:
        print("MISSING annotation table")
    return 0


if __name__ == "__main__":
    sys.exit(main())
