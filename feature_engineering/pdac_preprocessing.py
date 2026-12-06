"""PDAC source validation and target-preserving preprocessing.

This module does not download data or write anything at import time. The
preprocessing entry point accepts only an explicit sample manifest and writes
to a new, versioned output path. Gene identifiers stay as the matrix index;
symbols are retained as a separate annotation column.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
import platform
import argparse
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable, Sequence

PIPELINE_VERSION = "pdac-target-preserving/1.0"
DEFAULT_OUTPUT = Path("data/processed/experiments/pdac_target_preserving_v1/pdac_target_preserving.h5ad")
SAMPLE_POLICY = "primary_pre_treatment"


def parse_10x_feature_table(lines: Iterable[str]) -> list[dict[str, str]]:
    """Parse 10x features.tsv rows while preserving original IDs and symbols."""
    rows: list[dict[str, str]] = []
    for line_number, line in enumerate(lines, start=1):
        fields = line.rstrip("\r\n").split("\t")
        if not fields or not fields[0].strip():
            continue
        if len(fields) < 2 or not fields[1].strip():
            raise ValueError(f"10x feature row {line_number} has no gene symbol")
        rows.append({
            "gene_id": fields[0].strip(),
            "gene_symbol": fields[1].strip(),
            "feature_type": fields[2].strip() if len(fields) > 2 else "Gene Expression",
        })
    ids = [row["gene_id"] for row in rows]
    duplicates = sorted(gene_id for gene_id, count in Counter(ids).items() if count > 1)
    if duplicates:
        raise ValueError(f"duplicate gene identifiers in source feature table: {duplicates[:10]}")
    return rows


def read_target_symbols(csv_path: str | Path, symbol_column: str = "gene_symbol") -> list[str]:
    """Read the audited canonical target universe without inventing aliases."""
    path = Path(csv_path)
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or symbol_column not in reader.fieldnames:
            raise ValueError(f"target list must contain a {symbol_column!r} column")
        symbols = [
            (row.get(symbol_column) or "").strip().upper()
            for row in reader
            if (row.get(symbol_column) or "").strip()
        ]
    if not symbols:
        raise ValueError("target list contains no gene symbols")
    duplicates = sorted(symbol for symbol, count in Counter(symbols).items() if count > 1)
    if duplicates:
        raise ValueError(f"target list contains duplicate symbols: {duplicates}")
    return symbols


def inspect_target_coverage(
    features: Sequence[dict[str, str]], required_targets: Sequence[str]
) -> dict[str, Any]:
    """Report exact symbol coverage and ambiguous mappings in source metadata."""
    ids = [str(row.get("gene_id", "")).strip() for row in features]
    if any(not value for value in ids):
        raise ValueError("gene identifiers must be nonempty")
    duplicates = sorted(gene_id for gene_id, count in Counter(ids).items() if count > 1)
    if duplicates:
        raise ValueError(f"duplicate gene identifiers in source feature table: {duplicates[:10]}")
    by_symbol: dict[str, list[str]] = defaultdict(list)
    for row in features:
        symbol = str(row.get("gene_symbol", "")).strip().upper()
        if symbol:
            by_symbol[symbol].append(str(row["gene_id"]).strip())
    targets = [str(target).strip().upper() for target in required_targets]
    mapping = {symbol: by_symbol.get(symbol, []) for symbol in targets}
    missing = sorted(symbol for symbol, matches in mapping.items() if not matches)
    ambiguous = {symbol: matches for symbol, matches in mapping.items() if len(matches) > 1}
    resolved = {symbol: matches[0] for symbol, matches in mapping.items() if len(matches) == 1}
    return {
        "status": "complete" if not missing and not ambiguous else "incomplete",
        "required_count": len(targets),
        "uniquely_mapped_count": len(resolved),
        "missing_symbols": missing,
        "ambiguous_symbols": ambiguous,
        "symbol_to_gene_id": resolved,
        "gene_id_count": len(ids),
        "duplicate_gene_id_count": 0,
        "gene_symbol_count": len(by_symbol),
        "duplicate_symbol_count": sum(len(matches) > 1 for matches in by_symbol.values()),
        "evidence_scope": "feature metadata only; count values have not been scanned for nonzero expression",
    }


def target_and_hvg_mask(
    gene_ids: Sequence[str],
    gene_symbols: Sequence[str],
    hvg_flags: Sequence[bool],
    required_targets: Sequence[str],
) -> tuple[list[bool], dict[str, Any]]:
    """Select the union of HVGs and uniquely mapped required targets.

    Ambiguous target symbols retain every matching source feature but stay
    explicitly ambiguous in the returned audit; they are never collapsed.
    """
    if not (len(gene_ids) == len(gene_symbols) == len(hvg_flags)):
        raise ValueError("gene IDs, symbols, and HVG flags must have equal lengths")
    ids = [str(value).strip() for value in gene_ids]
    if any(not value for value in ids):
        raise ValueError("gene identifiers must be nonempty")
    duplicates = sorted(gene_id for gene_id, count in Counter(ids).items() if count > 1)
    if duplicates:
        raise ValueError(f"duplicate gene identifiers: {duplicates[:10]}")
    symbols = [str(value).strip().upper() for value in gene_symbols]
    targets = {str(value).strip().upper() for value in required_targets}
    by_symbol: dict[str, list[int]] = defaultdict(list)
    for index, symbol in enumerate(symbols):
        if symbol:
            by_symbol[symbol].append(index)
    missing = sorted(symbol for symbol in targets if symbol not in by_symbol)
    ambiguous = {
        symbol: [ids[index] for index in by_symbol[symbol]]
        for symbol in sorted(targets)
        if len(by_symbol.get(symbol, [])) > 1
    }
    target_indices = {index for symbol in targets for index in by_symbol.get(symbol, [])}
    selected = [bool(hvg_flags[index]) or index in target_indices for index in range(len(ids))]
    unique_retained = sorted(
        symbol for symbol in targets if len(by_symbol.get(symbol, [])) == 1
    )
    return selected, {
        "required_count": len(targets),
        "retained_unique_targets": unique_retained,
        "retained_unique_count": len(unique_retained),
        "missing_targets": missing,
        "ambiguous_targets": ambiguous,
        "hvg_count": sum(bool(flag) for flag in hvg_flags),
        "selected_gene_count": sum(selected),
        "selection_rule": "highly_variable OR exact canonical symbol in audited target list",
    }


_ORIGIN_VALUES = {"primary_pancreatic", "liver_metastasis"}
_TREATMENT_VALUES = {"pre_treatment", "post_treatment"}


def validate_sample_metadata(
    sample_ids: Sequence[str], rows: Sequence[dict[str, Any]]
) -> dict[str, Any]:
    """Validate a per-sample manifest; unknown values remain unresolved."""
    by_id: dict[str, dict[str, Any]] = {}
    duplicate_ids: set[str] = set()
    for row in rows:
        sample_id = str(row.get("sample_id", "")).strip()
        if not sample_id:
            continue
        if sample_id in by_id:
            duplicate_ids.add(sample_id)
        by_id[sample_id] = dict(row)

    expected = [str(value).strip() for value in sample_ids]
    missing_records = sorted(set(expected) - set(by_id))
    extra_records = sorted(set(by_id) - set(expected))
    unresolved: list[dict[str, str]] = []
    normalized: dict[str, dict[str, str]] = {}
    for sample_id in expected:
        row = by_id.get(sample_id)
        if row is None:
            continue
        patient_id = str(row.get("patient_id", "")).strip()
        geo_accession = str(row.get("geo_accession", "")).strip()
        origin = str(row.get("tissue_origin", "")).strip().lower()
        treatment = str(row.get("treatment_status", "")).strip().lower()
        source = str(row.get("metadata_source", "")).strip()
        problems = []
        if not patient_id:
            problems.append("patient_id missing")
        if not geo_accession:
            problems.append("geo_accession missing")
        if origin not in _ORIGIN_VALUES:
            problems.append("tissue_origin missing, ambiguous, or unsupported")
        if treatment not in _TREATMENT_VALUES:
            problems.append("treatment_status missing, ambiguous, or unsupported")
        if not source:
            problems.append("metadata_source missing")
        if problems:
            unresolved.append({"sample_id": sample_id, "reason": "; ".join(problems)})
        else:
            normalized[sample_id] = {
                "patient_id": patient_id,
                "geo_accession": geo_accession,
                "tissue_origin": origin,
                "treatment_status": treatment,
                "metadata_source": source,
            }
    if duplicate_ids:
        unresolved.extend({"sample_id": value, "reason": "duplicate sample_id"} for value in sorted(duplicate_ids))
    return {
        "status": "verified" if not (missing_records or extra_records or unresolved) else "review_required",
        "expected_sample_count": len(set(expected)),
        "classified_sample_count": len(normalized),
        "missing_records": missing_records,
        "extra_records": extra_records,
        "unresolved_samples": unresolved,
        "samples": normalized,
    }


def select_sample_ids(
    metadata_audit: dict[str, Any], policy: str = SAMPLE_POLICY
) -> dict[str, Any]:
    """Apply only a named, explicit sample policy after complete validation."""
    if policy != SAMPLE_POLICY:
        raise ValueError(f"unsupported PDAC sample policy: {policy}")
    if metadata_audit.get("status") != "verified":
        raise ValueError("PDAC sample metadata is incomplete or ambiguous; no samples were selected")
    samples = metadata_audit["samples"]
    selected = sorted(
        sample_id for sample_id, row in samples.items()
        if row["tissue_origin"] == "primary_pancreatic"
        and row["treatment_status"] == "pre_treatment"
    )
    if not selected:
        raise ValueError("primary pre-treatment sample policy selected no samples")
    return {
        "status": "selected",
        "policy": policy,
        "criteria": {
            "tissue_origin": "primary_pancreatic",
            "treatment_status": "pre_treatment",
        },
        "selected_sample_ids": selected,
        "excluded_sample_ids": sorted(set(samples) - set(selected)),
        "metadata_source_by_sample": {key: samples[key]["metadata_source"] for key in selected},
    }


def annotation_readiness(
    obs_columns: Sequence[str],
    annotation_column: str | None = None,
    annotation_source: str | None = None,
    *,
    verified: bool = False,
) -> dict[str, str | None]:
    """Do not treat sample IDs or cluster IDs as cell-type annotations."""
    columns = {str(value).strip().lower() for value in obs_columns}
    column = (annotation_column or "").strip()
    if column.lower() in {"sample", "sample_id", "patient_id", "leiden", "louvain", "cluster", "clusters"}:
        return {
            "status": "review_required",
            "column": column,
            "source": annotation_source,
            "reason": "sample IDs and cluster identifiers are not verified biological cell-type annotations",
        }
    if not column or column.lower() not in columns:
        return {
            "status": "review_required",
            "column": column or None,
            "source": annotation_source,
            "reason": "no cell-type annotation column is available in the local PDAC checkpoint",
        }
    return {
        "status": "verified" if verified and annotation_source else "unverified",
        "column": column,
        "source": annotation_source,
        "reason": None if verified and annotation_source else "annotation source has not been verified",
    }


def normal_reference_readiness(
    reference_type: str | None = None, reference_source: str | None = None
) -> dict[str, str | None]:
    if not reference_type and not reference_source:
        return {"status": "unavailable", "reference_type": None, "source": None,
                "reason": "no locally verified normal-pancreas reference is available; safety_score remains unavailable"}
    combined = f"{reference_type or ''} {reference_source or ''}".lower().replace("-", " ").replace("_", " ")
    if "liver metast" in combined or "metastatic liver" in combined:
        return {"status": "unsupported", "reference_type": reference_type, "source": reference_source,
                "reason": "liver metastasis is tumor tissue, not normal pancreas"}
    if reference_type != "normal_pancreas" or not reference_source:
        return {"status": "unsupported", "reference_type": reference_type, "source": reference_source,
                "reason": "safety requires an explicitly sourced normal-pancreas reference"}
    return {"status": "configured_review_required", "reference_type": reference_type,
            "source": reference_source, "reason": "normal-pancreas reference provenance requires scientific review"}


def resource_symbol_coverage(required_targets: Sequence[str], available_symbols: Iterable[str]) -> dict[str, Any]:
    required = {str(value).strip().upper() for value in required_targets}
    available = {str(value).strip().upper() for value in available_symbols if str(value).strip()}
    present = sorted(required & available)
    missing = sorted(required - available)
    return {
        "status": "complete" if not missing else "partial" if present else "unavailable",
        "required_count": len(required),
        "present_count": len(present),
        "missing_symbols": missing,
    }


def sha256_file(path: str | Path, chunk_size: int = 8 * 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def pdac_feature_readiness(
    *,
    expression_source_available: bool,
    sample_metadata_status: str,
    cell_annotation_status: str,
    normal_reference_status: str,
    pathway_resource_status: str,
    embedding_resource_status: str,
    target_coverage_status: str,
    pathway_target_coverage_status: str = "unverified",
    embedding_target_coverage_status: str = "unverified",
) -> dict[str, dict[str, Any]]:
    """Record input readiness for each canonical feature without calculating it."""
    from feature_engineering.feature_schema import FEATURE_ORDER

    population_inputs = ["sample policy validated", "verified biological cell-population labels"]
    expression_status = "available_source_not_engineered" if expression_source_available else "unavailable"
    annotation_ok = cell_annotation_status == "verified"
    sample_ok = sample_metadata_status == "verified"
    target_ok = target_coverage_status == "complete"
    result = {
        "target_activity_1": ("population expression", population_inputs + ["target 1 expression"]),
        "target_activity_2": ("population expression", population_inputs + ["target 2 expression"]),
        "single_ratio_max": ("population expression", population_inputs + ["both target expression vectors"]),
        "single_ratio_min": ("population expression", population_inputs + ["both target expression vectors"]),
        "double_positive": ("population expression", population_inputs + ["both target expression vectors"]),
        "safety_score": ("normal pancreas", ["tumor expression", "provenance-verified normal-pancreas expression"]),
        "pathway_similarity": ("pathway resource", ["canonical target symbols", "loaded human pathway resource"]),
        "pathway_shared_count": ("pathway resource", ["canonical target symbols", "loaded human pathway resource"]),
        "gene_embedding_similarity": ("embedding resource", ["canonical target symbols", "Gene2Vec vectors"]),
        "gene_embedding_distance": ("embedding resource", ["canonical target symbols", "Gene2Vec vectors"]),
        "pearson_correlation": ("population expression", population_inputs + ["paired target expression vectors"]),
    }
    feature_status: dict[str, dict[str, Any]] = {}
    for feature in FEATURE_ORDER:
        if feature == "safety_score":
            status = "unavailable" if normal_reference_status != "verified" else "inputs_available_not_calculated"
            missing = [] if status != "unavailable" else ["normal-pancreas reference"]
        elif feature in {"pathway_similarity", "pathway_shared_count"}:
            resource_complete = pathway_resource_status == "available" and pathway_target_coverage_status == "complete" and target_ok
            resource_partial = pathway_resource_status == "available" and pathway_target_coverage_status == "partial" and target_ok
            status = "inputs_available_not_calculated" if resource_complete else "partially_available" if resource_partial else "unavailable"
            missing = [] if resource_complete else ["pathway membership for one or more target symbols"]
        elif feature in {"gene_embedding_similarity", "gene_embedding_distance"}:
            resource_complete = embedding_resource_status == "available" and embedding_target_coverage_status == "complete" and target_ok
            resource_partial = embedding_resource_status == "available" and embedding_target_coverage_status == "partial" and target_ok
            status = "inputs_available_not_calculated" if resource_complete else "partially_available" if resource_partial else "unavailable"
            missing = [] if resource_complete else ["embedding vectors for one or more target symbols"]
        else:
            status = "available_source_not_engineered" if expression_source_available and sample_ok and annotation_ok and target_ok else "unavailable"
            missing = []
            if not expression_source_available:
                missing.append("full-gene expression matrix")
            if not sample_ok:
                missing.append("validated sample origin/treatment manifest")
            if not annotation_ok:
                missing.append("verified cell-population annotations")
            if not target_ok:
                missing.append("unambiguous target-symbol mapping")
        feature_status[feature] = {
            "status": status,
            "input_group": result[feature][0],
            "required_inputs": result[feature][1],
            "missing_inputs": missing,
            "calculated": False,
        }
    return feature_status


def preprocess_target_preserving_adata(
    adata: Any,
    required_targets: Sequence[str],
    sample_selection: dict[str, Any],
    *,
    sample_metadata: dict[str, Any],
    n_top_genes: int = 2000,
    min_genes: int = 200,
    min_cells: int = 3,
    mt_pct_max: float = 20.0,
    target_sum: float = 1e4,
    scanpy_module: Any | None = None,
    input_provenance: dict[str, Any] | None = None,
) -> Any:
    """Filter and log-normalize counts, selecting HVGs plus audited targets.

    Caller supplies a full-gene count AnnData with ``gene_symbol`` in ``var``
    and ``sample_id`` in ``obs``. This function is deliberately not called by
    the API service; use the opt-in CLI for a new versioned artifact.
    """
    import numpy as np
    import scipy.sparse as sp

    if sample_selection.get("status") != "selected" or sample_selection.get("policy") != SAMPLE_POLICY:
        raise ValueError("a validated explicit PDAC sample selection is required")
    if sample_metadata.get("status") != "verified":
        raise ValueError("complete, unambiguous sample metadata is required before preprocessing")
    criteria = sample_selection.get("criteria") or {}
    if criteria != {"tissue_origin": "primary_pancreatic", "treatment_status": "pre_treatment"}:
        raise ValueError("sample selection criteria do not match the approved primary pre-treatment policy")
    for sample_id in sample_selection.get("selected_sample_ids", []):
        row = (sample_metadata.get("samples") or {}).get(sample_id)
        if not row or row.get("tissue_origin") != "primary_pancreatic" or row.get("treatment_status") != "pre_treatment":
            raise ValueError(f"selected sample {sample_id} does not satisfy the validated primary pre-treatment policy")
    if "gene_symbol" not in adata.var:
        raise ValueError("full-gene source must include original gene_symbol annotations")
    if "sample_id" not in adata.obs:
        raise ValueError("cell observations must preserve sample_id; sample is not a cell annotation")
    ids = list(map(str, adata.var_names))
    symbols = list(map(str, adata.var["gene_symbol"].tolist()))
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate gene identifiers in expression matrix")
    if "patient_id" not in adata.obs or "geo_accession" not in adata.obs:
        raise ValueError("cell observations must preserve patient_id and geo_accession from the validated manifest")

    selected_ids = set(sample_selection["selected_sample_ids"])
    observed_ids = set(adata.obs["sample_id"].astype(str))
    if not selected_ids.issubset(observed_ids):
        raise ValueError("selected sample IDs are not all present in the count matrix")
    work = adata[adata.obs["sample_id"].astype(str).isin(selected_ids)].copy()
    before_cells, before_genes = int(work.n_obs), int(work.n_vars)
    if before_cells == 0:
        raise ValueError("sample selection produced no cells")

    target_report = inspect_target_coverage(
        [{"gene_id": gid, "gene_symbol": symbol} for gid, symbol in zip(ids, symbols)],
        required_targets,
    )
    target_ids = set(target_report["symbol_to_gene_id"].values())
    target_ids.update(
        gene_id for matches in target_report["ambiguous_symbols"].values() for gene_id in matches
    )

    if scanpy_module is None:
        try:
            import scanpy as scanpy_module  # type: ignore[no-redef]
        except ImportError as exc:
            raise ImportError("scanpy is required for target-preserving PDAC preprocessing") from exc
    sc = scanpy_module
    work.var["mt"] = work.var["gene_symbol"].astype(str).str.upper().str.startswith("MT-")
    sc.pp.calculate_qc_metrics(work, qc_vars=["mt"], percent_top=None, inplace=True)
    sc.pp.filter_cells(work, min_genes=min_genes)
    if "pct_counts_mt" in work.obs:
        work = work[work.obs["pct_counts_mt"] < mt_pct_max].copy()

    # Keep the audited target rows even below min_cells. This preserves
    # measured rows; it does not create expression values for missing genes.
    if sp.issparse(work.X):
        detected = np.asarray(work.X.getnnz(axis=0)).ravel()
    else:
        detected = np.count_nonzero(np.asarray(work.X), axis=0)
    target_mask = np.asarray([gene_id in target_ids for gene_id in map(str, work.var_names)])
    work = work[:, (detected >= min_cells) | target_mask].copy()
    sc.pp.normalize_total(work, target_sum=target_sum)
    sc.pp.log1p(work)
    sc.pp.highly_variable_genes(work, n_top_genes=n_top_genes, subset=False)
    selected, selection_report = target_and_hvg_mask(
        list(map(str, work.var_names)),
        list(map(str, work.var["gene_symbol"].tolist())),
        list(map(bool, work.var["highly_variable"].tolist())),
        required_targets,
    )
    work.var["bspai_required_target"] = [
        str(symbol).strip().upper() in {str(value).strip().upper() for value in required_targets}
        for symbol in work.var["gene_symbol"]
    ]
    work.var["bspai_highly_variable"] = work.var["highly_variable"].astype(bool)
    work = work[:, selected].copy()

    # Count detections in the retained cohort without densifying the matrix.
    target_columns = work.var["bspai_required_target"].to_numpy(dtype=bool)
    target_values = work.X[:, target_columns]
    positive_cells = np.asarray((target_values > 0).sum(axis=0)).ravel()
    target_detections = {
        str(gene_id): {"symbol": str(symbol), "cells_with_detected_expression": int(count)}
        for gene_id, symbol, count in zip(
            work.var_names[target_columns], work.var.loc[target_columns, "gene_symbol"],
            positive_cells, strict=True,
        )
    }

    try:
        import anndata
        import scanpy
        import scipy
        import numpy

        versions = {"anndata": anndata.__version__, "scanpy": scanpy.__version__,
                    "numpy": numpy.__version__, "scipy": scipy.__version__}
    except Exception:
        versions = {"python": platform.python_version()}
    from feature_engineering.biological_features.pathway import load_gmt

    kegg_path = Path("data/pathways/kegg_hsa_universe.gmt")
    pathway_coverage = resource_symbol_coverage(
        required_targets,
        {symbol for genes in load_gmt(str(kegg_path)).values() for symbol in genes} if kegg_path.is_file() else [],
    )
    embedding_path = Path("data/embeddings/gene2vec_dim_200_iter_9.txt")
    embedding_symbols: set[str] = set()
    if embedding_path.is_file():
        with embedding_path.open(encoding="utf-8", errors="replace") as handle:
            for line in handle:
                if line.strip():
                    embedding_symbols.add(line.split(maxsplit=1)[0].strip().upper())
    embedding_coverage = resource_symbol_coverage(required_targets, embedding_symbols)
    work.uns["bspai_pdac_target_preserving"] = {
        "pipeline_version": PIPELINE_VERSION,
        "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source_dataset": "GSE205013",
        "input_provenance": input_provenance or {},
        "dimensions_before": {"cells": before_cells, "genes": before_genes},
        "dimensions_after": {"cells": int(work.n_obs), "genes": int(work.n_vars)},
        "required_targets": list(required_targets),
        "target_coverage": target_report,
        "target_selection": selection_report,
        "retained_target_detections": target_detections,
        "sample_selection": sample_selection,
        "sample_metadata_status": sample_metadata.get("status"),
        "sample_ids_retained": sorted(set(work.obs["sample_id"].astype(str))),
        "sample_criteria": sample_selection["criteria"],
        "operations": [
            f"cell filter min_genes={min_genes}",
            f"mitochondrial filter pct_counts_mt<{mt_pct_max}",
            f"gene filter min_cells={min_cells} except required target rows retained",
            f"normalize_total target_sum={target_sum}",
            "log1p",
            f"HVG selection n_top_genes={n_top_genes}, subset=False",
            "final genes = selected HVGs union uniquely mapped required target genes",
        ],
        "cell_type_annotation": {
            "status": "review_required",
            "reason": "no verified author cell-type annotation supplied; sample identifiers are not cell types",
        },
        "normal_reference": normal_reference_readiness(),
        "safety_score_status": "unavailable",
        "pathway_target_coverage": pathway_coverage,
        "embedding_target_coverage": embedding_coverage,
        "feature_readiness": pdac_feature_readiness(
            expression_source_available=True,
            sample_metadata_status=str(sample_metadata.get("status")),
            cell_annotation_status="review_required",
            normal_reference_status="unavailable",
            pathway_resource_status="available" if Path("data/pathways/kegg_hsa_universe.gmt").is_file() else "unavailable",
            embedding_resource_status="available" if Path("data/embeddings/gene2vec_dim_200_iter_9.txt").is_file() else "unavailable",
            target_coverage_status=str(target_report.get("status")),
            pathway_target_coverage_status=str(pathway_coverage["status"]),
            embedding_target_coverage_status=str(embedding_coverage["status"]),
        ),
        "software_versions": versions,
    }
    return work


def write_versioned_output(adata: Any, output_path: str | Path, report_path: str | Path | None = None) -> None:
    """Write a new artifact only; never overwrite an existing checkpoint."""
    output = Path(output_path)
    report = Path(report_path) if report_path else output.with_suffix(".report.json")
    forbidden = {
        Path("data/processed/experiments/pdac_200k.h5ad").resolve(),
        Path("data/raw/pdac_200k.h5ad").resolve(),
        Path("data/processed/backups/pancreatic_f32.stage_hvg.full_282767_pre_pdac200k.h5ad").resolve(),
    }
    if output.resolve() in forbidden:
        raise ValueError("target-preserving output must be separate from existing PDAC checkpoints")
    output_tmp, report_tmp = output.with_suffix(output.suffix + ".tmp"), report.with_suffix(report.suffix + ".tmp")
    if output == report or output.exists() or report.exists() or output_tmp.exists() or report_tmp.exists():
        raise FileExistsError("refusing to overwrite existing target-preserving output or report")
    if output.parent.name != "pdac_target_preserving_v1" or report.parent != output.parent:
        raise ValueError("PDAC output and report must be in the separate pdac_target_preserving_v1 directory")
    output.parent.mkdir(parents=True, exist_ok=True)
    report.parent.mkdir(parents=True, exist_ok=True)
    try:
        adata.write_h5ad(output_tmp)
        provenance = dict(adata.uns.get("bspai_pdac_target_preserving", {}))
        provenance["output_sha256"] = sha256_file(output_tmp)
        report_tmp.write_text(json.dumps(provenance, indent=2, default=str), encoding="utf-8")
        os.replace(output_tmp, output)
        os.replace(report_tmp, report)
    finally:
        for temporary in (output_tmp, report_tmp):
            if temporary.exists():
                temporary.unlink()


def main() -> int:
    """Opt-in full-source runner. It is intentionally never auto-invoked."""
    parser = argparse.ArgumentParser(
        description="Build a separate PDAC HVG-plus-target checkpoint from verified 10x counts."
    )
    parser.add_argument("--tar", default="data/raw/GSE205013_RAW.tar")
    parser.add_argument("--target-universe", default="docs/target_universe/target_universe_draft_v3.csv")
    parser.add_argument("--sample-metadata", required=True,
                        help="reviewed CSV with sample_id, geo_accession, patient_id, tissue_origin, treatment_status, metadata_source")
    parser.add_argument("--sample-policy", choices=[SAMPLE_POLICY], default=SAMPLE_POLICY)
    parser.add_argument("--out", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--report", default=None)
    parser.add_argument("--n-top-genes", type=int, default=2000)
    args = parser.parse_args()

    tar_path = Path(args.tar)
    target_path = Path(args.target_universe)
    metadata_path = Path(args.sample_metadata)
    output = Path(args.out)
    report_path = Path(args.report) if args.report else output.with_suffix(".report.json")
    if not tar_path.is_file():
        parser.error(f"local PDAC 10x archive not found: {tar_path}")
    if not target_path.is_file():
        parser.error(f"audited target universe not found: {target_path}")
    if not metadata_path.is_file():
        parser.error("sample metadata manifest is required; no samples were read or selected")
    if output.exists() or report_path.exists():
        parser.error("refusing to overwrite existing versioned output or report")
    if output.parent.name != "pdac_target_preserving_v1" or report_path.parent != output.parent:
        parser.error("--out and --report must use the separate pdac_target_preserving_v1 directory")
    if output.resolve() in {
        Path("data/processed/experiments/pdac_200k.h5ad").resolve(),
        Path("data/raw/pdac_200k.h5ad").resolve(),
        Path("data/processed/backups/pancreatic_f32.stage_hvg.full_282767_pre_pdac200k.h5ad").resolve(),
    }:
        parser.error("output must be separate from all existing PDAC checkpoints")

    from feature_engineering.preprocessing import mtx10x

    listing = mtx10x.list_10x_samples(str(tar_path))
    sample_ids = [sample_id for sample_id, _ in listing["complete"]]
    if listing["excluded"] or len(sample_ids) != 27:
        parser.error(
            f"expected 27 complete GEO sample triplets; found {len(sample_ids)} complete and "
            f"{len(listing['excluded'])} incomplete"
        )
    required = read_target_symbols(target_path)
    with metadata_path.open("r", encoding="utf-8-sig", newline="") as handle:
        metadata_rows = list(csv.DictReader(handle))
    metadata_audit = validate_sample_metadata(sample_ids, metadata_rows)
    try:
        sample_selection = select_sample_ids(metadata_audit, args.sample_policy)
    except ValueError as exc:
        parser.error(str(exc))

    reference_features = parse_10x_feature_table(
        ["\t".join((row["gene_id"], row["gene_symbol"], row["feature_type"]))
         for row in mtx10x.read_feature_table(str(tar_path), sample_ids[0])]
    )
    for sample_id in sample_ids[1:]:
        candidate = mtx10x.read_feature_table(str(tar_path), sample_id)
        if candidate != reference_features:
            parser.error(f"gene feature identifiers or symbols differ across samples; mismatch at {sample_id}")
    coverage = inspect_target_coverage(reference_features, required)
    if coverage["ambiguous_symbols"]:
        parser.error("audited target symbols have ambiguous Ensembl mappings; see source feature metadata")
    source_shapes = {
        sample_id: mtx10x.read_matrix_shape(str(tar_path), sample_id)
        for sample_id in sample_ids
    }
    if any(shape[0] != len(reference_features) for shape in source_shapes.values()):
        parser.error("one or more count matrices have a different gene dimension from features.tsv")

    import anndata as ad
    import numpy as np
    import pandas as pd
    import scipy.sparse as sp

    sample_rows = metadata_audit["samples"]
    matrices = []
    obs_frames = []
    for sample_id in sample_selection["selected_sample_ids"]:
        matrix = mtx10x.ensure_float32_csr(mtx10x.read_matrix(str(tar_path), sample_id))
        if matrix.shape[0] != len(reference_features):
            parser.error(f"matrix row count does not match features.tsv for {sample_id}")
        matrix_t = matrix.T.tocsr()
        barcodes = mtx10x.read_barcodes(str(tar_path), sample_id)
        if matrix_t.shape[0] != len(barcodes):
            parser.error(f"barcode count does not match matrix for {sample_id}")
        matrices.append(matrix_t)
        obs_frames.append(pd.DataFrame({
            "sample_id": [sample_id] * len(barcodes),
            "patient_id": [sample_rows[sample_id]["patient_id"]] * len(barcodes),
            "geo_accession": [sample_rows[sample_id]["geo_accession"]] * len(barcodes),
            "tissue_origin": [sample_rows[sample_id]["tissue_origin"]] * len(barcodes),
            "treatment_status": [sample_rows[sample_id]["treatment_status"]] * len(barcodes),
            "cell_barcode": barcodes,
        }, index=[f"{sample_id}_{barcode}" for barcode in barcodes]))
    x = sp.vstack(matrices, format="csr", dtype=np.float32)
    obs = pd.concat(obs_frames, axis=0)
    var = pd.DataFrame({
        "gene_symbol": [row["gene_symbol"] for row in reference_features],
        "feature_type": [row["feature_type"] for row in reference_features],
    }, index=[row["gene_id"] for row in reference_features])
    source = ad.AnnData(X=x, obs=obs, var=var)
    processed = preprocess_target_preserving_adata(
        source, required, sample_selection, sample_metadata=metadata_audit,
        n_top_genes=args.n_top_genes,
        input_provenance={
            "archive": str(tar_path),
            "archive_size_bytes": tar_path.stat().st_size,
            "archive_sha256": sha256_file(tar_path),
            "target_universe": str(target_path),
            "target_universe_sha256": sha256_file(target_path),
            "sample_metadata_manifest": str(metadata_path),
            "sample_metadata_sha256": sha256_file(metadata_path),
            "archive_complete_samples": len(sample_ids),
            "source_dimensions": {
                "cells": sum(shape[1] for shape in source_shapes.values()),
                "genes": len(reference_features),
                "nonzero_entries": sum(shape[2] for shape in source_shapes.values()),
            },
            "selected_pre_qc_cell_count": sum(
                source_shapes[sample_id][1] for sample_id in sample_selection["selected_sample_ids"]
            ),
            "selected_samples": sample_selection["selected_sample_ids"],
            "source_gene_rows": len(reference_features),
        },
    )
    processed.uns["bspai_pdac_target_preserving"]["target_coverage_source_feature_table"] = coverage
    write_versioned_output(processed, output, report_path)
    print(json.dumps({
        "status": "written",
        "output": str(output),
        "report": str(report_path),
        "dimensions": list(processed.shape),
        "sample_selection": sample_selection,
        "target_coverage": coverage,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

