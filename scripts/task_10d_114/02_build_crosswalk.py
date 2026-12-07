"""Task 10D.114 step 2: build and validate the 58-sample patient crosswalk.

Inputs
------
- official GEO SOFT metadata fetched by 01_fetch_geo.py
- canonical `nsclc.h5ad` obs (Sample, Sample_Origin) read via h5py (no X load)
- local `GSE131907_Lung_Cancer_cell_annotation.txt.gz` (per-sample counts)
- pre-existing 22-row `data/processed/nsclc_v2/specimen_patient_crosswalk.csv`

The crosswalk is written to `docs/` only if every validation check passes.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import h5py
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "processed" / "experiments" / "NSCLC_task_10d_114"
DOCS = ROOT / "docs"


def decode(values):
    return [v.decode() if isinstance(v, bytes) else v for v in values]


def obs_categories(path: Path, key: str):
    with h5py.File(path, "r") as f:
        g = f["obs"][key]
        return decode(g["categories"][:]), g["codes"][:]


def main() -> int:
    geo = pd.read_csv(OUT / "geo_gsm_metadata.csv", dtype=str)
    geo = geo.sort_values("gsm").reset_index(drop=True)

    cats, codes = obs_categories(ROOT / "data" / "processed" / "nsclc.h5ad", "Sample")
    counts = pd.Series(codes).value_counts().sort_index()
    local_counts = {cats[i]: int(counts.get(i, 0)) for i in range(len(cats))}

    orig_cats, orig_codes = obs_categories(ROOT / "data" / "processed" / "nsclc.h5ad", "Sample_Origin")
    sample_origin: dict[str, set[str]] = {s: set() for s in cats}
    for code, ocode in zip(codes, orig_codes, strict=True):
        sample_origin[cats[code]].add(orig_cats[ocode])

    ann = pd.read_csv(
        ROOT / "data" / "raw" / "GSE131907_Lung_Cancer_cell_annotation.txt.gz",
        sep="\t", usecols=["Sample"],
    )
    ann_counts = ann["Sample"].value_counts().to_dict()

    v2 = pd.read_csv(ROOT / "data" / "processed" / "nsclc_v2" / "specimen_patient_crosswalk.csv", dtype=str)
    v2_map = dict(zip(v2["sample_id"], v2["patient_id"], strict=True))

    rows = []
    for rec in geo.to_dict("records"):
        sample = rec["sample_title"]
        origin = rec["tissue_origin_geo"]
        local_origins = sample_origin.get(sample, set())
        rows.append({
            "sample_id": sample,
            "geo_accession": rec["gsm"],
            "patient_id": rec["patient_id"],
            "tissue_origin": origin,
            "tumor_stage": rec["tumor_stage"],
            "canonical_cells": local_counts.get(sample, 0),
            "raw_annotation_cells": int(ann_counts.get(sample, 0)),
            "local_sample_origin": "|".join(sorted(local_origins)),
            "existing_v2_crosswalk": "yes" if sample in v2_map else "no",
            "existing_v2_patient_id": v2_map.get(sample, ""),
            "patient_id_source": "GEO !Sample_characteristics_ch1 'patient id'",
            "evidence_url": rec["evidence_url"],
            "retrieved_utc": rec["retrieved_utc"],
        })
    cw = pd.DataFrame(rows)

    # ---- validation ----
    checks: dict[str, object] = {}
    checks["n_rows"] = len(cw)
    checks["n_unique_gsm"] = int(cw["geo_accession"].nunique())
    checks["n_unique_samples"] = int(cw["sample_id"].nunique())
    checks["n_unique_patients"] = int(cw["patient_id"].nunique())
    checks["canonical_categories"] = len(cats)
    checks["sample_sets_equal"] = set(cw["sample_id"]) == set(cats)
    checks["missing_from_crosswalk"] = sorted(set(cats) - set(cw["sample_id"]))
    checks["extra_in_crosswalk"] = sorted(set(cw["sample_id"]) - set(cats))
    checks["canonical_cells_total"] = int(cw["canonical_cells"].sum())
    checks["raw_cells_total"] = int(cw["raw_annotation_cells"].sum())
    checks["origin_mismatches"] = cw.loc[cw["tissue_origin"] != cw["local_sample_origin"], "sample_id"].tolist()
    checks["origin_missing_local"] = cw.loc[cw["local_sample_origin"] == "", "sample_id"].tolist()
    checks["v2_rows_compared"] = int((cw["existing_v2_crosswalk"] == "yes").sum())
    checks["v2_patient_mismatches"] = cw.loc[
        (cw["existing_v2_crosswalk"] == "yes") & (cw["patient_id"] != cw["existing_v2_patient_id"]),
        "sample_id",
    ].tolist()
    checks["v2_samples_missing_from_new"] = sorted(set(v2["sample_id"]) - set(cw["sample_id"]))
    per_patient = cw.groupby("patient_id")["sample_id"].nunique()
    checks["patients_with_1_sample"] = int((per_patient == 1).sum())
    checks["patients_with_2_samples"] = int((per_patient == 2).sum())
    checks["patients_with_gt2_samples"] = int((per_patient > 2).sum())
    checks["patient_id_blank"] = int(cw["patient_id"].isna().sum())
    checks["patient_id_pattern_ok"] = bool(cw["patient_id"].str.fullmatch(r"P\d{4}").all())

    hard_fail = [
        checks["n_rows"] != 58,
        checks["n_unique_gsm"] != 58,
        not checks["sample_sets_equal"],
        not checks["patient_id_pattern_ok"],
        checks["patient_id_blank"] != 0,
        bool(checks["origin_mismatches"]),
        bool(checks["origin_missing_local"]),
        bool(checks["v2_patient_mismatches"]),
        checks["raw_cells_total"] != 208506,
        checks["canonical_cells_total"] != 208505,
        checks["n_unique_patients"] != 44,
        checks["patients_with_gt2_samples"] != 0,
    ]
    checks["all_hard_checks_pass"] = not any(hard_fail)

    payload = {"checks": checks, "generated_by": "scripts/task_10d_114/02_build_crosswalk.py"}
    (OUT / "crosswalk_validation.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    cols = ["sample_id", "geo_accession", "patient_id", "tissue_origin", "tumor_stage",
            "canonical_cells", "raw_annotation_cells", "local_sample_origin",
            "existing_v2_crosswalk", "existing_v2_patient_id", "patient_id_source",
            "evidence_url", "retrieved_utc"]
    cw = cw[cols].sort_values(["patient_id", "sample_id"]).reset_index(drop=True)
    out_dir_copy = OUT / "nsclc_patient_crosswalk.csv"
    cw.to_csv(out_dir_copy, index=False, encoding="utf-8")

    sha = hashlib.sha256(out_dir_copy.read_bytes()).hexdigest()
    if checks["all_hard_checks_pass"]:
        target = DOCS / "task_10d_114_nsclc_patient_crosswalk.csv"
        cw.to_csv(target, index=False, encoding="utf-8")
        checks["published_to_docs"] = str(target.relative_to(ROOT))
    else:
        checks["published_to_docs"] = None

    payload["checks"] = checks
    payload["crosswalk_sha256"] = sha
    (OUT / "crosswalk_validation.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0 if checks["all_hard_checks_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
