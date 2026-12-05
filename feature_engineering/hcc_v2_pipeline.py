"""Generate patient-balanced, tumor-only HCC feature candidates (GSE156625).

This opt-in implementation reads the immutable full-gene raw-count
reconstruction and the author's cell-cluster/sample annotations, validates
their barcode order, and writes an isolated v2 package. It does not create
clinical labels or a training table.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from feature_engineering.biological_features.gene_embedding import load_gene2vec_txt
from feature_engineering.biological_features.pathway import load_gmt
from feature_engineering.biological_features.safety import calculate_safety_score
from feature_engineering.biological_features.target_activity import top_expressing_populations
from feature_engineering.feature_builder import build_features
from feature_engineering.feature_schema import FEATURE_ORDER, FEATURE_SCHEMA

GENERATOR_VERSION = "hcc_v2_pipeline/1.0"
TARGET_SUM = 10_000.0
EXPRESSION_THRESHOLD = 0.0
CHUNK_ROWS = 2048

# Complete source-defined mapping for the 29 HCC Louvain clusters in Sharma
# et al. 2020, Table S2/Fig. 1B. These names are never inferred from IDs.
CLUSTER_LINEAGES: dict[int, str] = {
    **{i: "hepatocyte" for i in (7, 11, 14, 16, 20, 21, 25)},
    **{i: "CD4 T-helper" for i in (0, 5, 23)},
    **{i: "NK/NKT" for i in (1, 9, 15, 22)},
    **{i: "endothelial" for i in (2, 6, 17, 26, 27)},
    **{i: "myeloid" for i in (8, 10, 19)},
    **{i: "CD8 cytotoxic T" for i in (3, 4)},
    12: "Treg",
    13: "fibroblast",
    18: "B cell",
    24: "bi-potent progenitor",
    28: "mast cell",
}


def log_normalize_counts(counts: np.ndarray, total_counts: np.ndarray,
                         target_sum: float = TARGET_SUM) -> np.ndarray:
    """Scanpy-compatible per-cell total normalization followed by natural log1p."""
    x = np.asarray(counts, dtype=np.float64)
    totals = np.asarray(total_counts, dtype=np.float64).reshape(-1)
    if x.ndim != 2 or x.shape[0] != totals.size:
        raise ValueError("counts must be a 2D cells-by-genes matrix matching total_counts")
    if not np.isfinite(x).all() or not np.isfinite(totals).all() or (x < 0).any():
        raise ValueError("counts and total_counts must be finite and nonnegative")
    if (totals <= 0).any() or target_sum <= 0:
        raise ValueError("cell totals and target_sum must be positive")
    return np.log1p(x * (target_sum / totals[:, None]))


def validate_patient_tissue_metadata(obs) -> tuple[list[str], np.ndarray, np.ndarray]:
    """Return HCC patient groups and explicit tumor/adjacent-normal masks."""
    required = {"patientno", "patient_tumorsection", "patient_id", "NormalvsTumor"}
    missing = required - set(obs.columns)
    if missing:
        raise ValueError(f"missing HCC provenance columns: {sorted(missing)}")
    groups = obs["patientno"].astype(str).to_numpy()
    tissue = obs["NormalvsTumor"].astype(str).to_numpy()
    if np.isin(groups, ("", "nan", "None")).any() or np.isin(tissue, ("", "nan", "None")).any():
        raise ValueError("patient or tissue labels contain missing values")
    patients = sorted(set(groups) - {"HN1"}, key=lambda x: int(x[1:]))
    tumor = (tissue == "T") & np.isin(groups, patients)
    adjacent = (tissue == "N") & np.isin(groups, patients)
    if len(patients) != 14 or not tumor.any() or not adjacent.any():
        raise ValueError("expected 14 HCC patient groups with tumor and adjacent-normal cells")
    for patient in patients:
        p = groups == patient
        if not np.any(p & (tissue == "T")) or not np.any(p & (tissue == "N")):
            raise ValueError(f"patient {patient} lacks a tumor or adjacent-normal group")
    if np.any(tumor & adjacent) or np.any((groups == "HN1") & (tumor | adjacent)):
        raise ValueError("tissue masks overlap or include the separate HN1 healthy donor")
    return patients, tumor, adjacent


def mean_patient_features(patient_rows: list[dict]) -> dict[str, float]:
    """Equal-weight finite patient means; missing inputs are not imputed."""
    if not patient_rows:
        raise ValueError("no patient feature rows are available")
    out: dict[str, float] = {}
    for name in FEATURE_ORDER:
        values = [float(row["features"][name]) for row in patient_rows]
        if not all(math.isfinite(value) for value in values):
            out[name] = float("nan")
        else:
            out[name] = float(np.mean(values))
    return out


def mean_patient_safety(patient_safety_rows: list[dict]) -> float:
    """Equal-weight safety mean across all paired HCC patients; no imputation."""
    if not patient_safety_rows:
        return float("nan")
    values = [float(row["safety_score"]) for row in patient_safety_rows]
    if not all(math.isfinite(value) for value in values):
        return float("nan")
    return float(np.mean(values))


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _write_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, indent=2, allow_nan=True) + "\n", encoding="utf-8")


def generate(raw_counts_path: str, annotated_path: str, pair_store_path: str,
             embeddings_path: str, pathways_path: str, out_dir: str,
             clinical_labels_path: str = "docs/target_universe/clinical_four_indication_draft_v3.csv") -> dict:
    import anndata as ad
    import pandas as pd
    from scipy import sparse

    raw_path, anno_path = Path(raw_counts_path), Path(annotated_path)
    pair_path, emb_path, gmt_path, clinical_path = map(
        Path, (pair_store_path, embeddings_path, pathways_path, clinical_labels_path)
    )
    output = Path(out_dir)
    for p in (raw_path, anno_path, pair_path, emb_path, gmt_path, clinical_path):
        if not p.is_file():
            raise FileNotFoundError(p)
    raw = ad.read_h5ad(raw_path, backed="r")
    anno = ad.read_h5ad(anno_path, backed="r")
    try:
        if raw.shape[0] != anno.shape[0] or not np.array_equal(raw.obs_names, anno.obs_names):
            raise ValueError("raw-count and annotation barcode order must match exactly")
        if "gene_symbol" not in raw.var:
            raise ValueError("raw-count reconstruction lacks gene_symbol annotations")
        symbols = raw.var["gene_symbol"].astype(str).str.upper().to_numpy()
        pairs = json.loads(pair_path.read_text(encoding="utf-8"))["rows"]
        clinical = pd.read_csv(clinical_path)
        clinical_hcc = clinical[clinical["indication_scope"] == "in-scope:liver-HCC"]
        clinical_targets = sorted(set(clinical_hcc["target1"].astype(str).str.upper()) |
                                  set(clinical_hcc["target2"].astype(str).str.upper()))
        candidate_targets = {str(g).upper() for r in pairs for g in (r["target1"], r["target2"])}
        targets = sorted(candidate_targets | set(clinical_targets))
        gene_indices: dict[str, int] = {}
        for target in targets:
            ix = np.flatnonzero(symbols == target)
            if ix.size != 1:
                raise ValueError(f"target {target} must map to exactly one gene; found {ix.size}")
            gene_indices[target] = int(ix[0])

        obs = anno.obs.copy()
        patients, tumor_mask, adjacent_mask = validate_patient_tissue_metadata(obs)
        if "louvain" not in obs:
            raise ValueError("source Louvain cluster annotations are missing")
        cluster_labels = obs["louvain"].astype(str).to_numpy()
        cluster_ints = {int(c) for c in np.unique(cluster_labels)}
        if cluster_ints != set(CLUSTER_LINEAGES):
            raise ValueError("source Louvain IDs do not exactly match the published 0–28 lineage map")

        # Read sparse row blocks. Only target columns are materialized; no
        # full dense gene matrix is created or written.
        n = raw.shape[0]
        target_counts = np.zeros((n, len(targets)), dtype=np.float64)
        library_totals = np.zeros(n, dtype=np.float64)
        target_col = {target: j for j, target in enumerate(targets)}
        for start in range(0, n, CHUNK_ROWS):
            stop = min(n, start + CHUNK_ROWS)
            block = raw.X[start:stop, :]
            if not sparse.issparse(block):
                block = sparse.csr_matrix(block)
            library_totals[start:stop] = np.asarray(block.sum(axis=1)).reshape(-1)
            selected = block[:, [gene_indices[t] for t in targets]]
            target_counts[start:stop, :] = selected.toarray()
        expression = log_normalize_counts(target_counts, library_totals)
        expr_by_gene = {target: expression[:, col] for target, col in target_col.items()}
        patient_labels = obs["patientno"].astype(str).to_numpy()
        tissue_labels = obs["NormalvsTumor"].astype(str).to_numpy()
        pathway_sets, embeddings = load_gmt(str(gmt_path)), load_gene2vec_txt(str(emb_path))

        # Validate source sample map: 58 biological sections/libraries =
        # 43 tumor + 14 adjacent normal + one separate healthy donor.
        crosswalk = obs[["patient_id", "patient_tumorsection", "patientno", "NormalvsTumor", "PNC", "PIC", "ViralvsNonViral"]].copy()
        crosswalk["cell_count"] = 1
        crosswalk = crosswalk.groupby(
            ["patient_id", "patient_tumorsection", "patientno", "NormalvsTumor", "PNC", "PIC", "ViralvsNonViral"],
            dropna=False, as_index=False,
        )["cell_count"].sum()
        if len(crosswalk) != 58 or crosswalk["patient_id"].nunique() != 58 or crosswalk["patient_tumorsection"].nunique() != 58:
            raise ValueError("expected 58 unique source section/library records")
        section_types = Counter(
            "healthy_donor" if str(r.patientno) == "HN1" else ("adjacent_normal" if str(r.NormalvsTumor) == "N" else "tumor")
            for r in crosswalk.itertuples(index=False)
        )
        if section_types != Counter({"tumor": 43, "adjacent_normal": 14, "healthy_donor": 1}):
            raise ValueError(f"source tissue crosswalk has unexpected section counts: {section_types}")

        patient_records: list[dict] = []
        patient_safety_records: list[dict] = []
        patient_exclusions: list[dict] = []
        store_rows: list[dict] = []
        for pair in pairs:
            t1, t2 = str(pair["target1"]).upper(), str(pair["target2"]).upper()
            e1, e2 = expr_by_gene[t1], expr_by_gene[t2]
            top = sorted(set(top_expressing_populations(e1[tumor_mask], cluster_labels[tumor_mask], 2)) |
                         set(top_expressing_populations(e2[tumor_mask], cluster_labels[tumor_mask], 2)), key=int)
            selected_tumor = tumor_mask & np.isin(cluster_labels, top)
            row_start = len(patient_records)
            safety_start = len(patient_safety_records)
            exclusion_start = len(patient_exclusions)
            for patient in patients:
                patient_tumor = (patient_labels == patient) & (tissue_labels == "T")
                patient_adjacent = (patient_labels == patient) & (tissue_labels == "N")
                tumor_mean1, normal_mean1 = float(np.mean(e1[patient_tumor])), float(np.mean(e1[patient_adjacent]))
                tumor_mean2, normal_mean2 = float(np.mean(e2[patient_tumor])), float(np.mean(e2[patient_adjacent]))
                safe = calculate_safety_score(tumor_mean1, normal_mean1, tumor_mean2, normal_mean2)
                patient_safety_records.append({
                    "target1": t1, "target2": t2, "patientno": patient,
                    "tumor_cells": int(patient_tumor.sum()), "adjacent_normal_cells": int(patient_adjacent.sum()),
                    "expr_tumor_1": tumor_mean1, "expr_adjacent_1": normal_mean1,
                    "expr_tumor_2": tumor_mean2, "expr_adjacent_2": normal_mean2,
                    "safety_score": safe.value, "safety_status": safe.status,
                })
                use = patient_tumor & np.isin(cluster_labels, top)
                if int(use.sum()) < 3:
                    patient_exclusions.append({
                        "target1": t1, "target2": t2, "patientno": patient,
                        "reason": "fewer than 3 tumor cells in selected source populations",
                        "tumor_cells_selected": int(use.sum()), "minimum_cells": 3,
                    })
                    continue
                built = build_features(
                    t1, t2, e1[use], e2[use],
                    tumor_mean1, normal_mean1, tumor_mean2, normal_mean2,
                    pathways=pathway_sets, embeddings=embeddings, threshold=EXPRESSION_THRESHOLD,
                )
                patient_records.append({
                    "target1": t1, "target2": t2, "patientno": patient,
                    "tumor_cells_selected": int(use.sum()),
                    "tumor_cells_for_safety": int(patient_tumor.sum()),
                    "adjacent_normal_cells_for_safety": int(patient_adjacent.sum()),
                    "selected_clusters": top,
                    "features": built["features"],
                    "safety_status": built["safety_status"],
                })
            patient_rows = patient_records[row_start:]
            if not patient_rows:
                raise ValueError(f"{t1}-{t2}: no patient group has enough selected tumor cells")
            aggregate = mean_patient_features(patient_rows)
            aggregate["safety_score"] = mean_patient_safety(patient_safety_records[safety_start:])
            finite = all(math.isfinite(aggregate[k]) for k in FEATURE_ORDER)
            lineages = sorted({CLUSTER_LINEAGES[int(c)] for c in top})
            store_rows.append({
                "target1": t1, "target2": t2, "tumor": "HCC", "features": aggregate,
                "missing_features": [] if finite else [k for k in FEATURE_ORDER if not math.isfinite(aggregate[k])],
                "feature_status": "complete" if finite else "incomplete",
                "readiness_status": (
                    "review_required_patient_group_coverage"
                    if len(patient_rows) < len(patients)
                    else "feature_candidate_only_no_training_table"
                ),
                "provenance": {
                    "dataset": "GSE156625", "matrix": str(raw_path),
                    "generator": GENERATOR_VERSION, "normalization": "per-cell total=10,000 then natural log1p",
                    "tumor_selector": "NormalvsTumor == T; patientno in P1–P11,P13–P15",
                    "safety_reference_selector": "NormalvsTumor == N and patientno equals the matched HCC patient; HN1 excluded",
                    "population_column": "author_louvain", "selected_clusters": top,
                    "selected_lineages": lineages, "patient_group_column": "patientno",
                    "patients_contributing": [r["patientno"] for r in patient_rows],
                    "patient_count": len(patient_rows), "patient_count_expected": len(patients),
                    "patients_with_feature_values": [r["patientno"] for r in patient_rows],
                    "patients_excluded_for_population_coverage": [
                        x["patientno"] for x in patient_exclusions[exclusion_start:]
                    ],
                    "safety_reference_patients": [x["patientno"] for x in patient_safety_records[safety_start:]],
                    "safety_reference_patient_count": len(patient_safety_records[safety_start:]),
                    "patient_aggregation": "arithmetic mean of per-patient feature values; no patient imputation",
                    "threshold": EXPRESSION_THRESHOLD, "cells_used_tumor": int(selected_tumor.sum()),
                    "pathway_source": str(gmt_path), "embedding_source": str(emb_path),
                    "safety_reference": "matched adjacent liver per HCC patient; healthy HN1 donor not pooled",
                },
            })

        output.mkdir(parents=True, exist_ok=True)
        crosswalk.to_csv(output / "sample_patient_crosswalk.csv", index=False)
        canonical = ad.read_h5ad(
            "data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad",
            backed="r",
        )
        try:
            canonical_symbols = set(canonical.var["gene_symbol"].dropna().astype(str).str.upper())
        finally:
            canonical.file.close()
        pd.DataFrame([{"target": t, "from_feature_candidate_store": t in candidate_targets,
                       "in_hcc_clinical_records": t in clinical_targets,
                       "clinical_record_occurrences": int((clinical_hcc["target1"].astype(str).str.upper().eq(t) |
                                                            clinical_hcc["target2"].astype(str).str.upper().eq(t)).sum()),
                       "raw_count_gene_symbol_matches": 1, "raw_count_var_index": gene_indices[t],
                       "retained_in_canonical_2000_hvg": t in canonical_symbols}
                      for t in targets]).to_csv(output / "target_gene_coverage.csv", index=False)
        pd.DataFrame([{"cluster_id": c, "lineage": CLUSTER_LINEAGES[c],
                       "source": "Sharma et al. Cell 2020, Table S2/Fig. 1B, DOI 10.1016/j.cell.2020.08.040"}
                      for c in sorted(CLUSTER_LINEAGES)]).to_csv(output / "cluster_lineage_map.csv", index=False)
        pd.DataFrame([{"target1": r["target1"], "target2": r["target2"], "patientno": r["patientno"],
                       "tumor_cells_selected": r["tumor_cells_selected"],
                       "tumor_cells_for_safety": r["tumor_cells_for_safety"],
                       "adjacent_normal_cells_for_safety": r["adjacent_normal_cells_for_safety"],
                       **r["features"]} for r in patient_records]).to_csv(output / "patient_level_feature_values.csv", index=False)
        pd.DataFrame(patient_exclusions, columns=[
            "target1", "target2", "patientno", "reason", "tumor_cells_selected", "minimum_cells"
        ]).to_csv(output / "patient_exclusions.csv", index=False)
        pd.DataFrame(patient_safety_records).to_csv(output / "patient_safety_values.csv", index=False)
        _write_json(output / "feature_store.json", {
            "version": GENERATOR_VERSION, "created_utc": datetime.now(timezone.utc).isoformat(),
            "dataset": "GSE156625", "tumor": "HCC", "feature_order": FEATURE_ORDER,
            "feature_schema": FEATURE_SCHEMA, "rows": store_rows,
            "clinical_labels_attached": False,
            "feature_readiness": "review_required: patient-level population coverage varies by pair; exclusions are explicit",
            "training_readiness": "blocked: two eligible HCC target-pair groups have equal phase ranks",
        })
        config = {
            "generator": GENERATOR_VERSION,
            "expression_matrix": "raw reconstruction, sparse UMI counts; source object unmodified",
            "normalization": {"method": "per-cell library-size scaling", "target_sum": TARGET_SUM, "transform": "natural log1p"},
            "tissue_masks": {"tumor": "NormalvsTumor == T", "adjacent_normal": "NormalvsTumor == N and patientno != HN1", "healthy_donor": "HN1; excluded from tumor and adjacent reference"},
            "patient_group": "patientno", "patient_groups": patients,
            "population_map_source": "Sharma et al. 2020, Table S2/Fig. 1B, DOI 10.1016/j.cell.2020.08.040",
            "population_selection": "top two source Louvain clusters per target among tumor cells; union per pair",
            "patient_aggregation": "equal-weight arithmetic mean; no imputation",
            "safety_aggregation": "per-patient tumor versus matched adjacent-normal means; arithmetic mean across all 14 paired HCC patient groups; excludes HN1 healthy donor",
            "threshold": EXPRESSION_THRESHOLD, "chunk_rows": CHUNK_ROWS,
            "clinical_labels_attached": False,
        }
        _write_json(output / "preprocessing_config.json", config)
        missing = []
        for r in store_rows:
            for name in FEATURE_ORDER:
                if not math.isfinite(float(r["features"][name])):
                    missing.append({"target1": r["target1"], "target2": r["target2"], "feature": name, "status": "unavailable"})
        pd.DataFrame(missing, columns=["target1", "target2", "feature", "status"]).to_csv(output / "missingness.csv", index=False)
        inputs = {str(p): {"sha256": _sha256(p), "size_bytes": p.stat().st_size}
                  for p in (raw_path, anno_path, pair_path, emb_path, gmt_path, clinical_path)}
        # A manifest cannot hash itself without recursion; hash every other
        # artifact and record the manifest's own SHA separately in the report.
        files = [p for p in output.iterdir() if p.is_file() and p.name != "artifact_manifest.json"]
        manifest = {
            "generator": GENERATOR_VERSION, "python": platform.python_version(),
            "inputs": inputs, "outputs": {p.name: {"sha256": _sha256(p), "size_bytes": p.stat().st_size} for p in files},
            "counts": {"cells": n, "tumor_cells": int(tumor_mask.sum()),
                       "adjacent_normal_cells": int(adjacent_mask.sum()), "patient_groups": len(patients),
                       "specimens": len(crosswalk), "target_genes": len(targets), "pairs": len(store_rows),
                       "patient_feature_rows": len(patient_records), "patient_safety_rows": len(patient_safety_records),
                       "patient_pair_exclusions": len(patient_exclusions)},
            "normalization": config["normalization"],
            "readiness": {
                "feature": "REVIEW_REQUIRED",
                "feature_reason": "some target-pair selected populations are absent or too sparse in one or more patient groups; no coverage threshold was imputed",
                "training": "BLOCKED",
                "training_reason": "the two eligible HCC target-pair groups both have stage_rank 2; there are zero unequal-rank comparisons",
            },
            "note": "Feature candidates only; no clinical labels, pairwise training table, or model was generated.",
        }
        _write_json(output / "artifact_manifest.json", manifest)
        return manifest
    finally:
        raw.file.close()
        anno.file.close()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw-counts", default="data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad")
    ap.add_argument("--annotations", default="data/processed/hcc_logcounts.h5ad")
    ap.add_argument("--pairs", default="data/precomputed_features_hcc.json")
    ap.add_argument("--embeddings", default="data/embeddings/gene2vec_dim_200_iter_9.txt")
    ap.add_argument("--pathways", default="data/pathways/kegg_hsa_universe.gmt")
    ap.add_argument("--clinical-labels", default="docs/target_universe/clinical_four_indication_draft_v3.csv")
    ap.add_argument("--out", default="data/processed/hcc_v2")
    args = ap.parse_args()
    print(json.dumps(generate(args.raw_counts, args.annotations, args.pairs,
                              args.embeddings, args.pathways, args.out,
                              args.clinical_labels), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
