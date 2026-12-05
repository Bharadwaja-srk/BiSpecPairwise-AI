"""Versioned, patient-aware NSCLC expression preprocessing and feature build.

This pipeline reads the existing 22-specimen raw UMI AnnData in backed mode,
normalizes in sparse row blocks, and writes new immutable outputs. It never
changes the source object or the legacy feature store.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
from typing import Any, Iterable, Mapping

import anndata as ad
import numpy as np
import pandas as pd
from scipy import sparse

from feature_engineering.feature_builder import build_features
from feature_engineering.feature_schema import FEATURE_ORDER

PROCESSING_VERSION = "nsclc_preprocessing/2.0.0"
FEATURE_STORE_VERSION = "nsclc_feature_store/2.0.0"
TARGET_SUM = 10_000.0
THRESHOLD = 0.0


def sha256_file(path: str | Path, block_bytes: int = 8 * 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        while block := stream.read(block_bytes):
            digest.update(block)
    return digest.hexdigest()


def validate_crosswalk(
    records: Iterable[Mapping[str, Any]],
    sample_origins: Mapping[str, str],
) -> list[dict[str, str]]:
    """Validate complete sample/GSM/patient/origin links without inference."""
    rows = [{str(k): str(v).strip() for k, v in row.items()} for row in records]
    required = {
        "sample_id", "geo_accession", "patient_id", "tissue_origin",
        "match_status", "evidence_type", "evidence_url",
    }
    if not rows:
        raise ValueError("crosswalk is empty")
    if any(not required.issubset(row) for row in rows):
        raise ValueError("crosswalk is missing required provenance columns")
    if any(any(not row[key] for key in required) for row in rows):
        raise ValueError("crosswalk contains a blank required field")
    aliases = [row["sample_id"] for row in rows]
    accessions = [row["geo_accession"] for row in rows]
    if len(set(aliases)) != len(aliases) or len(set(accessions)) != len(accessions):
        raise ValueError("crosswalk contains duplicate sample or GEO accessions")
    expected = {str(k): str(v) for k, v in sample_origins.items()}
    if set(aliases) != set(expected):
        missing = sorted(set(expected) - set(aliases))
        extra = sorted(set(aliases) - set(expected))
        raise ValueError(f"crosswalk sample mismatch; missing={missing}, extra={extra}")
    for row in rows:
        if row["tissue_origin"] != expected[row["sample_id"]]:
            raise ValueError(f"origin mismatch for {row['sample_id']}")
        if row["tissue_origin"] not in {"tLung", "nLung"}:
            raise ValueError(f"unsupported tissue origin for {row['sample_id']}")
        if row["match_status"] not in {"matched", "tumor_only", "normal_only"}:
            raise ValueError(f"invalid match status for {row['sample_id']}")
    by_patient: dict[str, list[dict[str, str]]] = {}
    for row in rows:
        by_patient.setdefault(row["patient_id"], []).append(row)
    matched = 0
    for patient, group in by_patient.items():
        origins = [row["tissue_origin"] for row in group]
        statuses = {row["match_status"] for row in group}
        if len(group) == 2:
            if sorted(origins) != ["nLung", "tLung"] or statuses != {"matched"}:
                raise ValueError(f"invalid matched pair for {patient}")
            matched += 1
        elif len(group) == 1:
            expected_status = "tumor_only" if origins[0] == "tLung" else "normal_only"
            if statuses != {expected_status}:
                raise ValueError(f"invalid singleton status for {patient}")
        else:
            raise ValueError(f"patient {patient} maps to {len(group)} specimens")
    if len(rows) != 22 or len(by_patient) != 12 or matched != 10:
        raise ValueError(
            f"expected 22 specimens, 12 people, 10 matched pairs; "
            f"observed {len(rows)}, {len(by_patient)}, {matched}"
        )
    return sorted(rows, key=lambda row: row["geo_accession"])


def validate_gene_ids(gene_ids: Iterable[str], required: Iterable[str]) -> dict[str, int]:
    genes = [str(g).strip().upper() for g in gene_ids]
    if len(set(genes)) != len(genes):
        raise ValueError("gene identifiers are not unique after uppercase normalization")
    lookup = {gene: i for i, gene in enumerate(genes)}
    missing = sorted(set(str(g).upper() for g in required) - set(lookup))
    if missing:
        raise ValueError(f"required target genes missing from expression matrix: {missing}")
    return lookup


def patient_tissue_specimens(
    crosswalk_rows: Iterable[Mapping[str, str]], patient_id: str
) -> tuple[str | None, str | None]:
    rows = [row for row in crosswalk_rows if row["patient_id"] == patient_id]
    tumor = [row["sample_id"] for row in rows if row["tissue_origin"] == "tLung"]
    normal = [row["sample_id"] for row in rows if row["tissue_origin"] == "nLung"]
    if len(tumor) > 1 or len(normal) > 1:
        raise ValueError(f"patient {patient_id} has duplicate tissue specimens")
    return (tumor[0] if tumor else None, normal[0] if normal else None)


def normalize_csr_block(block: sparse.spmatrix, target_sum: float = TARGET_SUM) -> sparse.csr_matrix:
    """Library-size normalize and log1p a raw-count CSR block without densifying."""
    result = block.tocsr(copy=True)
    if result.data.size and (
        not np.isfinite(result.data).all()
        or np.any(result.data < 0)
        or np.any(result.data != np.floor(result.data))
    ):
        raise ValueError("input block must contain finite, nonnegative integer UMI counts")
    totals = np.asarray(result.sum(axis=1), dtype=np.float64).ravel()
    factors = np.zeros_like(totals)
    np.divide(target_sum, totals, out=factors, where=totals > 0)
    entry_factors = np.repeat(factors, np.diff(result.indptr))
    result.data = result.data.astype(np.float32, copy=False)
    result.data *= entry_factors.astype(np.float32, copy=False)
    np.log1p(result.data, out=result.data)
    if result.data.size and (
        not np.isfinite(result.data).all() or np.any(result.data < 0)
    ):
        raise ValueError("normalization produced invalid expression values")
    return result


def _append(dataset: Any, values: np.ndarray) -> None:
    start = dataset.shape[0]
    dataset.resize((start + len(values),))
    if len(values):
        dataset[start:] = values


def normalize_h5ad_chunked(
    source_path: str | Path,
    output_path: str | Path,
    crosswalk_path: str | Path,
    required_targets: Iterable[str],
    chunk_rows: int = 512,
    target_sum: float = TARGET_SUM,
) -> dict[str, Any]:
    """Create normalized log1p AnnData via sparse blocks and an H5AD CSR writer."""
    import h5py

    source_path, output_path = Path(source_path), Path(output_path)
    crosswalk_path = Path(crosswalk_path)
    if output_path.exists():
        raise FileExistsError(f"refusing to overwrite versioned output: {output_path}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    build_path = output_path.with_name(output_path.name + ".building")
    if build_path.exists():
        raise FileExistsError(f"refusing to overwrite incomplete build: {build_path}")
    if chunk_rows < 1:
        raise ValueError("chunk_rows must be positive")

    crosswalk = pd.read_csv(crosswalk_path, dtype=str).fillna("")
    adata = ad.read_h5ad(source_path, backed="r")
    try:
        sample = adata.obs["Sample"].astype(str)
        origin = adata.obs["Sample_Origin"].astype(str)
        sample_origins: dict[str, str] = {}
        for alias in sorted(sample.unique()):
            origins = sorted(origin[sample == alias].unique())
            if len(origins) != 1:
                raise ValueError(f"sample has conflicting origins: {alias}")
            sample_origins[str(alias)] = str(origins[0])
        if len(sample_origins) != 22:
            raise ValueError(f"expected 22 source samples, found {len(sample_origins)}")
        if not adata.obs_names.is_unique:
            raise ValueError("source cell identifiers are not unique")
        rows = validate_crosswalk(crosswalk.to_dict("records"), sample_origins)
        gene_index = validate_gene_ids(adata.var_names, required_targets)
        if not sparse.issparse(adata.X) and not hasattr(adata.X, "format"):
            raise ValueError("source expression matrix is not sparse")
        patient_by_sample = {row["sample_id"]: row for row in rows}
        obs = adata.obs.copy()
        obs["patient_id"] = obs["Sample"].astype(str).map(
            {sample_id: row["patient_id"] for sample_id, row in patient_by_sample.items()}
        )
        obs["geo_accession"] = obs["Sample"].astype(str).map(
            {sample_id: row["geo_accession"] for sample_id, row in patient_by_sample.items()}
        )
        if obs["patient_id"].isna().any() or obs["geo_accession"].isna().any():
            raise ValueError("one or more cells did not map to sample/patient provenance")
        source_hash = sha256_file(source_path)
        crosswalk_hash = sha256_file(crosswalk_path)
        uns = dict(adata.uns)
        uns["bspai_nsclc_v2"] = {
            "processing_version": PROCESSING_VERSION,
            "source_matrix": str(source_path),
            "source_scale": "raw integer UMI counts",
            "normalization": "per-cell total count target_sum=10000 followed by natural log1p",
            "target_sum": float(target_sum),
            "matrix_scope": "22 specimens: tLung and nLung",
            "patient_crosswalk": str(crosswalk_path),
            "source_sha256": source_hash,
            "crosswalk_sha256": crosswalk_hash,
            "expression_estimand": "normalized log1p UMI expression",
            "software": {
                "python": __import__("sys").version,
                "numpy": np.__version__,
                "scipy": __import__("scipy").__version__,
                "anndata": ad.__version__,
                "pandas": pd.__version__,
            },
            "processing_script": str(Path(__file__).resolve()),
        }
        source_shape = (int(adata.n_obs), int(adata.n_vars))
        source_obs_names = adata.obs_names.copy()
        source_var_names = list(adata.var_names)
        template = ad.AnnData(
            X=sparse.csr_matrix((adata.n_obs, adata.n_vars), dtype=np.float32),
            obs=obs,
            var=adata.var.copy(),
            uns=uns,
        )
        template.write_h5ad(build_path, compression="gzip")
        del template
        n_zero = 0
        nnz = 0
        with h5py.File(build_path, "r+") as handle:
            del handle["X"]
            group = handle.create_group("X")
            group.attrs["encoding-type"] = "csr_matrix"
            group.attrs["encoding-version"] = "0.1.0"
            data_ds = group.create_dataset(
                "data", shape=(0,), maxshape=(None,), chunks=(262144,),
                dtype=np.float32, compression="gzip", compression_opts=4,
            )
            indices_ds = group.create_dataset(
                "indices", shape=(0,), maxshape=(None,), chunks=(262144,),
                dtype=np.int32, compression="gzip", compression_opts=4,
            )
            indptr_ds = group.create_dataset("indptr", shape=(adata.n_obs + 1,), dtype=np.int64)
            for ds in (data_ds, indices_ds, indptr_ds):
                ds.attrs["encoding-type"] = "array"
                ds.attrs["encoding-version"] = "0.2.0"
            indptr_ds[0] = 0
            for lo in range(0, adata.n_obs, chunk_rows):
                hi = min(lo + chunk_rows, adata.n_obs)
                block = adata.X[lo:hi].tocsr()
                totals = np.asarray(block.sum(axis=1)).ravel()
                n_zero += int(np.count_nonzero(totals == 0))
                normalized = normalize_csr_block(block, target_sum)
                old_nnz = data_ds.shape[0]
                _append(data_ds, normalized.data)
                _append(indices_ds, normalized.indices.astype(np.int32, copy=False))
                indptr_ds[lo + 1:hi + 1] = normalized.indptr[1:].astype(np.int64) + old_nnz
                nnz += normalized.nnz
                if lo == 0 or hi == adata.n_obs or hi % (chunk_rows * 32) == 0:
                    print(f"normalized cells {hi}/{adata.n_obs}; nonzero={nnz}", flush=True)
            group.attrs["shape"] = (adata.n_obs, adata.n_vars)
        adata.file.close()
        # Validate the written matrix backed, using the inverse transform on rows.
        check = ad.read_h5ad(build_path, backed="r")
        raw_check = ad.read_h5ad(source_path, backed="r")
        try:
            if check.shape != source_shape:
                raise ValueError("written AnnData dimensions changed")
            if list(check.var_names) != source_var_names:
                raise ValueError("written gene identifiers changed")
            if not check.var_names.is_unique:
                raise ValueError("written gene identifiers are not unique")
            if not check.obs_names.equals(source_obs_names):
                raise ValueError("written cell identifiers changed")
            if check.obs["patient_id"].astype(str).tolist() != obs["patient_id"].astype(str).tolist():
                raise ValueError("written patient mapping changed")
            if check.obs["geo_accession"].astype(str).tolist() != obs["geo_accession"].astype(str).tolist():
                raise ValueError("written GEO accession mapping changed")
            for lo in range(0, check.n_obs, chunk_rows):
                block = check.X[lo:min(lo + chunk_rows, check.n_obs)].tocsr()
                if block.data.size and (
                    not np.isfinite(block.data).all() or np.any(block.data < 0)
                ):
                    raise ValueError("written normalized values are invalid")
                inverse = block.copy()
                inverse.data = np.expm1(inverse.data)
                sums = np.asarray(inverse.sum(axis=1)).ravel()
                raw_totals = np.asarray(raw_check.X[lo:min(lo + chunk_rows, check.n_obs)].sum(axis=1)).ravel()
                valid = raw_totals > 0
                if valid.any() and not np.allclose(sums[valid], target_sum, rtol=2e-5, atol=0.25):
                    raise ValueError("normalized row totals do not recover target_sum after inverse log1p")
            check.file.close()
            raw_check.file.close()
        finally:
            try:
                check.file.close()
            except Exception:
                pass
            try:
                raw_check.file.close()
            except Exception:
                pass
        output_path.parent.mkdir(parents=True, exist_ok=True)
        os.rename(build_path, output_path)
        return {
            "source_path": str(source_path),
            "source_sha256": source_hash,
            "crosswalk_path": str(crosswalk_path),
            "crosswalk_sha256": crosswalk_hash,
            "output_path": str(output_path),
            "output_sha256": sha256_file(output_path),
            "shape": [int(obs.shape[0]), source_shape[1]],
            "nnz": int(nnz),
            "zero_count_cells": int(n_zero),
            "target_sum": float(target_sum),
            "chunk_rows": int(chunk_rows),
            "normalization": "per-cell total count normalization to 10000, then natural log1p",
        }
    except Exception:
        try:
            adata.file.close()
        except Exception:
            pass
        raise


def _json_number(value: float) -> float | None:
    return float(value) if math.isfinite(float(value)) else None


FEATURE_FORMULAS = {
    "target_activity_1": "mean(log1p-normalized target1 expression across one patient's tumor cells)",
    "target_activity_2": "mean(log1p-normalized target2 expression across one patient's tumor cells)",
    "single_ratio_max": "max(p1, p2), where pi is fraction of tumor cells with target i expression > 0",
    "single_ratio_min": "min(p1, p2), where pi is fraction of tumor cells with target i expression > 0",
    "double_positive": "fraction of tumor cells with both target expressions > 0",
    "safety_score": "mean across matched patients of dx*dy/(dx+dy); dx=mean_tumor(target1)-mean_normal(target1), dy=mean_tumor(target2)-mean_normal(target2)",
    "pathway_similarity": "Jaccard similarity of target pathway memberships in the supplied KEGG GMT",
    "pathway_shared_count": "number of KEGG GMT pathways containing both targets",
    "gene_embedding_similarity": "1/(1+Euclidean distance) between supplied Gene2Vec target vectors",
    "gene_embedding_distance": "Euclidean distance between supplied Gene2Vec target vectors",
    "pearson_correlation": "Pearson correlation of target expressions across tumor cells within each patient",
}


def aggregate_patient_features(patient_rows: list[dict[str, Any]]) -> dict[str, float | None]:
    """Equal-weight patient feature values; preserve all-missing features."""
    result: dict[str, float | None] = {}
    for name in FEATURE_ORDER:
        values = [
            float(row["features"][name])
            for row in patient_rows
            if row["features"].get(name) is not None
            and math.isfinite(float(row["features"][name]))
        ]
        result[name] = float(np.mean(values)) if values else None
    return result


def validate_feature_values(
    features: Mapping[str, float | None], allow_missing_safety: bool = False
) -> None:
    bounds = {
        "target_activity_1": (0.0, None),
        "target_activity_2": (0.0, None),
        "single_ratio_max": (0.0, 1.0),
        "single_ratio_min": (0.0, 1.0),
        "double_positive": (0.0, 1.0),
        "pathway_similarity": (0.0, 1.0),
        "pathway_shared_count": (0.0, None),
        "gene_embedding_similarity": (0.0, 1.0),
        "gene_embedding_distance": (0.0, None),
        "pearson_correlation": (-1.0, 1.0),
    }
    if set(features) != set(FEATURE_ORDER):
        raise ValueError("feature row does not match the 11-feature schema")
    for name in FEATURE_ORDER:
        value = features[name]
        if value is None:
            if allow_missing_safety and name == "safety_score":
                continue
            raise ValueError(f"feature is missing: {name}")
        value = float(value)
        if not math.isfinite(value):
            raise ValueError(f"feature is non-finite: {name}")
        low, high = bounds.get(name, (None, None))
        if low is not None and value < low:
            raise ValueError(f"feature below expected range: {name}")
        if high is not None and value > high:
            raise ValueError(f"feature above expected range: {name}")


def extract_target_expression(
    adata: Any,
    gene_index: Mapping[str, int],
    genes: Iterable[str],
    chunk_rows: int = 2048,
) -> tuple[np.ndarray, dict[str, int]]:
    """Read a small target-gene matrix in row blocks from backed sparse AnnData."""
    ordered = list(dict.fromkeys(str(g).upper() for g in genes))
    indices = {gene: column for column, gene in enumerate(ordered)}
    result = np.zeros((adata.n_obs, len(ordered)), dtype=np.float32)
    columns = [int(gene_index[gene]) for gene in ordered]
    for lo in range(0, adata.n_obs, chunk_rows):
        hi = min(lo + chunk_rows, adata.n_obs)
        block = adata.X[lo:hi].tocsr()
        selected = block[:, columns].toarray()
        if not np.isfinite(selected).all() or np.any(selected < 0):
            raise ValueError("normalized target expression contains invalid values")
        result[lo:hi] = selected
    return result, indices


def build_versioned_feature_store(
    expression_path: str | Path,
    crosswalk_path: str | Path,
    clinical_csv: str | Path,
    output_path: str | Path,
    pathway_path: str | Path,
    embedding_path: str | Path,
) -> dict[str, Any]:
    """Create per-patient and equal-patient aggregate features for eligible pairs."""
    from feature_engineering.biological_features.gene_embedding import load_gene2vec_txt
    from feature_engineering.biological_features.pathway import load_gmt, pathway_resource_provenance

    output_path = Path(output_path)
    if output_path.exists():
        raise FileExistsError(f"refusing to overwrite versioned output: {output_path}")
    import anndata as ad

    crosswalk = pd.read_csv(crosswalk_path, dtype=str).fillna("")
    clinical = pd.read_csv(clinical_csv, dtype=str).fillna("")
    eligible = clinical[
        clinical["indication_scope"].eq("in-scope:NSCLC")
        & clinical["eligible_training"].str.lower().eq("yes")
    ].copy()
    if eligible.empty:
        raise ValueError("no eligible NSCLC pair records found")
    programs: dict[tuple[str, str], list[dict[str, str]]] = {}
    for row in eligible.to_dict("records"):
        pair = tuple(sorted((row["target1"].strip().upper(), row["target2"].strip().upper())))
        programs.setdefault(pair, []).append({
            "drug": row["drug"],
            "indication": row["indication"],
            "source_url": row["source_url"],
            "verification_status": row["verification_status"],
            "evidence_date": row["evidence_date"],
        })
    pairs = sorted(programs)
    adata = ad.read_h5ad(expression_path, backed="r")
    try:
        sample_origins = dict(zip(
            adata.obs["Sample"].astype(str), adata.obs["Sample_Origin"].astype(str)
        ))
        crosswalk_rows = validate_crosswalk(crosswalk.to_dict("records"), sample_origins)
        if "patient_id" not in adata.obs or "geo_accession" not in adata.obs:
            raise ValueError("normalized matrix lacks patient and GEO accession columns")
        gene_index = validate_gene_ids(adata.var_names, {gene for pair in pairs for gene in pair})
        target_expression, expression_index = extract_target_expression(
            adata, gene_index, {gene for pair in pairs for gene in pair}
        )
        patient_ids_by_cell = adata.obs["patient_id"].astype(str).to_numpy()
        sample_ids_by_cell = adata.obs["Sample"].astype(str).to_numpy()
        origins_by_cell = adata.obs["Sample_Origin"].astype(str).to_numpy()
        pathways = load_gmt(str(pathway_path))
        embeddings = load_gene2vec_txt(str(embedding_path))
        pathway_provenance = pathway_resource_provenance(str(pathway_path), pathways)
        rows = []
        for target1, target2 in pairs:
            patient_rows: list[dict[str, Any]] = []
            for patient in sorted({row["patient_id"] for row in crosswalk_rows}):
                tumor_sample, normal_sample = patient_tissue_specimens(crosswalk_rows, patient)
                if tumor_sample is None:
                    continue
                tumor_meta = next(row for row in crosswalk_rows if row["sample_id"] == tumor_sample)
                normal_meta = next(
                    (row for row in crosswalk_rows if row["sample_id"] == normal_sample), None
                ) if normal_sample else None
                tumor_rows = np.flatnonzero(
                    (sample_ids_by_cell == tumor_meta["sample_id"])
                    & (patient_ids_by_cell == patient)
                    & (origins_by_cell == "tLung")
                )
                normal_rows = np.flatnonzero(
                    (sample_ids_by_cell == normal_meta["sample_id"])
                    & (patient_ids_by_cell == patient)
                    & (origins_by_cell == "nLung")
                ) if normal_meta else np.asarray([], dtype=int)
                if len(tumor_rows) == 0:
                    raise ValueError(f"tumor specimen has no cells: {tumor_meta['sample_id']}")
                if normal_meta and len(normal_rows) == 0:
                    raise ValueError(f"normal specimen has no cells: {normal_meta['sample_id']}")
                tumor1 = target_expression[tumor_rows, expression_index[target1]]
                tumor2 = target_expression[tumor_rows, expression_index[target2]]
                normal1 = (
                    target_expression[normal_rows, expression_index[target1]]
                    if normal_meta else np.asarray([], dtype=float)
                )
                normal2 = (
                    target_expression[normal_rows, expression_index[target2]]
                    if normal_meta else np.asarray([], dtype=float)
                )
                built = build_features(
                    target1, target2, tumor1, tumor2,
                    float(np.mean(tumor1)),
                    float(np.mean(normal1)) if normal_meta else float("nan"),
                    float(np.mean(tumor2)),
                    float(np.mean(normal2)) if normal_meta else float("nan"),
                    pathways=pathways, embeddings=embeddings, threshold=THRESHOLD,
                )
                features = {
                    name: _json_number(value)
                    for name, value in built["features"].items()
                }
                validate_feature_values(
                    features, allow_missing_safety=not bool(normal_meta)
                )
                patient_rows.append({
                    "patient_id": patient,
                    "tumor_specimen": tumor_meta["sample_id"],
                    "tumor_geo_accession": tumor_meta["geo_accession"],
                    "tumor_cells": int(len(tumor_rows)),
                    "normal_specimen": normal_meta["sample_id"] if normal_meta else None,
                    "normal_geo_accession": normal_meta["geo_accession"] if normal_meta else None,
                    "normal_cells": int(len(normal_rows)) if normal_meta else 0,
                    "normal_matched": bool(normal_meta),
                    "tumor_population": "all cells from Sample_Origin=tLung",
                    "normal_population": "all cells from matched Sample_Origin=nLung" if normal_meta else None,
                    "features": features,
                    "feature_status": {
                        "safety_score": built["safety_status"],
                        "safety_reason": built["safety_reason"],
                    },
                })
            aggregate = aggregate_patient_features(patient_rows)
            validate_feature_values(aggregate)
            provenance = {}
            for name in FEATURE_ORDER:
                if name == "safety_score":
                    contributing = [row for row in patient_rows if row["normal_matched"]]
                    specimens = [
                        {"patient_id": row["patient_id"], "tumor": row["tumor_specimen"], "normal": row["normal_specimen"],
                         "tumor_cells": row["tumor_cells"], "normal_cells": row["normal_cells"]}
                        for row in contributing
                    ]
                    population = "within-patient tLung minus nLung expression contrast; score aggregated equally across matched people"
                elif name in {"pathway_similarity", "pathway_shared_count"}:
                    contributing = patient_rows
                    specimens = []
                    population = "static pair feature from loaded KEGG GMT; no cells"
                elif name in {"gene_embedding_similarity", "gene_embedding_distance"}:
                    contributing = patient_rows
                    specimens = []
                    population = "static pair feature from loaded Gene2Vec resource; no cells"
                else:
                    contributing = patient_rows
                    specimens = [
                        {"patient_id": row["patient_id"], "tumor": row["tumor_specimen"], "tumor_cells": row["tumor_cells"]}
                        for row in contributing
                    ]
                    population = "all primary tumor cells (Sample_Origin=tLung), patient summaries equally weighted"
                provenance[name] = {
                    "feature_name": name,
                    "biological_meaning": name,
                    "formula": FEATURE_FORMULAS[name],
                    "input_genes": [target1, target2],
                    "source_matrix": str(expression_path),
                    "normalization": "per-cell total count to 10000 then natural log1p",
                    "tissue_population": population,
                    "specimens": specimens,
                    "patient_ids": [row["patient_id"] for row in contributing],
                    "cell_counts": {
                        "tumor": int(sum(row["tumor_cells"] for row in contributing)),
                        "normal": int(sum(row["normal_cells"] for row in contributing)) if name == "safety_score" else 0,
                    },
                    "feature_schema_version": "feature-schema/1.0; 11 named fields",
                    "processing_version": FEATURE_STORE_VERSION,
                    "threshold": THRESHOLD if name in {"single_ratio_max", "single_ratio_min", "double_positive"} else None,
                }
            rows.append({
                "target1": target1,
                "target2": target2,
                "tumor": "NSCLC",
                "features": aggregate,
                "patient_features": patient_rows,
                "program_records": programs[(target1, target2)],
                "clinical_label_attached": False,
                "training_ready": False,
                "feature_status": "complete" if all(value is not None for value in aggregate.values()) else "incomplete",
                "feature_provenance": provenance,
            })
        if not all(row["feature_status"] == "complete" for row in rows):
            raise ValueError("one or more aggregate feature rows contain missing values")
        output = {
            "version": FEATURE_STORE_VERSION,
            "created_utc": pd.Timestamp.now(tz="UTC").isoformat(),
            "dataset": "GSE131907",
            "expression_matrix": str(expression_path),
            "expression_scale": "per-cell total-count normalized to 10000, natural log1p",
            "tumor_mask": {"column": "Sample_Origin", "value": "tLung"},
            "normal_mask": {"column": "Sample_Origin", "value": "nLung", "use": "matched safety proxy only"},
            "aggregation": "patient-level feature summaries, arithmetic mean with equal patient weights",
            "feature_order": FEATURE_ORDER,
            "feature_schema_version": "feature-schema/1.0",
            "threshold": THRESHOLD,
            "training_ready": False,
            "clinical_labels_attached": False,
            "crosswalk": {"path": str(crosswalk_path), "sha256": sha256_file(crosswalk_path)},
        "expression_matrix_sha256": sha256_file(expression_path),
        "clinical_source_sha256": sha256_file(clinical_csv),
        "processing_script": {
            "path": str(Path(__file__).resolve()),
            "sha256": sha256_file(__file__),
        },
            "pathways": pathway_provenance,
            "embedding_resource": {"path": str(embedding_path), "sha256": sha256_file(embedding_path)},
            "rows": rows,
        }
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "x", encoding="utf-8") as stream:
            json.dump(output, stream, indent=2, allow_nan=False)
        return output
    finally:
        adata.file.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default="data/processed/nsclc_feat.h5ad")
    parser.add_argument("--crosswalk", default="data/processed/nsclc_v2/specimen_patient_crosswalk.csv")
    parser.add_argument("--normalized-out", default="data/processed/nsclc_v2/nsclc_log1p_norm.h5ad")
    parser.add_argument("--feature-out", default="data/features/nsclc_v2/nsclc_feature_store_v2.json")
    parser.add_argument("--clinical", default="docs/target_universe/clinical_four_indication_draft_v3.csv")
    parser.add_argument("--pathways", default="data/pathways/kegg_hsa_universe.gmt")
    parser.add_argument("--embeddings", default="data/embeddings/gene2vec_dim_200_iter_9.txt")
    parser.add_argument("--chunk-rows", type=int, default=512)
    args = parser.parse_args()
    targets = {"EGFR", "MET", "ERBB2", "ERBB3", "PDCD1", "VEGFA", "CD274", "CTLA4", "TIGIT", "TNFRSF9", "LAG3"}
    normalized_path = Path(args.normalized_out)
    manifest_path = normalized_path.with_name("processing_manifest.json")
    feature_path = Path(args.feature_out)
    if feature_path.exists():
        parser.error(f"versioned feature store already exists; refusing to overwrite: {feature_path}")
    if normalized_path.exists() != manifest_path.exists():
        parser.error("normalized checkpoint and processing manifest must both exist or both be absent")
    if normalized_path.exists():
        with open(manifest_path, encoding="utf-8") as stream:
            manifest = json.load(stream)
        expected = manifest.get("source", {})
        if expected.get("source_sha256") != sha256_file(args.source):
            parser.error("existing normalized checkpoint was made from a different raw source")
        if expected.get("crosswalk_sha256") != sha256_file(args.crosswalk):
            parser.error("existing normalized checkpoint was made from a different crosswalk")
        if expected.get("output_sha256") != sha256_file(normalized_path):
            parser.error("existing normalized checkpoint checksum does not match its manifest")
        check = ad.read_h5ad(normalized_path, backed="r")
        try:
            if check.uns.get("bspai_nsclc_v2", {}).get("processing_version") != PROCESSING_VERSION:
                parser.error("existing normalized checkpoint has an unexpected processing version")
            validate_gene_ids(check.var_names, targets)
        finally:
            check.file.close()
        preprocessing = expected
        print(f"resuming from validated normalized checkpoint: {normalized_path}", flush=True)
    else:
        preprocessing = normalize_h5ad_chunked(
            args.source, normalized_path, args.crosswalk, targets, args.chunk_rows
        )
        manifest = {
            "processing_version": PROCESSING_VERSION,
            "feature_store_version": FEATURE_STORE_VERSION,
            "source": preprocessing,
            "target_sum": TARGET_SUM,
            "log_transform": "natural log1p",
            "target_genes": sorted(targets),
            "python": __import__("sys").version,
            "numpy": np.__version__,
            "scipy": __import__("scipy").__version__,
            "anndata": ad.__version__,
            "pandas": pd.__version__,
            "matrix_writer": "chunked sparse CSR H5AD",
            "processing_script_sha256": sha256_file(__file__),
        }
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        with open(manifest_path, "x", encoding="utf-8") as stream:
            json.dump(manifest, stream, indent=2, allow_nan=False)
    print(json.dumps(preprocessing, indent=2))
    feature_store = build_versioned_feature_store(
        args.normalized_out, args.crosswalk, args.clinical, args.feature_out,
        args.pathways, args.embeddings,
    )
    print(f"wrote {args.feature_out}: {len(feature_store['rows'])} pair rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
