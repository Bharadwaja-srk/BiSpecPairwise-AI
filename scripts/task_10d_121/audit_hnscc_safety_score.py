"""Read-only reproducible audit of the HNSCC safety_score blocker (Task 10D.121).

Inspects the canonical 11-feature contract, HNSCC feature store, GSE164690 GEO
fraction manifest, optional backed HNSCC Leiden H5AD counts, runtime provenance
validators, and cited external datasets without modifying any repository data
or imputing missing values.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from feature_engineering.biological_features.safety import (  # noqa: E402
    calculate_safety_score,
)
from feature_engineering.feature_schema import (  # noqa: E402
    FEATURE_ORDER,
    FEATURE_SCHEMA,
)
from feature_engineering.provenance import (  # noqa: E402
    population_annotation_status,
    validate_normal_reference_configuration,
)
from ml.data.feature_contract import (  # noqa: E402
    load_feature_store,
    sha256_file,
)


HNSCC_BIO_STATUS = (
    "PARTIALLY BIOLOGICALLY SUPPORTED — broad-lineage marker support only; "
    "HUMAN SCIENTIFIC REVIEW PENDING (Task 10D.87 / Task 10D.109)"
)

TARGET_CHECK_LIST = (
    "CD274",
    "CTLA4",
    "EGFR",
    "ERBB2",
    "ERBB3",
    "LAG3",
    "LGR5",
    "MET",
    "PDCD1",
    "TIGIT",
    "TNFRSF9",
    "VEGFA",
)

EXTERNAL_DATASETS = (
    {
        "candidate_id": "EXT-GSE103322",
        "accession": "GSE103322",
        "citation": "Puram et al., Cell 2017",
        "platform": "Smart-seq2 (Illumina NextSeq 500)",
        "cohort_scope": "~5,902 cells from 18 oral cavity SCC patients (primary tumors and matched lymph-node metastases)",
        "normal_tissue_status": "No dedicated healthy or paired-adjacent normal oral mucosa biopsies; contains intratumoral non-malignant stromal/immune cells separated via CNV/WES",
        "locally_present": False,
        "eligibility": "UNSUITABLE_NO_NORMAL_BIOPSY_AND_PLATFORM_MISMATCH",
        "suitable_for_hnscc_safety_score": False,
        "blocking_reasons": [
            "Not present locally in repository (0 matrix/annotation files; citations only)",
            "No paired-adjacent or healthy normal head-and-neck mucosal tissue samples",
            "Platform/scale mismatch: Smart-seq2 full-length (~5.9k cells) vs GSE164690 10x Chromium UMI counts (~143.4k cells)",
            "Subsite/etiology mismatch: oral cavity SCC only vs mixed HPV+/HPV- multisite cohort in GSE164690",
        ],
    },
    {
        "candidate_id": "EXT-GSE172577",
        "accession": "GSE172577",
        "citation": "Peng et al., Oral Oncology 2021",
        "platform": "10x Genomics scRNA-seq",
        "cohort_scope": "6 primary oral squamous cell carcinoma (OSCC) tumor samples (GSM5258385-GSM5258390; SYSMH1-SYSMH6)",
        "normal_tissue_status": "Tumor biopsies only; 0 adjacent or healthy normal head-and-neck tissue samples",
        "locally_present": False,
        "eligibility": "UNSUITABLE_TUMOR_ONLY_NO_NORMAL_TISSUE",
        "suitable_for_hnscc_safety_score": False,
        "blocking_reasons": [
            "Not present locally in repository (0 matrix/annotation files; citations only)",
            "Tumor-only cohort: contains 0 normal tissue comparators",
            "Restricted to 6 primary OSCC patients without HPV+ non-oral subsites",
        ],
    },
    {
        "candidate_id": "EXT-GSE181919",
        "accession": "GSE181919",
        "citation": "Choi et al., Nature Communications 2023",
        "platform": "10x Chromium scRNA-seq",
        "cohort_scope": "37 tissue specimens across progression: 9 non-tumoral surrounding normal (NL), 4 leukoplakia (LP), 20 primary cancer (CA), 4 lymph node (LN)",
        "normal_tissue_status": "Includes 9 external non-tumoral surrounding normal mucosa (NL) specimens (unpaired to GSE164690 patients)",
        "locally_present": False,
        "eligibility": "CANDIDATE_REQUIRES_ACQUISITION_HARMONIZATION_AND_APPROVAL",
        "suitable_for_hnscc_safety_score": False,
        "blocking_reasons": [
            "Not yet acquired, verified by SHA-256, or QC-audited locally",
            "External cohort unpaired to GSE164690 patients: cross-study batch, depth, and normalization differences confound direct (expr_tumor - expr_normal) subtraction",
            "Requires anatomical subsite / HPV-status stratification review (oral mucosa vs oropharyngeal/tonsil baseline) and scientific/feature-owner sign-off",
        ],
    },
)

ALTERNATIVE_DEFINITIONS = (
    {
        "alternative_id": "ALT-ZERO-IMPUTE",
        "name": "Zero or neutral constant imputation (safety_score = 0.0)",
        "preserves_11_feature_contract": False,
        "scientifically_defensible": False,
        "requires_schema_version_bump": False,
        "status": "FORBIDDEN",
        "rationale": (
            "Violates Task 10D.104, feature_schema.py, and ml/data/pairwise.py: 0.0 specifically means dx + dy == 0 "
            "or one zero tumor-vs-normal delta; imputing 0.0 manufactures equal tumor/normal expression."
        ),
    },
    {
        "alternative_id": "ALT-PBL-AS-NORMAL",
        "name": "Use GSE164690 PBL (37,782 cells) as expr_normal proxy",
        "preserves_11_feature_contract": False,
        "scientifically_defensible": False,
        "requires_schema_version_bump": False,
        "status": "FORBIDDEN",
        "rationale": (
            "PBL is circulating peripheral blood leukocytes, not normal epithelial/mucosal/stromal head-and-neck tissue; "
            "explicitly blocked by validate_normal_reference_configuration and distorted across epithelial vs immune targets."
        ),
    },
    {
        "alternative_id": "ALT-CD45-COMPARTMENT-CONTRAST",
        "name": "Internal tumor-compartment contrast (e.g., CD45- vs CD45+ or epithelial cluster vs PBL) under safety_score",
        "preserves_11_feature_contract": False,
        "scientifically_defensible": False,
        "requires_schema_version_bump": True,
        "status": "UNAPPROVED_SEMANTIC_DRIFT",
        "rationale": (
            "Does not measure off-tumor healthy tissue toxicity risk; CD45- contains mixed CAF/endothelial/malignant/immune cells "
            "(no CNV malignancy labels) and CD45+ is tumor-infiltrating immune microenvironment. Reusing slot FEATURE_ORDER[5] "
            "would corrupt joint training against NSCLC/HCC tissue-normal safety_score."
        ),
    },
    {
        "alternative_id": "ALT-CROSS-STUDY-NORMAL-MUCOSA",
        "name": "Harmonized external normal mucosa reference (e.g., GSE181919 NL) inside canonical safety.py formula",
        "preserves_11_feature_contract": True,
        "scientifically_defensible": None,
        "requires_schema_version_bump": False,
        "status": "CONDITIONALLY_VIABLE_PENDING_DATA_AND_APPROVAL",
        "rationale": (
            "Preserves feature-schema/1.0 formula dx*dy/(dx+dy) only if external normal head-and-neck tissue passes local acquisition, "
            "log1p(CP10k) re-normalization of GSE164690 counts, batch/subsite matching, patient-level aggregation, and formal owner sign-off."
        ),
    },
    {
        "alternative_id": "ALT-SCHEMA-V2-OMIT-OR-SPLIT",
        "name": "Versioned feature-schema/2.0 without cross-tissue safety_score or separate indication-scoped model",
        "preserves_11_feature_contract": False,
        "scientifically_defensible": None,
        "requires_schema_version_bump": True,
        "status": "REQUIRES_OWNER_AND_CONTRACT_REDESIGN",
        "rationale": (
            "Incompatible with current 11-feature serving/training contract (ml/service/app.py, feature_schema.py); "
            "if HNSCC has no approved normal tissue, a distinct schema v2 feature definition and feature-owner/ML-owner approval are mandatory."
        ),
    },
)


def _rel_path(path: Path) -> str:
    return path.relative_to(REPO_ROOT).as_posix() if path.is_relative_to(REPO_ROOT) else path.as_posix()


def _is_finite_number(val: Any) -> bool:
    if val is None or isinstance(val, bool):
        return False
    try:
        num = float(val)
    except (TypeError, ValueError):
        return False
    return math.isfinite(num)


def _load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _audit_feature_contract_and_store(store_path: Path) -> dict[str, Any]:
    raw_store = _load_json(store_path)
    safety_entry = next(item for item in FEATURE_SCHEMA if item["name"] == "safety_score")

    calc_missing = calculate_safety_score(1.2, float("nan"), 0.8, float("nan"))
    calc_zero_sum = calculate_safety_score(1.5, 1.0, 0.5, 1.0)
    calc_typical = calculate_safety_score(1.5, 0.5, 2.0, 0.5)

    pbl_guard_blocked = False
    pbl_guard_error = ""
    try:
        validate_normal_reference_configuration(
            normal_selector="sample:PBL",
            tumor_selector="sample:CD45-",
            reference_type="adjacent_tissue",
            source="GSE164690 manifest",
        )
    except ValueError as exc:
        pbl_guard_blocked = True
        pbl_guard_error = str(exc)

    pop_status = population_annotation_status("HNSCC", "leiden")

    snapshot = load_feature_store(
        store_path,
        indication="HNSCC",
        biological_validation_status=HNSCC_BIO_STATUS,
    )

    row_audits: list[dict[str, Any]] = []
    unique_targets: set[str] = set()
    safety_nan_count = 0
    safety_finite_count = 0
    other_10_all_finite_count = 0

    for idx, row in enumerate(raw_store.get("rows", []), start=1):
        t1 = str(row.get("target1", "")).strip().upper()
        t2 = str(row.get("target2", "")).strip().upper()
        unique_targets.update([t1, t2])
        feats = row.get("features") or {}
        prov = row.get("provenance") or {}
        safety_val = feats.get("safety_score")
        safety_finite = _is_finite_number(safety_val)
        if safety_finite:
            safety_finite_count += 1
        else:
            safety_nan_count += 1
        other_names = [f for f in FEATURE_ORDER if f != "safety_score"]
        other_finite = all(_is_finite_number(feats.get(f)) for f in other_names)
        if other_finite:
            other_10_all_finite_count += 1
        row_audits.append(
            {
                "row_index": idx,
                "target1": t1,
                "target2": t2,
                "pair_id": f"{min(t1, t2)}__{max(t1, t2)}",
                "feature_status": row.get("feature_status"),
                "missing_features": list(row.get("missing_features") or []),
                "safety_score_is_finite": safety_finite,
                "safety_score_raw": None if not safety_finite else float(safety_val),
                "other_10_features_finite": other_finite,
                "provenance_dataset": prov.get("dataset"),
                "provenance_matrix": prov.get("matrix"),
                "provenance_population_column": prov.get("population_column"),
                "provenance_selected_populations": [
                    str(x)
                    for x in (prov.get("populations") or prov.get("selected_populations") or [])
                ],
                "provenance_stored_cell_count": (
                    prov.get("cells_used") if prov.get("cells_used") is not None else prov.get("cell_count")
                ),
                "provenance_normal_split": prov.get("normal_split"),
                "provenance_has_filter_applied": "filter_applied" in prov,
                "provenance_has_normalization": any(
                    k in prov for k in ("normalization", "expression_scale")
                ),
            }
        )

    return {
        "schema_source": "feature_engineering/feature_schema.py",
        "feature_order": list(FEATURE_ORDER),
        "feature_count": len(FEATURE_ORDER),
        "safety_score_index": FEATURE_ORDER.index("safety_score"),
        "safety_score_schema": safety_entry,
        "formula_verification": {
            "missing_reference_status": calc_missing.status,
            "missing_reference_is_nan": math.isnan(calc_missing.value),
            "zero_sum_value": calc_zero_sum.value,
            "zero_sum_status": calc_zero_sum.status,
            "positive_example_value": calc_typical.value,
            "positive_example_status": calc_typical.status,
        },
        "runtime_guards": {
            "pbl_rejected_by_validate_normal_reference_configuration": pbl_guard_blocked,
            "pbl_rejection_message": pbl_guard_error,
            "population_annotation_status_hnscc_leiden": pop_status,
        },
        "store_metadata": {
            "path": _rel_path(store_path),
            "sha256": sha256_file(store_path),
            "version": raw_store.get("version"),
            "created": raw_store.get("created"),
            "tumor": raw_store.get("tumor"),
            "dataset": raw_store.get("dataset"),
            "feature_order_matches_canonical": raw_store.get("feature_order") == FEATURE_ORDER,
            "row_count": len(row_audits),
            "unique_targets": sorted(unique_targets),
            "unique_target_count": len(unique_targets),
            "complete_rows": len(snapshot.complete_pairs),
            "incomplete_rows": len(snapshot.incomplete_pairs),
            "safety_score_nan_count": safety_nan_count,
            "safety_score_finite_count": safety_finite_count,
            "other_10_features_finite_row_count": other_10_all_finite_count,
            "training_ready": snapshot.training_ready,
            "provenance_issues": list(snapshot.provenance_issues),
        },
        "rows": row_audits,
    }


def _audit_manifest(manifest_path: Path) -> tuple[dict[str, Any], dict[str, dict[str, str]]]:
    df = pd.read_csv(manifest_path)
    geo_col = "geo_accession" if "geo_accession" in df.columns else "gsm_id"
    case_col = "case_id" if "case_id" in df.columns else "hn_case"
    sample_lookup: dict[str, dict[str, str]] = {}
    for rec in df.to_dict(orient="records"):
        geo_id = str(rec[geo_col]).strip()
        case_id = str(rec[case_col]).strip()
        entry = {
            "hn_case": case_id,
            "fraction": str(rec["fraction"]).strip(),
            "geo_accession": geo_id,
        }
        sample_lookup[geo_id] = entry
        sample_lookup[f"{geo_id}_{case_id}"] = entry
    frac_counts = {str(k): int(v) for k, v in df["fraction"].value_counts().items()}
    cases_all = sorted(df[case_col].astype(str).unique())
    cd45_minus_cases = set(df.loc[df["fraction"] == "CD45-", case_col].astype(str))
    missing_cd45_minus_cases = sorted(set(cases_all) - cd45_minus_cases)
    normal_keywords = [
        str(val)
        for val in df["fraction"].astype(str).unique()
        if "normal" in str(val).lower() or "adj" in str(val).lower()
    ]
    return {
        "path": _rel_path(manifest_path),
        "sha256": sha256_file(manifest_path),
        "gsm_library_count": int(len(df)),
        "hn_case_count": int(len(cases_all)),
        "fraction_library_counts": frac_counts,
        "cases_missing_cd45_minus": missing_cd45_minus_cases,
        "normal_tissue_library_count": len(normal_keywords),
    }, sample_lookup


def _audit_h5ad_and_rows(
    h5ad_path: Path,
    sample_lookup: dict[str, dict[str, str]],
    row_audits: list[dict[str, Any]],
) -> dict[str, Any]:
    import anndata as ad

    adata = ad.read_h5ad(h5ad_path, backed="r")
    obs = adata.obs.copy()
    samples = obs["sample"].astype(str)
    leiden = obs["leiden"].astype(str)

    def _lookup(sample_id: str) -> dict[str, str]:
        if sample_id in sample_lookup:
            return sample_lookup[sample_id]
        prefix = sample_id.split("_", 1)[0]
        return sample_lookup.get(prefix, {})

    mapped_frac = samples.map(lambda s: _lookup(s).get("fraction", "UNMATCHED"))
    mapped_case = samples.map(lambda s: _lookup(s).get("hn_case", "UNMATCHED"))

    obs["fraction"] = mapped_frac.values
    obs["hn_case"] = mapped_case.values

    frac_cell_counts = {str(k): int(v) for k, v in obs["fraction"].value_counts().items()}
    unmatched_cells = frac_cell_counts.get("UNMATCHED", 0)

    # Check whether X values in a small non-empty slice are integer counts.
    slice_x = adata.X[:100, :]
    if hasattr(slice_x, "toarray"):
        slice_arr = slice_x.toarray()
    else:
        slice_arr = np.asarray(slice_x)
    nonzero = slice_arr[slice_arr != 0]
    sample_slice_is_integer = bool(nonzero.size > 0 and np.all(np.equal(np.mod(nonzero, 1), 0)))
    sample_slice_max = float(nonzero.max()) if nonzero.size else 0.0

    row_fraction_details: list[dict[str, Any]] = []
    rows_with_pbl_contamination = 0
    for row in row_audits:
        sel = [str(x) for x in row["provenance_selected_populations"]]
        mask = leiden.isin(sel)
        sub = obs.loc[mask]
        sub_frac = {str(k): int(v) for k, v in sub["fraction"].value_counts().items()}
        pbl_n = sub_frac.get("PBL", 0)
        matched_n = int(len(sub))
        if pbl_n > 0:
            rows_with_pbl_contamination += 1
        row_fraction_details.append(
            {
                "row_index": row["row_index"],
                "pair_id": row["pair_id"],
                "selected_clusters": sel,
                "stored_cell_count": row["provenance_stored_cell_count"],
                "obs_matched_cells": matched_n,
                "cell_count_exact_match": matched_n == row["provenance_stored_cell_count"],
                "contributing_hn_cases": int(sub["hn_case"].nunique()),
                "fraction_cell_counts": sub_frac,
                "pbl_cell_count": pbl_n,
                "pbl_fraction_pct": round((100.0 * pbl_n / matched_n), 4) if matched_n else 0.0,
            }
        )

    # Compute chunked CP10k -> log1p summaries for the 12 unique target symbols across fractions.
    var_names = list(adata.var_names.astype(str))
    target_indices = [var_names.index(gene) for gene in TARGET_CHECK_LIST if gene in var_names]
    found_targets = [var_names[idx] for idx in target_indices]

    sum_log1p: dict[str, np.ndarray] = {
        frac: np.zeros(len(found_targets), dtype=np.float64) for frac in ("PBL", "CD45+", "CD45-")
    }
    det_counts: dict[str, np.ndarray] = {
        frac: np.zeros(len(found_targets), dtype=np.int64) for frac in ("PBL", "CD45+", "CD45-")
    }
    n_by_frac: dict[str, int] = {"PBL": 0, "CD45+": 0, "CD45-": 0}

    n_cells = int(adata.n_obs)
    chunk_size = 10000
    frac_arr = obs["fraction"].to_numpy()

    for start in range(0, n_cells, chunk_size):
        stop = min(start + chunk_size, n_cells)
        X_chunk = adata.X[start:stop, :]
        if hasattr(X_chunk, "toarray"):
            lib_sizes = np.asarray(X_chunk.sum(axis=1)).ravel().astype(np.float64)
            target_sub = X_chunk[:, target_indices].toarray().astype(np.float64)
        else:
            chunk_dense = np.asarray(X_chunk, dtype=np.float64)
            lib_sizes = chunk_dense.sum(axis=1)
            target_sub = chunk_dense[:, target_indices]

        safe_lib = np.where(lib_sizes > 0.0, lib_sizes, 1.0)
        cp10k = (target_sub / safe_lib[:, None]) * 10000.0
        log1p_vals = np.log1p(cp10k)
        chunk_fracs = frac_arr[start:stop]

        for frac in ("PBL", "CD45+", "CD45-"):
            fmask = chunk_fracs == frac
            if not np.any(fmask):
                continue
            n_by_frac[frac] += int(np.sum(fmask))
            sub_log = log1p_vals[fmask]
            sub_raw = target_sub[fmask]
            sum_log1p[frac] += sub_log.sum(axis=0)
            det_counts[frac] += (sub_raw > 0).sum(axis=0)

    target_fraction_profiles: list[dict[str, Any]] = []
    for t_idx, gene in enumerate(found_targets):
        entry: dict[str, Any] = {"gene_symbol": gene}
        for frac in ("PBL", "CD45+", "CD45-"):
            denom = n_by_frac[frac]
            key_prefix = {"PBL": "pbl", "CD45+": "cd45_pos", "CD45-": "cd45_neg"}[frac]
            entry[f"{key_prefix}_mean_log1p_cp10k"] = round(float(sum_log1p[frac][t_idx] / denom), 6) if denom else 0.0
            entry[f"{key_prefix}_det_pct"] = round(float(100.0 * det_counts[frac][t_idx] / denom), 4) if denom else 0.0
        target_fraction_profiles.append(entry)

    # Also summarize PBL infiltration inside the 27 Leiden clusters.
    cluster_pbl_summary: list[dict[str, Any]] = []
    for cid in sorted(obs["leiden"].unique(), key=lambda x: int(x) if x.isdigit() else 9999):
        sub = obs.loc[obs["leiden"] == cid]
        total_c = int(len(sub))
        fcounts = {str(k): int(v) for k, v in sub["fraction"].value_counts().items()}
        pbl_c = fcounts.get("PBL", 0)
        cluster_pbl_summary.append(
            {
                "leiden": str(cid),
                "total_cells": total_c,
                "pbl_cells": pbl_c,
                "cd45_pos_cells": fcounts.get("CD45+", 0),
                "cd45_neg_cells": fcounts.get("CD45-", 0),
                "pbl_pct": round(100.0 * pbl_c / total_c, 4) if total_c else 0.0,
            }
        )

    orig_obs_cols = [str(col) for col in adata.obs.columns]
    n_vars = int(adata.n_vars)
    if hasattr(adata, "file") and adata.file is not None:
        adata.file.close()

    return {
        "scanned": True,
        "path": _rel_path(h5ad_path),
        "shape": [n_cells, n_vars],
        "obs_columns": orig_obs_cols,
        "has_normal_or_tissue_column": any(
            col.lower() in {"normalvstumor", "sample_origin", "tissue", "subsite", "hpv", "hpv_status"}
            for col in orig_obs_cols
        ),
        "sample_slice_integer_counts": sample_slice_is_integer,
        "sample_slice_max_count": sample_slice_max,
        "fraction_cell_counts": frac_cell_counts,
        "unmatched_cells": unmatched_cells,
        "rows_with_pbl_contamination": rows_with_pbl_contamination,
        "row_fraction_details": row_fraction_details,
        "target_fraction_profiles": target_fraction_profiles,
        "cluster_pbl_summary": cluster_pbl_summary,
    }


def _scan_external_repo_presence(repo_root: Path) -> dict[str, Any]:
    docs_dir = repo_root / "docs"
    data_dir = repo_root / "data"
    result: dict[str, Any] = {}
    for acc in ("GSE103322", "GSE172577", "GSE181919"):
        doc_matches: list[str] = []
        if docs_dir.is_dir():
            for path in sorted(docs_dir.rglob("*")):
                if not path.is_file() or path.suffix.lower() not in {".md", ".txt", ".csv", ".json"}:
                    continue
                if path.name.startswith("task_10d_121_"):
                    continue
                text = path.read_text(encoding="utf-8", errors="ignore")
                if acc in text:
                    doc_matches.append(path.relative_to(repo_root).as_posix())
        data_files: list[str] = []
        if data_dir.is_dir():
            for path in sorted(data_dir.rglob("*")):
                if acc.lower() in path.name.lower() or acc.lower() in str(path.parent).lower():
                    data_files.append(path.relative_to(repo_root).as_posix())
        result[acc] = {
            "doc_citation_files": doc_matches,
            "doc_citation_file_count": len(doc_matches),
            "local_data_files": data_files,
            "local_data_file_count": len(data_files),
        }
    return result


def _audit_comparators(repo_root: Path) -> dict[str, Any]:
    comparators: dict[str, Any] = {}
    nsclc_path = repo_root / "data/features/nsclc_v2/nsclc_feature_store_v2.json"
    if nsclc_path.is_file():
        nsclc = _load_json(nsclc_path)
        n_rows = len(nsclc.get("rows", []))
        complete_safety = sum(
            1
            for r in nsclc.get("rows", [])
            if _is_finite_number((r.get("features") or {}).get("safety_score"))
        )
        comparators["NSCLC"] = {
            "path": nsclc_path.relative_to(repo_root).as_posix(),
            "dataset": nsclc.get("dataset"),
            "version": nsclc.get("version"),
            "row_count": n_rows,
            "finite_safety_score_rows": complete_safety,
            "normal_reference": (nsclc.get("normal_mask") or {}).get("value"),
            "normal_use": (nsclc.get("normal_mask") or {}).get("use"),
            "biological_status": "NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — HUMAN REVIEW PENDING",
        }
    hcc_path = repo_root / "data/processed/hcc_v2/feature_store.json"
    if hcc_path.is_file():
        hcc = _load_json(hcc_path)
        rows = hcc.get("rows", [])
        complete_safety = sum(
            1
            for r in rows
            if _is_finite_number((r.get("features") or {}).get("safety_score"))
        )
        first_prov = (rows[0].get("provenance") or {}) if rows else {}
        patient_safety_csv = repo_root / "data/processed/hcc_v2/patient_safety_values.csv"
        patient_safety_rows = int(len(pd.read_csv(patient_safety_csv))) if patient_safety_csv.is_file() else 0
        comparators["HCC"] = {
            "path": hcc_path.relative_to(repo_root).as_posix(),
            "dataset": hcc.get("dataset"),
            "version": hcc.get("version"),
            "row_count": len(rows),
            "finite_safety_score_rows": complete_safety,
            "normal_reference": first_prov.get("safety_reference_selector"),
            "patient_safety_value_rows": patient_safety_rows,
            "biological_status": "PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING",
        }
    return comparators


def _build_evidence_matrix(
    manifest_summary: dict[str, Any],
    store_summary: dict[str, Any],
    h5ad_summary: dict[str, Any],
    external_presence: dict[str, Any],
) -> list[dict[str, Any]]:
    frac_cells = h5ad_summary.get("fraction_cell_counts", {})
    rows: list[dict[str, Any]] = [
        {
            "entity_id": "LOC-GSE164690-PBL",
            "category": "local_fraction",
            "source_or_accession": "GSE164690 (PBL)",
            "locally_available": "yes",
            "library_or_unit_count": f"{manifest_summary['fraction_library_counts'].get('PBL', 0)} GSM libraries ({manifest_summary['hn_case_count']} HN cases)",
            "cell_count": str(frac_cells.get("PBL", "not_scanned")),
            "tissue_origin": "Peripheral blood leukocytes (PBMC/PBL)",
            "eligible_as_hnscc_normal_reference": "no",
            "eligibility_status": "FORBIDDEN_BLOOD_NOT_TISSUE",
            "reason": (
                "Peripheral blood is not normal head-and-neck mucosal/epithelial/stromal tissue; "
                "rejected by provenance.validate_normal_reference_configuration and distorted across epithelial vs immune targets."
            ),
            "required_action": "Exclude from both normal-reference calculation and tumor target-activity selection",
        },
        {
            "entity_id": "LOC-GSE164690-CD45POS",
            "category": "local_fraction",
            "source_or_accession": "GSE164690 (CD45+)",
            "locally_available": "yes",
            "library_or_unit_count": f"{manifest_summary['fraction_library_counts'].get('CD45+', 0)} GSM libraries ({manifest_summary['hn_case_count']} HN cases)",
            "cell_count": str(frac_cells.get("CD45+", "not_scanned")),
            "tissue_origin": "Tumor-site FACS-sorted CD45+ immune cells",
            "eligible_as_hnscc_normal_reference": "no",
            "eligibility_status": "NOT_NORMAL_REFERENCE",
            "reason": "Tumor-infiltrating immune fraction; not adjacent or healthy head-and-neck normal tissue.",
            "required_action": "Use only for verified tumor immune-target activity after pan-T HVG restoration and annotation review",
        },
        {
            "entity_id": "LOC-GSE164690-CD45NEG",
            "category": "local_fraction",
            "source_or_accession": "GSE164690 (CD45-)",
            "locally_available": "yes",
            "library_or_unit_count": f"{manifest_summary['fraction_library_counts'].get('CD45-', 0)} GSM libraries (missing HN02-HN04)",
            "cell_count": str(frac_cells.get("CD45-", "not_scanned")),
            "tissue_origin": "Tumor-site FACS-sorted CD45- non-immune compartment",
            "eligible_as_hnscc_normal_reference": "no",
            "eligibility_status": "NOT_NORMAL_REFERENCE",
            "reason": (
                "Mixed tumor microenvironment (keratinocytes, CAFs, endothelial, mural cells plus 14.3%-42.8% immune/plasma "
                "carryover in clusters 0,4,6,18,19) with no CNV malignancy classification or adjacent-normal tissue label."
            ),
            "required_action": "Do not treat as healthy or pure malignant epithelium without CNV/histology evidence",
        },
        {
            "entity_id": "LOC-HNSCC-FEAT-STORE",
            "category": "local_feature_store",
            "source_or_accession": "data/precomputed_features_hnscc.json",
            "locally_available": "yes",
            "library_or_unit_count": f"{store_summary['store_metadata']['row_count']} feature rows",
            "cell_count": "N/A",
            "tissue_origin": "HNSCC Leiden clusters in hnscc_leiden.h5ad (unnormalized integer counts)",
            "eligible_as_hnscc_normal_reference": "no",
            "eligibility_status": "INCOMPLETE_AND_PROVENANCE_BLOCKED",
            "reason": (
                f"{store_summary['store_metadata']['safety_score_nan_count']}/"
                f"{store_summary['store_metadata']['row_count']} rows have safety_score=NaN "
                "(normal_split=unavailable), integer UMI counts instead of log1p(CP10k), unvalidated leiden clusters, "
                f"and {h5ad_summary.get('rows_with_pbl_contamination', 'unknown')}/"
                f"{store_summary['store_metadata']['row_count']} rows contain PBL cells."
            ),
            "required_action": "Rebuild under HNSCC v2 only after approved normal reference + pan-marker normalization + PBL exclusion",
        },
    ]

    for ext in EXTERNAL_DATASETS:
        pres = external_presence.get(ext["accession"], {})
        rows.append(
            {
                "entity_id": ext["candidate_id"],
                "category": "external_dataset",
                "source_or_accession": f"{ext['accession']} ({ext['citation']})",
                "locally_available": "yes" if pres.get("local_data_file_count", 0) > 0 else "no",
                "library_or_unit_count": f"{pres.get('doc_citation_file_count', 0)} local doc citations; 0 local data files",
                "cell_count": ext["cohort_scope"],
                "tissue_origin": ext["normal_tissue_status"],
                "eligible_as_hnscc_normal_reference": "yes_conditional"
                if ext["eligibility"] == "CANDIDATE_REQUIRES_ACQUISITION_HARMONIZATION_AND_APPROVAL"
                else "no",
                "eligibility_status": ext["eligibility"],
                "reason": "; ".join(ext["blocking_reasons"]),
                "required_action": (
                    "Acquire raw/processed GEO matrix, verify SHA-256 & subsite/HPV harmonization, and obtain owner sign-off"
                    if ext["accession"] == "GSE181919"
                    else "Not suitable as primary HNSCC normal-mucosa comparator for safety_score"
                ),
            }
        )

    for alt in ALTERNATIVE_DEFINITIONS:
        rows.append(
            {
                "entity_id": alt["alternative_id"],
                "category": "alternative_definition",
                "source_or_accession": alt["name"],
                "locally_available": "design_option",
                "library_or_unit_count": f"preserves_11_contract={alt['preserves_11_feature_contract']}",
                "cell_count": "N/A",
                "tissue_origin": f"schema_bump={alt['requires_schema_version_bump']}",
                "eligible_as_hnscc_normal_reference": (
                    "conditional" if alt["scientifically_defensible"] is None else ("yes" if alt["scientifically_defensible"] else "no")
                ),
                "eligibility_status": alt["status"],
                "reason": alt["rationale"],
                "required_action": "Feature-owner + scientific-owner formal resolution required before any schema or pipeline change",
            }
        )
    return rows


def run_audit(
    *,
    store_path: Path,
    manifest_path: Path,
    h5ad_path: Path,
    skip_h5ad: bool = False,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    store_summary = _audit_feature_contract_and_store(store_path)
    manifest_summary, sample_lookup = _audit_manifest(manifest_path)

    if not skip_h5ad and h5ad_path.is_file():
        h5ad_summary = _audit_h5ad_and_rows(h5ad_path, sample_lookup, store_summary["rows"])
    else:
        h5ad_summary = {
            "scanned": False,
            "path": h5ad_path.relative_to(REPO_ROOT).as_posix() if h5ad_path.is_relative_to(REPO_ROOT) else str(h5ad_path),
            "reason": "skipped via --skip-h5ad" if skip_h5ad else "h5ad file missing",
            "fraction_cell_counts": {},
            "rows_with_pbl_contamination": None,
            "row_fraction_details": [],
            "target_fraction_profiles": [],
            "cluster_pbl_summary": [],
        }

    external_presence = _scan_external_repo_presence(REPO_ROOT)
    comparators = _audit_comparators(REPO_ROOT)
    matrix_rows = _build_evidence_matrix(manifest_summary, store_summary, h5ad_summary, external_presence)

    audit_payload = {
        "task_id": "Task 10D.121",
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "preserved_biological_status": HNSCC_BIO_STATUS,
        "feature_contract_and_store": store_summary,
        "manifest_summary": manifest_summary,
        "h5ad_summary": h5ad_summary,
        "external_dataset_assessment": {
            "repo_presence": external_presence,
            "candidates": list(EXTERNAL_DATASETS),
        },
        "alternative_safety_definitions": list(ALTERNATIVE_DEFINITIONS),
        "cross_indication_comparators": comparators,
        "computability_verdict": {
            "computable_from_existing_evidence": False,
            "computable_only_after_approved_external_reference_data": True,
            "scientifically_undefined_without_owner_resolution": True,
            "summary": (
                "HNSCC safety_score is NOT computable from any existing local or GSE164690 evidence (0 normal head-and-neck "
                "tissue libraries; PBL is peripheral blood and explicitly invalid). It becomes computable only after acquiring "
                "an approved normal head-and-neck mucosal scRNA-seq reference with cross-study batch/subsite harmonization and "
                "scientific/feature-owner sign-off—or remains scientifically undefined until owners approve an alternative v2 schema."
            ),
        },
        "readiness_separation": {
            "engineering_infrastructure_readiness": (
                "COMPLETE_FAIL_CLOSED (feature contract, PBL rejection guard, serving HTTP 422/503, training gate G6 all operational)"
            ),
            "hnscc_feature_and_biological_readiness": (
                f"BLOCKED ({store_summary['store_metadata']['incomplete_rows']}/{store_summary['store_metadata']['row_count']} "
                f"incomplete safety_score=NaN, count-scale X, "
                f"{h5ad_summary.get('rows_with_pbl_contamination', 'unscanned')}/{store_summary['store_metadata']['row_count']} "
                "rows PBL-contaminated, zero normal tissue, zero validated labels, HUMAN SCIENTIFIC REVIEW PENDING)"
            ),
        },
    }
    return audit_payload, matrix_rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Task 10D.121 HNSCC safety_score read-only audit")
    parser.add_argument("--store", type=Path, default=REPO_ROOT / "data/precomputed_features_hnscc.json")
    parser.add_argument("--manifest", type=Path, default=REPO_ROOT / "data/hnscc_geo_fraction_manifest.csv")
    parser.add_argument("--h5ad", type=Path, default=REPO_ROOT / "data/processed/hnscc_leiden.h5ad")
    parser.add_argument("--skip-h5ad", action="store_true")
    parser.add_argument(
        "--out-json",
        type=Path,
        default=REPO_ROOT / "docs/task_10d_121_hnscc_safety_score_audit.json",
    )
    parser.add_argument(
        "--out-csv",
        type=Path,
        default=REPO_ROOT / "docs/task_10d_121_hnscc_safety_score_evidence_matrix.csv",
    )
    args = parser.parse_args()

    payload, matrix_rows = run_audit(
        store_path=args.store.resolve(),
        manifest_path=args.manifest.resolve(),
        h5ad_path=args.h5ad.resolve(),
        skip_h5ad=args.skip_h5ad,
    )

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    with args.out_json.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)

    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(matrix_rows[0].keys())
    with args.out_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(matrix_rows)

    print(
        f"Wrote audit JSON ({args.out_json}) and evidence matrix ({len(matrix_rows)} rows -> {args.out_csv})",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
