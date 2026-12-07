"""Reproduce GSE149614 reference validation, site sensitivity, and T/NK subcluster check."""
from __future__ import annotations

import argparse
import gzip
import json
import platform
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from hcc_validation_lib import (
    EXPECTED_GSE149614_LABEL,
    PANELS,
    ordered_panel_genes,
    panel_detection_metrics,
    sha256_file,
)


EXPECTED_SHA256: dict[str, str] = {
    "GSE149614_HCC.metadata.updated.txt.gz": "4c547861aec44be917ed2340645d6b30009fff4c77853e878fd61c037bc6e8c8",
    "GSE149614_HCC.scRNAseq.S71915.count.txt.gz": "6010d634ad9a22f30b3331d2dfbbdd7934b52aae54e25182d93c69c451ab46bf",
}


def verify_reference_support_files(
    ref_dir: Path,
    meta: pd.DataFrame,
    genes: list[str],
) -> dict[str, Any]:
    """Verify staged sample crosswalk and Ensembl symbol mapping against metadata/panel."""
    crosswalk_path = ref_dir / "gse149614_sample_crosswalk_v1.tsv"
    ensembl_path = ref_dir / "ensembl_symbol_mapping_v1.json"

    cw = pd.read_csv(crosswalk_path, sep="\t", dtype=str).fillna("")
    if set(cw["sample"]) != set(meta["sample"]):
        raise ValueError("GSE149614 crosswalk sample IDs do not match metadata samples")

    mismatches: list[str] = []
    celltypes = ["B", "Endothelial", "Fibroblast", "Hepatocyte", "Myeloid", "T/NK"]
    for _, row in cw.iterrows():
        sub = meta[meta["sample"] == row["sample"]]
        if len(sub) != int(row["n_cells"]):
            mismatches.append(f"{row['sample']} n_cells: {len(sub)} vs {row['n_cells']}")
        if str(sub["patient"].iloc[0]) != row["patient"] or str(sub["site"].iloc[0]) != row["site"]:
            mismatches.append(f"{row['sample']} patient/site mismatch")
        for ct in celltypes:
            obs_n = int((sub["celltype"] == ct).sum())
            if obs_n != int(row[ct]):
                mismatches.append(f"{row['sample']} {ct}: {obs_n} vs {row[ct]}")
    if mismatches:
        raise ValueError(f"Crosswalk/metadata mismatch: {mismatches[:5]}")

    ens = json.loads(ensembl_path.read_text(encoding="utf-8"))
    ens_items = ens.get("items") or []
    ens_symbols = [str(item.get("symbol") or "") for item in ens_items]
    if len(ens_items) != len(genes) or set(ens_symbols) != set(genes):
        raise ValueError("Ensembl mapping file does not cover exact 54 panel symbols")
    if not all(item.get("mapping_status") == "MAPPED" and item.get("ensembl_gene_id") for item in ens_items):
        raise ValueError("Ensembl mapping file contains unmapped gene entries")

    patient_clinical = {
        str(pat): {
            "stage": str(grp["stage"].iloc[0]),
            "virus": str(grp["virus"].iloc[0]) or "non_viral_or_unspecified",
            "sites": sorted(set(grp["site"].tolist())),
            "n_samples": int(len(grp)),
            "n_cells": int(grp["n_cells"].astype(int).sum()),
        }
        for pat, grp in cw.groupby("patient")
    }
    return {
        "crosswalk_file": {
            "name": crosswalk_path.name,
            "bytes": crosswalk_path.stat().st_size,
            "sha256": sha256_file(crosswalk_path),
            "rows": len(cw),
            "exact_cell_and_celltype_match": True,
        },
        "ensembl_mapping_file": {
            "name": ensembl_path.name,
            "bytes": ensembl_path.stat().st_size,
            "sha256": sha256_file(ensembl_path),
            "mapped_symbols": len(ens_items),
            "assembly": ens.get("assembly"),
            "all_panel_genes_mapped": True,
        },
        "patient_summary": patient_clinical,
    }


def _stream_gse149614_counts(
    count_path: Path,
    expected_cells: list[str],
    genes: list[str],
) -> tuple[np.ndarray, np.ndarray, int, int, int]:
    """Stream gene-by-cell count TSV.gz, extracting only panel rows and library UMI sums."""
    loc = {gene: idx for idx, gene in enumerate(genes)}
    found = {gene: 0 for gene in genes}
    marker_counts = np.zeros((len(genes), len(expected_cells)), dtype=np.int32)
    total_umi = np.zeros(len(expected_cells), dtype=np.int64)
    n_genes = 0
    unique_genes: set[str] = set()
    invalid_rows = 0
    n_cells = len(expected_cells)

    with gzip.open(count_path, "rb") as fh:
        header = fh.readline().rstrip(b"\r\n").decode("utf-8").split("\t")
        if len(header) != len(set(header)):
            raise ValueError("Duplicate barcodes in count matrix header")
        if header != expected_cells:
            raise ValueError("Count header barcode sequence differs from metadata Cell order")

        for raw_line in fh:
            raw_gene, sep, raw_payload = raw_line.rstrip(b"\r\n").partition(b"\t")
            if not sep:
                raise ValueError(f"Malformed matrix row starting with {raw_gene!r}")
            gene = raw_gene.decode("utf-8")
            n_genes += 1
            unique_genes.add(gene)
            payload_str = raw_payload.decode("ascii")

            if (
                b"." not in raw_payload
                and b"-" not in raw_payload
                and b"e" not in raw_payload
                and b"E" not in raw_payload
            ):
                ints = np.fromstring(payload_str, sep="\t", dtype=np.int64)
                if ints.size != n_cells:
                    # Fallback to float validator to capture exact malformed row count.
                    vals = np.fromstring(payload_str, sep="\t", dtype=np.float64)
                    if vals.size != n_cells:
                        raise ValueError(f"Row {gene} column count {vals.size} != {n_cells}")
                    invalid_rows += 1
                    ints = vals.astype(np.int64)
            else:
                vals = np.fromstring(payload_str, sep="\t", dtype=np.float64)
                if vals.size != n_cells:
                    raise ValueError(f"Row {gene} column count {vals.size} != {n_cells}")
                if not np.isfinite(vals).all() or (vals < 0).any() or np.any(vals != np.floor(vals)):
                    invalid_rows += 1
                ints = vals.astype(np.int64)

            total_umi += ints
            if gene in found:
                found[gene] += 1
                marker_counts[loc[gene]] = ints.astype(np.int32)

    if any(cnt != 1 for cnt in found.values()):
        raise ValueError(f"Non-unique marker gene occurrence: {found}")
    if invalid_rows:
        raise ValueError(f"Found {invalid_rows} rows with invalid non-integer/negative counts")
    if np.any(total_umi <= 0):
        raise ValueError("Detected zero-UMI cell column in count matrix")
    return marker_counts, total_umi, n_genes, len(unique_genes), invalid_rows


def _summarize_patient_and_site(
    mat: np.ndarray,
    logmat: np.ndarray,
    expected_mask: np.ndarray,
    other_mask: np.ndarray,
    patients: np.ndarray,
    sites: np.ndarray,
) -> dict[str, Any]:
    """Compute overall, patient-level (>=20 cells each), site-level, and Tumor+Normal metrics."""
    overall = panel_detection_metrics(mat, logmat, expected_mask, other_mask)

    patient_rows = []
    for pat in sorted(set(patients)):
        base = patients == pat
        ex = base & expected_mask
        ot = base & other_mask
        if ex.sum() >= 20 and ot.sum() >= 20:
            row = panel_detection_metrics(mat, logmat, ex, ot)
            patient_rows.append(
                {
                    "patient": str(pat),
                    "expected_n": int(ex.sum()),
                    "other_n": int(ot.sum()),
                    "positive_direction": bool(
                        row["expected_detection_pct"] > row["other_detection_pct"]
                    ),
                    **row,
                }
            )

    exp_pats = [r["expected_detection_pct"] for r in patient_rows]
    site_rows: dict[str, Any] = {}
    patient_by_site: dict[str, Any] = {}
    for site in sorted(set(sites)):
        base = sites == site
        ex = base & expected_mask
        ot = base & other_mask
        if ex.sum() >= 20 and ot.sum() >= 20:
            site_rows[str(site)] = {
                "expected_n": int(ex.sum()),
                "other_n": int(ot.sum()),
                **panel_detection_metrics(mat, logmat, ex, ot),
            }
        site_pats = []
        for pat in sorted(set(patients)):
            pm = base & (patients == pat)
            p_ex = pm & expected_mask
            p_ot = pm & other_mask
            if p_ex.sum() >= 20 and p_ot.sum() >= 20:
                prow = panel_detection_metrics(mat, logmat, p_ex, p_ot)
                site_pats.append(
                    {
                        "patient": str(pat),
                        "expected_n": int(p_ex.sum()),
                        "other_n": int(p_ot.sum()),
                        "positive_direction": bool(
                            prow["expected_detection_pct"] > prow["other_detection_pct"]
                        ),
                        **prow,
                    }
                )
        if site_pats:
            svals = [r["expected_detection_pct"] for r in site_pats]
            patient_by_site[str(site)] = {
                "eligible_n20": len(site_pats),
                "direction_positive_n": sum(r["positive_direction"] for r in site_pats),
                "median_pct": round(float(np.median(svals)), 4),
                "q1_pct": round(float(np.percentile(svals, 25)), 4),
                "q3_pct": round(float(np.percentile(svals, 75)), 4),
            }

    tn_base = np.isin(sites, ["Tumor", "Normal"])
    tn_ex = tn_base & expected_mask
    tn_ot = tn_base & other_mask
    tn_summary = (
        {
            "expected_n": int(tn_ex.sum()),
            "other_n": int(tn_ot.sum()),
            **panel_detection_metrics(mat, logmat, tn_ex, tn_ot),
        }
        if tn_ex.sum() >= 20 and tn_ot.sum() >= 20
        else None
    )

    tn_pat_pos = 0
    tn_pat_n = 0
    for pat in sorted(set(patients)):
        base = tn_base & (patients == pat)
        ex = base & expected_mask
        ot = base & other_mask
        if ex.sum() >= 20 and ot.sum() >= 20:
            tn_pat_n += 1
            if np.mean(mat[:, ex]) > np.mean(mat[:, ot]):
                tn_pat_pos += 1

    return {
        "n_expected": int(expected_mask.sum()),
        "n_other": int(other_mask.sum()),
        **overall,
        "patient_eligible_n20": len(patient_rows),
        "patient_direction_positive_n": sum(r["positive_direction"] for r in patient_rows),
        "patient_median_pct": round(float(np.median(exp_pats)), 4) if exp_pats else None,
        "patient_q1_pct": round(float(np.percentile(exp_pats, 25)), 4) if exp_pats else None,
        "patient_q3_pct": round(float(np.percentile(exp_pats, 75)), 4) if exp_pats else None,
        "patient_results": patient_rows,
        "site_results": site_rows,
        "patient_results_by_site": patient_by_site,
        "tumor_plus_normal": tn_summary,
        "tumor_plus_normal_patient_dir": f"{tn_pat_pos}/{tn_pat_n}",
    }


def _analyze_tnk_subclusters(
    meta: pd.DataFrame,
    detected: np.ndarray,
    genes: list[str],
    min_cells: int = 50,
) -> list[dict[str, Any]]:
    """Quantify T_cell, NK, and Treg markers inside anonymous res.3 T/NK subclusters."""
    loc = {g: i for i, g in enumerate(genes)}
    tnk_mask = (meta["celltype"] == "T/NK").to_numpy()
    res3 = meta["res.3"].astype(str).to_numpy()
    sub_counts = pd.Series(res3[tnk_mask]).value_counts()

    rows = []
    for cid, cnt in sub_counts.items():
        if int(cnt) < min_cells:
            continue
        cmask = tnk_mask & (res3 == cid)
        t_idx = [loc[g] for g in PANELS["T_cell"]]
        nk_idx = [loc[g] for g in PANELS["NK"]]
        tr_idx = [loc[g] for g in PANELS["Treg"]]
        rows.append(
            {
                "res3_cluster": str(cid),
                "tnk_cells": int(cnt),
                "total_cells_in_res3": int((res3 == cid).sum()),
                "t_panel_pct": round(float(np.mean(detected[t_idx][:, cmask]) * 100.0), 2),
                "nk_panel_pct": round(float(np.mean(detected[nk_idx][:, cmask]) * 100.0), 2),
                "treg_panel_pct": round(float(np.mean(detected[tr_idx][:, cmask]) * 100.0), 2),
                "CD3D_pct": round(float(np.mean(detected[loc["CD3D"], cmask]) * 100.0), 2),
                "TRAC_pct": round(float(np.mean(detected[loc["TRAC"], cmask]) * 100.0), 2),
                "CD8A_pct": round(float(np.mean(detected[loc["CD8A"], cmask]) * 100.0), 2),
                "NKG7_pct": round(float(np.mean(detected[loc["NKG7"], cmask]) * 100.0), 2),
                "KLRF1_pct": round(float(np.mean(detected[loc["KLRF1"], cmask]) * 100.0), 2),
                "FOXP3_pct": round(float(np.mean(detected[loc["FOXP3"], cmask]) * 100.0), 2),
                "patients_ge20": int((pd.Series(meta.loc[cmask, "patient"]).value_counts() >= 20).sum()),
            }
        )
    return sorted(rows, key=lambda r: -r["tnk_cells"])


def run_gse149614_reproduction(ref_dir: Path, output_path: Path) -> dict[str, Any]:
    """Execute full GSE149614 reference verification and write reproduced summary JSON."""
    t0 = time.perf_counter()
    meta_path = ref_dir / "GSE149614_HCC.metadata.updated.txt.gz"
    count_path = ref_dir / "GSE149614_HCC.scRNAseq.S71915.count.txt.gz"
    meta = pd.read_csv(meta_path, sep="\t", compression="gzip", dtype=str)

    required_cols = {"Cell", "sample", "site", "patient", "celltype", "res.3"}
    if not required_cols.issubset(meta.columns):
        raise ValueError(f"Missing required metadata columns: {required_cols - set(meta.columns)}")
    if not meta["Cell"].is_unique:
        raise ValueError("Duplicate Cell identifiers in GSE149614 metadata")
    if (meta.groupby("sample")["patient"].nunique() != 1).any():
        raise ValueError("Sample maps to multiple patients")
    if (meta.groupby("sample")["site"].nunique() != 1).any():
        raise ValueError("Sample maps to multiple sites")

    cells = meta["Cell"].astype(str).tolist()
    genes = ordered_panel_genes()
    marker_counts, total_umi, n_genes, n_unique_genes, invalid_rows = _stream_gse149614_counts(
        count_path, cells, genes
    )

    detected = marker_counts > 0
    lognorm = np.log1p((marker_counts.astype(np.float64) / total_umi[None, :]) * 10000.0)
    loc = {g: i for i, g in enumerate(genes)}
    labels = meta["celltype"].to_numpy()
    patients = meta["patient"].to_numpy()
    sites = meta["site"].to_numpy()

    marker_stats = {}
    for pname, panel_genes in PANELS.items():
        if pname not in EXPECTED_GSE149614_LABEL:
            continue
        idx = np.array([loc[g] for g in panel_genes])
        expected_label = EXPECTED_GSE149614_LABEL[pname]
        ex_mask = labels == expected_label
        ot_mask = ~ex_mask
        marker_stats[pname] = {
            "expected_celltype": expected_label,
            "marker_genes": panel_genes,
            **_summarize_patient_and_site(detected[idx], lognorm[idx], ex_mask, ot_mask, patients, sites),
        }

    support = verify_reference_support_files(ref_dir, meta, genes)
    file_info = {}
    for p in (meta_path, count_path):
        digest = sha256_file(p)
        expected = EXPECTED_SHA256.get(p.name)
        file_info[p.name] = {
            "bytes": p.stat().st_size,
            "sha256": digest,
            "expected_sha256": expected,
            "sha256_match": (digest == expected) if expected else None,
        }
        if expected and digest != expected:
            raise ValueError(f"Checksum mismatch for {p.name}: expected {expected}, got {digest}")

    tnk_subclusters = _analyze_tnk_subclusters(meta, detected, genes)
    payload = {
        "source": "NCBI GEO GSE149614 processed count matrix + updated metadata",
        "software": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "files": file_info,
        "support_files": support,
        "metadata": {
            "rows": len(meta),
            "columns": meta.columns.tolist(),
            "samples_n": int(meta["sample"].nunique()),
            "patients_n": int(meta["patient"].nunique()),
            "sites_n": int(meta["site"].nunique()),
            "res3_clusters_n": int(meta["res.3"].nunique()),
            "site_cell_counts": {str(k): int(v) for k, v in meta["site"].value_counts().items()},
            "celltype_counts": {str(k): int(v) for k, v in meta["celltype"].value_counts().items()},
        },
        "count_matrix": {
            "gene_rows": n_genes,
            "unique_gene_symbols": n_unique_genes,
            "cell_columns": len(cells),
            "marker_genes_unique_present": len(genes),
            "invalid_rows": invalid_rows,
            "min_total_umi": int(total_umi.min()),
            "median_total_umi": float(np.median(total_umi)),
            "max_total_umi": int(total_umi.max()),
        },
        "marker_statistics": marker_stats,
        "tnk_res3_subclusters_ge50": tnk_subclusters,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--reference-dir",
        type=Path,
        default=Path("data/processed/experiments/hcc_reference_gse149614_v1"),
    )
    ap.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed/experiments/hcc_reference_gse149614_v1/gse149614_reproduced_summary.json"),
    )
    args = ap.parse_args()
    out = run_gse149614_reproduction(args.reference_dir, args.output)
    print(f"GSE149614 reproduced in {out['elapsed_seconds']}s -> {args.output}")
    for k, s in out["marker_statistics"].items():
        tn = s["tumor_plus_normal"]
        print(
            f"  {k:16s} | all: {s['expected_detection_pct']:5.2f}% vs {s['other_detection_pct']:5.2f}% "
            f"(pat {s['patient_direction_positive_n']}/{s['patient_eligible_n20']}) "
            f"| T+N: {tn['expected_detection_pct']:5.2f}% vs {tn['other_detection_pct']:5.2f}% "
            f"(pat {s['tumor_plus_normal_patient_dir']})"
        )
    print(f"T/NK res.3 subclusters >=50 cells: {len(out['tnk_res3_subclusters_ge50'])}")


if __name__ == "__main__":
    main()
