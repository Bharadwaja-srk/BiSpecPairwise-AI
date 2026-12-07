"""Reproduce local HCC (GSE156625) concordance against GSE149614 and assess sensitivity/separation."""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

import anndata as ad
import h5py
import numpy as np
import pandas as pd

from hcc_validation_lib import (
    CANDIDATE_PANEL_BY_CLUSTER,
    PANELS,
    classify_cluster_v1_1,
    ordered_panel_genes,
    safe_mean,
    sha256_file,
)


def _compute_ari(labels_a: np.ndarray, labels_b: np.ndarray) -> float:
    """Compute Adjusted Rand Index without requiring scikit-learn."""
    _, a_idx = np.unique(labels_a, return_inverse=True)
    _, b_idx = np.unique(labels_b, return_inverse=True)
    n = labels_a.size
    contingency = np.zeros((a_idx.max() + 1, b_idx.max() + 1), dtype=np.int64)
    np.add.at(contingency, (a_idx, b_idx), 1)
    comb2 = lambda x: x * (x - 1) / 2.0
    sum_comb_c = float(np.sum(comb2(contingency)))
    sum_comb_a = float(np.sum(comb2(contingency.sum(axis=1))))
    sum_comb_b = float(np.sum(comb2(contingency.sum(axis=0))))
    total_comb = comb2(float(n))
    expected = (sum_comb_a * sum_comb_b) / total_comb if total_comb else 0.0
    max_idx = 0.5 * (sum_comb_a + sum_comb_b)
    denom = max_idx - expected
    return float((sum_comb_c - expected) / denom) if denom else 1.0


def _read_obs_categorical(h5_path: Path, col: str) -> np.ndarray:
    """Read categorical or string column cleanly from AnnData HDF5 obs."""
    with h5py.File(h5_path, "r") as fh:
        node = fh["obs"][col]
        if isinstance(node, h5py.Group):
            cats = [x.decode() if isinstance(x, bytes) else str(x) for x in node["categories"][:]]
            codes = node["codes"][:]
            return np.array([cats[c] if c >= 0 else "" for c in codes], dtype=object)
        return np.array([x.decode() if isinstance(x, bytes) else str(x) for x in node[:]], dtype=object)


def _extract_local_panel_matrices(
    raw_h5ad: Path,
    genes: list[str],
    chunk_rows: int = 1000,
) -> tuple[np.ndarray, np.ndarray, pd.DataFrame, int, float, list[int]]:
    """Read raw reconstruction backed read-only in chunks to extract panel counts and CP10k/log1p."""
    raw = ad.read_h5ad(raw_h5ad, backed="r")
    try:
        obs = raw.obs.copy()
        symbols = raw.var["gene_symbol"].astype(str).to_numpy()
        loc = {g: np.flatnonzero(symbols == g) for g in genes}
        if any(len(loc[g]) != 1 for g in genes):
            raise ValueError("Non-unique marker symbol mapping in raw reconstruction")
        gidx = np.array([int(loc[g][0]) for g in genes])
        n = raw.n_obs
        counts = np.zeros((len(genes), n), dtype=np.int32)
        lognorm = np.zeros((len(genes), n), dtype=np.float32)
        obs_ncounts = obs["n_counts"].to_numpy(dtype=float)
        mismatch_cells = 0
        max_diff = 0.0

        for start in range(0, n, chunk_rows):
            end = min(start + chunk_rows, n)
            block = raw.X[start:end, :]
            totals = np.asarray(block.sum(axis=1)).reshape(-1).astype(float)
            diff = np.abs(totals - obs_ncounts[start:end])
            max_diff = max(max_diff, float(np.max(diff)))
            mismatch_cells += int(np.count_nonzero(diff > 0.01))
            sub = block[:, gidx].toarray().astype(np.float32)
            counts[:, start:end] = sub.astype(np.int32).T
            lognorm[:, start:end] = np.log1p((sub / totals[:, None]) * 10000.0).T
        shape = [int(raw.n_obs), int(raw.n_vars)]
    finally:
        raw.file.close()
    return counts, lognorm, obs, mismatch_cells, max_diff, shape


def _evaluate_external_panel(
    cand_panel: str,
    ref_stats: dict[str, Any],
    use_tumor_normal_only: bool = False,
    *,
    site_mode: str | None = None,
) -> tuple[Any, bool]:
    """Evaluate Task 10D.73 v1.1 Criterion 8 on recovered GSE149614 metrics."""
    if cand_panel in {"Treg", "Mast", "Cholangiocyte_epithelial"}:
        return "Not assessable", False
    if cand_panel in {"T_cell", "NK"}:
        return "Broad T/NK marker context only; subtype not assessable", False

    mode = site_mode or ("tumor_plus_normal" if use_tumor_normal_only else "all")
    entry = ref_stats[cand_panel]
    if mode == "tumor_plus_normal":
        tn = entry["tumor_plus_normal"]
        exp_pct = tn["expected_detection_pct"]
        oth_pct = tn["other_detection_pct"]
        pos_n, elig_n = (int(x) for x in entry["tumor_plus_normal_patient_dir"].split("/"))
    elif mode in {"Tumor", "Normal", "PVTT", "Lymph"}:
        s_entry = (entry.get("site_results") or {}).get(mode)
        p_entry = (entry.get("patient_results_by_site") or {}).get(mode)
        if not s_entry or not p_entry:
            return f"Insufficient cells in GSE149614 site={mode}", False
        exp_pct = s_entry["expected_detection_pct"]
        oth_pct = s_entry["other_detection_pct"]
        elig_n = p_entry["eligible_n20"]
        pos_n = p_entry["direction_positive_n"]
    else:
        exp_pct = entry["expected_detection_pct"]
        oth_pct = entry["other_detection_pct"]
        elig_n = entry["patient_eligible_n20"]
        pos_n = entry["patient_direction_positive_n"]

    rel = (exp_pct / oth_pct) if oth_pct > 0 else 0.0
    passed = bool(rel >= 1.2 and elig_n >= 3 and (pos_n / elig_n) >= 0.70)
    return {
        "site_mode": mode,
        "expected_pct": exp_pct,
        "other_pct": oth_pct,
        "relative_enrichment_ratio": round(rel, 3),
        "eligible_patients_n20": elig_n,
        "patient_direction_positive_n": pos_n,
        "external_concordance_pass": passed,
    }, passed


def _local_site_breakdown(
    cmask: np.ndarray,
    other: np.ndarray,
    d: np.ndarray,
    patients: np.ndarray,
    detailed_tissues: np.ndarray,
) -> dict[str, Any]:
    """Compute Tumor-only and Adjacent_normal-only local panel detection & patient direction."""
    out: dict[str, Any] = {}
    for site_label in ("Tumor", "Adjacent_normal"):
        sm = detailed_tissues == site_label
        sc = cmask & sm
        so = other & sm
        pats = []
        for pat in sorted(set(patients[sc]) - {"HN1"}):
            pm = (patients == pat) & sm
            pc = pm & cmask
            po = pm & other
            if int(pc.sum()) >= 20 and int(po.sum()) >= 20:
                pats.append(bool(safe_mean(d[:, pc]) > safe_mean(d[:, po])))
        c_rate = safe_mean(d[:, sc]) if sc.sum() else float("nan")
        o_rate = safe_mean(d[:, so]) if so.sum() else float("nan")
        out[site_label] = {
            "cluster_cells": int(sc.sum()),
            "other_cells": int(so.sum()),
            "cluster_detection_pct": round(c_rate * 100.0, 2) if np.isfinite(c_rate) else None,
            "other_detection_pct": round(o_rate * 100.0, 2) if np.isfinite(o_rate) else None,
            "relative_ratio": round(c_rate / o_rate, 3) if (np.isfinite(c_rate) and np.isfinite(o_rate) and o_rate > 0) else None,
            "eligible_patients_n20": len(pats),
            "patient_dir_pos_n": sum(pats),
        }
    return out


def _audit_cross_study_overlap(
    ref_dir: Path,
    local_obs: pd.DataFrame,
    crosswalk_csv: Path,
) -> dict[str, Any]:
    """Forensic check of participant, sample, and barcode overlap across GSE156625 vs GSE149614."""
    ext_meta = pd.read_csv(
        ref_dir / "GSE149614_HCC.metadata.updated.txt.gz",
        sep="\t",
        compression="gzip",
        dtype=str,
    )
    ext_cw = pd.read_csv(ref_dir / "gse149614_sample_crosswalk_v1.tsv", sep="\t", dtype=str).fillna("")
    loc_cw = pd.read_csv(crosswalk_csv, dtype=str).fillna("")

    loc_barcodes = set(local_obs.index.astype(str))
    ext_barcodes = set(ext_meta["Cell"].astype(str))
    loc_patients = set(local_obs["patientno"].astype(str))
    ext_patients = set(ext_meta["patient"].astype(str))
    loc_samples = set(local_obs["patient_tumorsection"].astype(str))
    ext_samples = set(ext_meta["sample"].astype(str))

    loc_pat_viral = local_obs.loc[local_obs["patientno"] != "HN1"].groupby("patientno")["ViralvsNonViral"].first().value_counts().to_dict()
    ext_pat_virus = ext_cw.groupby("patient")["virus"].first().replace("", "non_viral_or_unspecified").value_counts().to_dict()

    return {
        "local_accession": "GSE156625",
        "reference_accession": "GSE149614",
        "accession_distinct": True,
        "barcode_overlap_count": len(loc_barcodes & ext_barcodes),
        "patient_id_namespace_overlap": sorted(loc_patients & ext_patients),
        "sample_id_namespace_overlap": sorted(loc_samples & ext_samples),
        "gse156625_summary": {
            "hcc_patients_n": 14,
            "healthy_donors_n": 1,
            "patient_ids": sorted(set(loc_patients) - {"HN1"}),
            "libraries_n": len(loc_cw),
            "sites": local_obs["NormalvsTumor"].value_counts().to_dict(),
            "patient_viral_status_counts": {str(k): int(v) for k, v in loc_pat_viral.items()},
        },
        "gse149614_summary": {
            "hcc_patients_n": len(ext_patients),
            "healthy_donors_n": 0,
            "patient_ids": sorted(ext_patients),
            "samples_n": len(ext_cw),
            "sites": ext_meta["site"].value_counts().to_dict(),
            "patient_virus_counts": {str(k): int(v) for k, v in ext_pat_virus.items()},
        },
        "cross_study_donor_key_available": False,
        "genotype_or_snp_overlap_tested": False,
        "participant_non_overlap_proven": False,
        "independence_classification": "ACCESSION_AND_STUDY_DISTINCT_PARTICIPANT_OVERLAP_UNKNOWN",
        "rationale": (
            "GSE156625 (Sharma et al. 2020) and GSE149614 (Lu et al. 2022) are separate GEO accessions "
            "with disjoint barcode, sample, and anonymized patient IDs and different cohort structures "
            "(14 HCC + HN1 multi-sector Tumor/Normal vs 10 HCC Tumor/Normal/PVTT/Lymph). However, anonymized "
            "public processed metadata lack cross-study donor linkage keys and raw genotypes (EGA controlled "
            "access), so participant overlap cannot be definitively excluded."
        ),
    }


def _local_tnk_gene_profile(
    cid: int,
    cmask: np.ndarray,
    detected_all: np.ndarray,
    gpos: dict[str, int],
    same_study_lineages: np.ndarray,
) -> dict[str, Any]:
    """Capture granular T/NK/Treg gene-level detection and same-study breakdown for lymphoid clusters."""
    genes_of_interest = PANELS["T_cell"] + PANELS["NK"] + PANELS["Treg"]
    vc = pd.Series(same_study_lineages[cmask]).value_counts()
    top3 = [
        {"lineage": str(name), "cells": int(cnt), "pct": round(100.0 * float(cnt) / cmask.sum(), 2)}
        for name, cnt in vc.head(3).items()
    ]
    return {
        "cluster": cid,
        "cells": int(cmask.sum()),
        "same_study_top3_lineages": top3,
        "gene_detection_pct": {
            gene: round(safe_mean(detected_all[gpos[gene], cmask]) * 100.0, 2)
            for gene in genes_of_interest
        },
    }


def _section_sensitivity(
    cluster_id: int,
    cmask: np.ndarray,
    patients: np.ndarray,
    sample_ids: np.ndarray,
    detailed_tissues: np.ndarray,
    detected: np.ndarray,
    panel_idx: np.ndarray,
) -> dict[str, Any]:
    """Produce patient, section, and HN1 sensitivity profile for key clusters (15, 17-20)."""
    hcc_pats = patients[cmask & (patients != "HN1")]
    all_pats = patients[cmask]
    hcc_vc = pd.Series(hcc_pats).value_counts()
    all_vc = pd.Series(all_pats).value_counts()
    top_pat = str(hcc_vc.index[0])
    sec_rows = []
    for sec in sorted(set(sample_ids[cmask])):
        sm = cmask & (sample_ids == sec)
        sec_rows.append(
            {
                "section": str(sec),
                "patient": str(patients[sm][0]),
                "tissue": str(detailed_tissues[sm][0]),
                "cells": int(sm.sum()),
                "panel_detection_pct": round(safe_mean(detected[panel_idx][:, sm]) * 100.0, 2),
                "coexpress2_pct": round(safe_mean(detected[panel_idx][:, sm].sum(axis=0) >= 2) * 100.0, 2),
            }
        )
    return {
        "cluster": cluster_id,
        "total_cells": int(cmask.sum()),
        "hcc_only_cells": int(len(hcc_pats)),
        "hn1_cells": int((cmask & (patients == "HN1")).sum()),
        "top_patient": top_pat,
        "top_patient_cells": int(hcc_vc.iloc[0]),
        "top_share_hn1_excluded_pct": round(100.0 * float(hcc_vc.iloc[0]) / len(hcc_pats), 3),
        "top_share_hn1_included_pct": round(100.0 * float(all_vc.loc[top_pat]) / len(all_pats), 3),
        "hcc_patients_ge20_cells": int((hcc_vc >= 20).sum()),
        "sections_contributing": sorted(sec_rows, key=lambda r: -r["cells"]),
    }


def reproduce_local_validation(
    project_root: Path,
    ref_summary_path: Path,
    criteria_path: Path,
    output_json: Path,
    output_csv: Path,
) -> dict[str, Any]:
    """Reproduce full 21-cluster HCC validation, same-study ARI separation, and sensitivity."""
    t0 = time.perf_counter()
    raw_h5ad = project_root / "data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad"
    canonical_h5ad = project_root / "data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad"
    clusters_csv = project_root / "data/processed/experiments/clustering_v1/hcc_clusters_v1.csv.gz"
    logcounts_h5ad = project_root / "data/processed/hcc_logcounts.h5ad"
    lineage_csv = project_root / "data/processed/hcc_v2/cluster_lineage_map.csv"
    crosswalk_csv = project_root / "data/processed/hcc_v2/sample_patient_crosswalk.csv"

    genes = ordered_panel_genes()
    gpos = {g: i for i, g in enumerate(genes)}
    counts, lognorm, obs, mismatch_cells, max_diff, raw_shape = _extract_local_panel_matrices(raw_h5ad, genes)

    cl_df = pd.read_csv(clusters_csv).set_index("cell_id")
    if not cl_df.index.is_unique or not cl_df.index.equals(obs.index):
        raise ValueError("Cluster IDs do not exactly align with raw reconstruction obs_names")
    if cl_df["sample_id"].astype(str).tolist() != obs["patient_tumorsection"].astype(str).tolist():
        raise ValueError("Cluster sample_id mismatches patient_tumorsection")

    clusters = cl_df["cluster"].astype(int).to_numpy()
    patients = obs["patientno"].astype(str).to_numpy()
    tissues = obs["NormalvsTumor"].astype(str).to_numpy()
    sample_ids = obs["patient_tumorsection"].astype(str).to_numpy()
    detailed_tissues = np.where(sample_ids == "HN1", "HN1", np.where(tissues == "T", "Tumor", "Adjacent_normal"))

    # Read-only same-study Louvain comparison (kept strictly separate from independent validation)
    lc_raw = ad.read_h5ad(logcounts_h5ad, backed="r")
    try:
        lc_ids = lc_raw.obs_names.astype(str)
        if not lc_ids.equals(obs.index.astype(str)):
            raise ValueError("hcc_logcounts cell ID order differs from raw reconstruction")
        louvain = lc_raw.obs["louvain"].astype(str).to_numpy()
    finally:
        lc_raw.file.close()
    lin_map = pd.read_csv(lineage_csv).set_index("cluster_id")["lineage"].to_dict()
    same_study_lineages = np.array([lin_map.get(int(float(x)), f"cluster_{x}") for x in louvain], dtype=object)
    same_study_ari = round(_compute_ari(clusters, louvain), 4)

    ref_data = json.loads(ref_summary_path.read_text(encoding="utf-8"))
    ref_stats = ref_data["marker_statistics"]
    detected_all = counts > 0

    cluster_rows = []
    csv_rows = []
    sensitivity_rows = {}
    tnk_clusters: list[dict[str, Any]] = []
    for cid in range(21):
        cmask = clusters == cid
        other = ~cmask
        hcc_pat_shares = pd.Series(patients[cmask & (patients != "HN1")]).value_counts(normalize=True)
        panel_pcts = {}
        panel_details = {}

        for pname, pgenes in PANELS.items():
            idx = np.array([gpos[g] for g in pgenes])
            d = detected_all[idx]
            p_rate = safe_mean(d[:, cmask])
            o_rate = safe_mean(d[:, other])
            rel_ratio = (p_rate / o_rate) if o_rate > 0 else None
            co_c = safe_mean(d[:, cmask].sum(axis=0) >= 2)
            co_o = safe_mean(d[:, other].sum(axis=0) >= 2)
            gene_rates = [safe_mean(d[i, cmask]) for i in range(len(pgenes))]
            n_ge20 = sum(r >= 0.20 for r in gene_rates)

            pats = []
            for pat in sorted(set(patients[cmask]) - {"HN1"}):
                pm = patients == pat
                pc = pm & cmask
                po = pm & other
                if int(pc.sum()) >= 20 and int(po.sum()) >= 20:
                    pats.append(
                        {
                            "patient": pat,
                            "cluster_cells": int(pc.sum()),
                            "positive": bool(safe_mean(d[:, pc]) > safe_mean(d[:, po])),
                            "co_diff_pp": round((safe_mean(d[:, pc].sum(axis=0) >= 2) - safe_mean(d[:, po].sum(axis=0) >= 2)) * 100.0, 2),
                        }
                    )
            n_pos = sum(x["positive"] for x in pats)
            n_co20 = sum(x["co_diff_pp"] >= 20.0 for x in pats)
            co_pass = (co_c - co_o) >= 0.20 and (n_co20 / max(1, len(pats))) >= 0.70
            pat_pass = len(pats) >= 3 and (n_pos / max(1, len(pats))) >= 0.70 and (float(hcc_pat_shares.iloc[0]) <= 0.60)
            panel_pcts[pname] = round(p_rate * 100.0, 2)
            panel_details[pname] = {
                "panel_detection_cluster_pct": round(p_rate * 100.0, 2),
                "panel_detection_other_pct": round(o_rate * 100.0, 2),
                "panel_relative_ratio": round(rel_ratio, 3) if rel_ratio is not None else None,
                "n_genes_ge20pct": int(n_ge20),
                "coexpress_diff_pp": round((co_c - co_o) * 100.0, 2),
                "mean_log1p_cp10k": round(safe_mean(lognorm[idx][:, cmask]), 4),
                "eligible_patients_n20": len(pats),
                "patient_dir_pos_n": int(n_pos),
                "coexpression_pass": bool(co_pass),
                "patient_pass": bool(pat_pass),
                "local_marker_pass": bool(n_ge20 >= 2 and rel_ratio is not None and rel_ratio >= 1.2),
            }

        cand = CANDIDATE_PANEL_BY_CLUSTER[cid]
        cand_idx = np.array([gpos[g] for g in PANELS[cand]])
        cstat = panel_details[cand]
        local_sites = _local_site_breakdown(
            cmask, other, detected_all[cand_idx], patients, detailed_tissues
        )
        tissue_pct = {
            site_label: round(100.0 * float((detailed_tissues[cmask] == site_label).sum()) / cmask.sum(), 2)
            for site_label in ("Tumor", "Adjacent_normal", "HN1")
        }

        ext_all, ext_all_pass = _evaluate_external_panel(cand, ref_stats, site_mode="all")
        ext_tn, ext_tn_pass = _evaluate_external_panel(cand, ref_stats, site_mode="tumor_plus_normal")
        ext_t, ext_t_pass = _evaluate_external_panel(cand, ref_stats, site_mode="Tumor")
        ext_n, ext_n_pass = _evaluate_external_panel(cand, ref_stats, site_mode="Normal")

        cls_all, conflict = classify_cluster_v1_1(
            cid, cand, cstat["local_marker_pass"], cstat["coexpression_pass"], cstat["patient_pass"], ext_all_pass, panel_pcts
        )
        cls_tn, _ = classify_cluster_v1_1(
            cid, cand, cstat["local_marker_pass"], cstat["coexpression_pass"], cstat["patient_pass"], ext_tn_pass, panel_pcts
        )
        cls_tumor, _ = classify_cluster_v1_1(
            cid, cand, cstat["local_marker_pass"], cstat["coexpression_pass"], cstat["patient_pass"], ext_t_pass, panel_pcts
        )

        # Same-study author annotation correspondence (strictly non-independent)
        ss_vc = pd.Series(same_study_lineages[cmask]).value_counts()
        ss_top = f"{ss_vc.index[0]} ({100.0 * ss_vc.iloc[0] / cmask.sum():.1f}%)"

        if cid in {15, 17, 18, 19, 20}:
            sensitivity_rows[str(cid)] = _section_sensitivity(
                cid, cmask, patients, sample_ids, detailed_tissues, detected_all, cand_idx
            )
        if cid in {0, 1, 2, 4, 5, 6, 8, 9, 10, 11}:
            tnk_entry = _local_tnk_gene_profile(
                cid, cmask, detected_all, gpos, same_study_lineages
            )
            tnk_entry["candidate_panel"] = cand
            tnk_entry["classification"] = cls_all
            tnk_entry["t_panel_pct"] = panel_details["T_cell"]["panel_detection_cluster_pct"]
            tnk_entry["nk_panel_pct"] = panel_details["NK"]["panel_detection_cluster_pct"]
            tnk_entry["treg_panel_pct"] = panel_details["Treg"]["panel_detection_cluster_pct"]
            tnk_entry["t_coexpress_diff_pp"] = panel_details["T_cell"]["coexpress_diff_pp"]
            tnk_entry["nk_coexpress_diff_pp"] = panel_details["NK"]["coexpress_diff_pp"]
            tnk_entry["tissue_composition_pct"] = tissue_pct
            tnk_clusters.append(tnk_entry)

        cluster_rows.append(
            {
                "cluster": cid,
                "cells": int(cmask.sum()),
                "candidate_panel": cand,
                "classification": cls_all,
                "classification_tn_only_ref": cls_tn,
                "classification_tumor_only_ref": cls_tumor,
                "tissue_composition_pct": tissue_pct,
                "top_patient": str(hcc_pat_shares.index[0]),
                "top_patient_share_pct": round(float(hcc_pat_shares.iloc[0]) * 100.0, 2),
                "same_study_majority_label": ss_top,
                "candidate_metrics": cstat,
                "local_site_breakdown": local_sites,
                "external_all_sites": ext_all,
                "external_tn_only": ext_tn,
                "external_tumor_only": ext_t,
                "external_normal_only": ext_n,
                "signal_conflict": conflict,
            }
        )
        csv_rows.append(
            {
                "cluster_id": cid,
                "cell_count": int(cmask.sum()),
                "candidate_panel": cand,
                "classification": cls_all,
                "classification_tn_only_ref": cls_tn,
                "classification_tumor_only_ref": cls_tumor,
                "panel_detection_pct": cstat["panel_detection_cluster_pct"],
                "other_detection_pct": cstat["panel_detection_other_pct"],
                "coexpress_diff_pp": cstat["coexpress_diff_pp"],
                "eligible_patients_n20": cstat["eligible_patients_n20"],
                "patient_dir_pos_n": cstat["patient_dir_pos_n"],
                "top_hcc_patient": f"{hcc_pat_shares.index[0]} ({hcc_pat_shares.iloc[0]*100:.2f}%)",
                "same_study_sharma_majority": ss_top,
                "gse149614_external_status": "Not assessable" if isinstance(ext_all, str) else ("Pass" if ext_all_pass else "Limited"),
            }
        )

    overlap_audit = _audit_cross_study_overlap(ref_summary_path.parent, obs, crosswalk_csv)
    checksums = {
        p.name: {"bytes": p.stat().st_size, "sha256": sha256_file(p)}
        for p in (
            criteria_path,
            canonical_h5ad,
            raw_h5ad,
            clusters_csv,
            logcounts_h5ad,
            lineage_csv,
            crosswalk_csv,
            ref_summary_path,
        )
        if p.is_file()
    }

    out = {
        "authoritative_decision_preserved": "PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING",
        "human_scientific_review_status": "HUMAN SCIENTIFIC REVIEW PENDING",
        "criteria_sha256": sha256_file(criteria_path),
        "raw_input_sha256": sha256_file(raw_h5ad),
        "cluster_assignments_sha256": sha256_file(clusters_csv),
        "input_checksums": checksums,
        "raw_shape": raw_shape,
        "obs_n_counts_mismatch_cells": mismatch_cells,
        "obs_n_counts_max_diff": round(max_diff, 4),
        "same_study_leiden_vs_louvain_ari": same_study_ari,
        "cohort_overlap_audit": overlap_audit,
        "tnk_detailed_audit": {
            "local_lymphoid_and_treg_clusters": tnk_clusters,
            "gse149614_pooled_celltype_limitation": (
                "GSE149614 provides one pooled T/NK celltype (25,591 cells) without separate CD4, CD8, "
                "Treg, or NK labels; 21 anonymous res.3 subclusters >=50 cells show mixed T/NK gene patterns."
            ),
            "gse149614_res3_subclusters_count": len(ref_data.get("tnk_res3_subclusters_ge50") or ()),
        },
        "classification_totals": pd.Series([r["classification"] for r in cluster_rows]).value_counts().to_dict(),
        "classification_totals_tn_only_ref": pd.Series([r["classification_tn_only_ref"] for r in cluster_rows]).value_counts().to_dict(),
        "classification_totals_tumor_only_ref": pd.Series([r["classification_tumor_only_ref"] for r in cluster_rows]).value_counts().to_dict(),
        "patient_concentration_sensitivity": sensitivity_rows,
        "clusters": cluster_rows,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    pd.DataFrame(csv_rows).to_csv(output_csv, index=False)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--project-root", type=Path, default=Path("."))
    ap.add_argument(
        "--ref-summary",
        type=Path,
        default=Path("data/processed/experiments/hcc_reference_gse149614_v1/gse149614_reproduced_summary.json"),
    )
    ap.add_argument(
        "--criteria",
        type=Path,
        default=Path("docs/task_10d_73_hcc_validation_criteria.md"),
    )
    ap.add_argument(
        "--output-json",
        type=Path,
        default=Path("data/processed/experiments/hcc_reference_gse149614_v1/hcc_local_reproduced_validation.json"),
    )
    ap.add_argument(
        "--output-csv",
        type=Path,
        default=Path("data/processed/experiments/hcc_reference_gse149614_v1/hcc_local_reproduced_clusters.csv"),
    )
    args = ap.parse_args()
    res = reproduce_local_validation(args.project_root, args.ref_summary, args.criteria, args.output_json, args.output_csv)
    print(f"Reproduced 21 clusters in {res['elapsed_seconds']}s | totals={res['classification_totals']} | T+N sensitivity={res['classification_totals_tn_only_ref']}")
    print(f"obs.n_counts mismatch={res['obs_n_counts_mismatch_cells']} cells (max diff={res['obs_n_counts_max_diff']}) | same-study Leiden-vs-Louvain ARI={res['same_study_leiden_vs_louvain_ari']}")


if __name__ == "__main__":
    main()
