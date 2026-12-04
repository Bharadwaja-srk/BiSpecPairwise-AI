"""Offline feature-store builder (Phase 4).

Reads one processed tumor AnnData + a pairs CSV (target1,target2 columns),
computes the 11 BSPAI features per pair with grouped top-2 cell populations,
and writes a versioned JSON store. No fabrication: unavailable inputs yield
documented NaN/0.0 per feature_schema.py; every row carries provenance.

Usage (needs anndata; scanpy NOT required):
  python -m feature_engineering.build_feature_store \
    --h5ad data/processed/hnscc_raw.h5ad --tumor HNSCC \
    --dataset-id GSE164690 --pairs docs/target_universe/verified_pairs_inventory.csv \
    --embeddings data/embeddings/gene2vec_dim_200_iter_9.txt \
    --celltype-obs leiden --out data/precomputed_features.hnscc.json

Safety requires explicit, separate tissue-normal and tumor selectors plus a
reference type/source. PBL is not an acceptable normal-tissue reference.
Cluster identifiers remain annotation-review-required without a verified map.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import sys

GENERATOR_VERSION = "build_feature_store/1.2 (reference validation + source-status provenance)"


def log(msg: str) -> None:
    print(msg, flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--h5ad", required=True)
    ap.add_argument("--tumor", required=True)
    ap.add_argument("--dataset-id", required=True)
    ap.add_argument("--pairs", required=True)
    ap.add_argument("--embeddings", default=None)
    ap.add_argument("--pathways", default=None)
    ap.add_argument("--normal-obs", default=None,
                    help="normal selector as OBS_COLUMN:VALUE")
    ap.add_argument("--tumor-obs", default=None,
                    help="explicit tumor selector as OBS_COLUMN:VALUE; other cells are excluded from safety means")
    ap.add_argument("--normal-reference-type", choices=("adjacent_tissue", "matched_tissue"), default=None)
    ap.add_argument("--normal-reference-source", default=None,
                    help="source identifier for the tissue-normal reference")
    ap.add_argument("--celltype-obs", default="sample")
    ap.add_argument("--population-annotation-source", default=None,
                    help="source for the biological interpretation of the population labels")
    ap.add_argument("--alt-celltype-obs", default=None,
                    help="optional second obs column for P-B labeling-stability "
                         "diagnostics (flag only; never changes selection)")
    ap.add_argument("--threshold", type=float, default=0.0)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    import anndata as ad
    import numpy as np
    import pandas as pd

    from feature_engineering.biological_features.gene_embedding import load_gene2vec_txt
    from feature_engineering.biological_features.pathway import pathway_resource_provenance
    from feature_engineering.biological_features.target_activity import (
        compare_selections,
        rank_margins,
        top_expressing_populations,
    )
    from feature_engineering.feature_builder import build_features
    from feature_engineering.feature_schema import FEATURE_ORDER
    from feature_engineering.provenance import (
        population_annotation_status,
        resolve_normal_masks,
        validate_normal_reference_configuration,
    )

    adata = ad.read_h5ad(args.h5ad)
    log(f"loaded {args.h5ad}: {adata.shape}")
    pairs = pd.read_csv(args.pairs)
    log(f"pairs: {len(pairs)}")

    embeddings = load_gene2vec_txt(args.embeddings) if args.embeddings else None
    log(f"embeddings: {len(embeddings) if embeddings else 0} genes")
    pathways = None
    if args.pathways:
        from feature_engineering.biological_features.pathway import load_gmt

        pathways = load_gmt(args.pathways)
        pathway_source = pathway_resource_provenance(args.pathways, pathways)
        log(f"pathways: {len(pathways)} sets")
    else:
        pathway_source = pathway_resource_provenance(None, None)
        log("pathways: unavailable; fallback zeros are marked as unavailable, not observed overlap")

    alias_map = {"CD20": "MS4A1", "VSIR": "C10ORF54", "NECTIN4": "PVRL4"}
    obs_col = args.celltype_obs
    if obs_col not in adata.obs:
        print(f"ERROR: obs column {obs_col!r} missing (have {list(adata.obs.columns)[:8]})")
        return 2
    labels = np.asarray(adata.obs[obs_col].astype(str))
    try:
        normal_configuration = validate_normal_reference_configuration(
            args.normal_obs, args.tumor_obs, args.normal_reference_type,
            args.normal_reference_source,
        )
        tumor_mask, normal_mask, safety_reference = resolve_normal_masks(
            adata.obs, normal_configuration
        )
    except ValueError as exc:
        ap.error(str(exc))

    annotation = population_annotation_status(
        args.tumor, obs_col, args.population_annotation_source
    )
    is_hnscc = args.tumor.strip().upper() == "HNSCC"
    sample_selection = {
        "status": "review_required" if is_hnscc else "not_assessed",
        "filter_applied": False,
        "pbl_exclusion_status": "unverified" if is_hnscc else "not_applicable",
        "reason": (
            "no verified PBL/sample-fraction filter was applied; all input observations remain included"
            if is_hnscc else None
        ),
    }

    var = np.asarray(adata.var_names)
    gene_index = {g.strip().upper(): i for i, g in enumerate(var)}

    def resolve(symbol: str) -> str | None:
        s = symbol.strip().upper()
        if s in gene_index:
            return s
        a = alias_map.get(s)
        return a if a in gene_index else None

    def col_vec(g: str) -> np.ndarray:
        m = adata.X[:, gene_index[g]]
        return np.asarray(m.todense()).ravel() if hasattr(m, "todense") else np.asarray(m).ravel()

    def pop_mean(g: str, mask: np.ndarray) -> float:
        v = col_vec(g)[mask]
        v = v[~np.isnan(v)]
        return float(np.mean(v)) if v.size else float("nan")

    rows = []
    for _, pr in pairs.iterrows():
        t1, t2 = str(pr["target1"]).strip().upper(), str(pr["target2"]).strip().upper()
        g1, g2 = resolve(t1), resolve(t2)
        missing_pre = [g for g, r in ((t1, g1), (t2, g2)) if r is None]
        if g1 is None or g2 is None:
            feats = {k: float("nan") for k in FEATURE_ORDER}
            feats["pathway_similarity"] = 0.0
            feats["pathway_shared_count"] = 0.0
            rows.append({"target1": t1, "target2": t2, "tumor": args.tumor,
                         "features": feats, "missing_features": missing_pre,
                         "feature_status": "incomplete",
                         "readiness_status": "review_required" if (
                             annotation["status"] == "review_required" or sample_selection["status"] == "review_required"
                         ) else "feature_status_only",
                         "provenance": {
                             "reason": "target absent from matrix",
                             "dataset": args.dataset_id,
                             "matrix": args.h5ad,
                             "generator": GENERATOR_VERSION,
                             "population_column": obs_col,
                             "population_annotation": annotation,
                             "sample_selection": sample_selection,
                             "safety_reference": {**safety_reference, "score_status": "unavailable"},
                             "pathways": args.pathways,
                             "pathway_source": pathway_source,
                         }})
            continue
        e1, e2 = col_vec(g1), col_vec(g2)
        pops = sorted(set(top_expressing_populations(e1, labels, 2)) |
                      set(top_expressing_populations(e2, labels, 2)))
        # P-A: rank margins from the same means (diagnostic; selection above unchanged)
        margins = {"target1": rank_margins(e1, labels),
                   "target2": rank_margins(e2, labels)}
        # P-B: stability flag vs an alternative labeling when available
        alt_col = args.alt_celltype_obs
        if alt_col and alt_col in adata.obs:
            alt_labels = np.asarray(adata.obs[alt_col].astype(str))
            a1 = sorted(set(top_expressing_populations(e1, alt_labels, 2)))
            a2 = sorted(set(top_expressing_populations(e2, alt_labels, 2)))
            stability = {"target1": compare_selections(labels, alt_labels,
                                                       top_expressing_populations(e1, labels, 2), a1),
                         "target2": compare_selections(labels, alt_labels,
                                                       top_expressing_populations(e2, labels, 2), a2),
                         "alt_column": alt_col}
        else:
            stability = {"status": "unavailable (no alternative labeling)",
                         "differ": None}
        mask = np.array([l in pops for l in labels])
        se1, se2 = e1[mask], e2[mask]
        tm1 = tm2 = nm1 = nm2 = float("nan")
        if tumor_mask is not None and normal_mask is not None:
            tm1, nm1 = pop_mean(g1, tumor_mask), pop_mean(g1, normal_mask)
            tm2, nm2 = pop_mean(g2, tumor_mask), pop_mean(g2, normal_mask)
        out = build_features(t1, t2, se1, se2, tm1, nm1, tm2, nm2,
                             pathways=pathways,
                             embeddings=embeddings,
                             threshold=args.threshold)
        feats = out["features"]
        missing = [k for k, v in feats.items() if isinstance(v, float) and np.isnan(v)]
        if pathway_source["status"] != "loaded":
            missing.extend(("pathway_similarity", "pathway_shared_count"))
        missing = [name for name in FEATURE_ORDER if name in set(missing)]
        rows.append({"target1": t1, "target2": t2, "tumor": args.tumor,
                     "features": feats,
                     "missing_features": missing,
                     "feature_status": "complete" if not missing else "incomplete",
                     "readiness_status": "review_required" if (
                         annotation["status"] == "review_required" or sample_selection["status"] == "review_required"
                     ) else "feature_status_only",
                      "provenance": {
                          "dataset": args.dataset_id,
                          "matrix": args.h5ad,
                          "generator": GENERATOR_VERSION,
                          "populations": pops,
                          "population_column": obs_col,
                          "rank_margins": margins,
                          "label_stability": stability,
                          "cells_used": int(mask.sum()),
                         "threshold": args.threshold,
                         "safety_reference": {
                             **safety_reference,
                             "score_status": out["safety_status"],
                             "score_reason": out["safety_reason"],
                         },
                         "population_annotation": annotation,
                         "sample_selection": sample_selection,
                         "embeddings": args.embeddings,
                         "pathways": args.pathways,
                         "pathway_source": pathway_source,
                     }})
    store = {"version": GENERATOR_VERSION,
             "created": datetime.datetime.now(datetime.timezone.utc).isoformat(),
             "tumor": args.tumor, "dataset": args.dataset_id,
             "feature_order": FEATURE_ORDER,
             "pathway_sources": [pathway_source] if pathway_source["status"] == "loaded" else [],
             "population_annotation": annotation,
             "sample_selection": sample_selection,
             "safety_reference": safety_reference,
             "rows": rows}
    os.makedirs(os.path.dirname(os.path.abspath(args.out)) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(store, f)
    n_ok = sum(1 for r in rows if r["feature_status"] == "complete")
    log(f"wrote {args.out}: {len(rows)} rows, {n_ok} complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
