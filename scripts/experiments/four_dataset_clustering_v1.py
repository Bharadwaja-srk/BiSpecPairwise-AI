#!/usr/bin/env python
"""Reproducible cell-level clustering for the four BSPAI indications.

Scope:
  - NSCLC and HNSCC: reuse the Leiden assignments already stored in their
    canonical checkpoints, then validate graph/assignment provenance and
    stability. No source artifact is modified.
  - PDAC and HCC: compute graph + Leiden clusters on the stored 50-component
    PCA representation of the configured input artifact.
  - Each dataset is clustered independently. No datasets are merged, no
    expression values are compared across datasets, and no cell-type labels
    are inferred.
  - Outputs are new files under data/processed/experiments/clustering_v1/.
    Canonical AnnData checkpoints are opened read-only and never rewritten.

Environment:
  This producer requires Scanpy 1.11.5 with NumPy 2.4.6 / SciPy 1.16.3
  (the PCA producer stack). It includes a narrow runtime compatibility shim
  for SciPy's csr_array.getnnz removal; no source file is patched.

Usage (from the repository root):
  python scripts/experiments/four_dataset_clustering_v1.py --indication all
  python scripts/experiments/four_dataset_clustering_v1.py --indication HCC
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import platform
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import scipy
import scipy.sparse as sp

# Scanpy 1.11.5 calls CSRBase.getnnz, which SciPy 1.16 removed from csr_array.
# Pynndescent returns csr_array for n_obs >= 8192. This shim restores the
# equivalent read-only method for the duration of this producer only.
if not hasattr(sp.csr_array, "getnnz"):
    def _csr_array_getnnz(self, axis=None):  # type: ignore[no-untyped-def]
        if axis is None:
            return self.nnz
        if axis == 0:
            return np.bincount(self.indices, minlength=self.shape[1])
        if axis == 1:
            return np.diff(self.indptr)
        raise ValueError("axis must be 0, 1, or None")

    sp.csr_array.getnnz = _csr_array_getnnz  # type: ignore[attr-defined]

import anndata as ad  # noqa: E402
import igraph  # noqa: E402
import leidenalg  # noqa: E402
import scanpy as sc  # noqa: E402
from sklearn.metrics import adjusted_mutual_info_score, adjusted_rand_score, silhouette_score  # noqa: E402

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = Path("data/processed/experiments/clustering_v1")
SCHEMA_VERSION = "bspai_clustering_v1"
GENERATOR = "four_dataset_clustering_v1"
RESOLUTION = 0.5
GRAPH_NEIGHBORS = 15
RANDOM_STATE = 0
N_ITERATIONS_IGRAPH = 2
SILHOUETTE_SAMPLE = 5000
SUBSAMPLE_VALIDATION = 20000
MIN_DETERMINISM_ARI = 0.99
MIN_STABILITY_ARI = 0.60


@dataclass(frozen=True)
class DatasetConfig:
    indication: str
    accession: str
    input_artifact: str
    canonical_checkpoint: str
    sample_column: str
    reuse_existing: bool
    existing_cluster_column: str | None
    representation_note: str
    population_note: str
    dataset_limitations: tuple[str, ...]


CONFIGS: dict[str, DatasetConfig] = {
    "NSCLC": DatasetConfig(
        indication="NSCLC",
        accession="GSE131907",
        input_artifact="data/processed/nsclc.h5ad",
        canonical_checkpoint="data/processed/nsclc.h5ad",
        sample_column="Sample",
        reuse_existing=True,
        existing_cluster_column="leiden",
        representation_note="Stored obsm['X_pca'] (50 components) from the canonical 208,505-cell NSCLC checkpoint.",
        population_note="All 208,505 cells across the source sample origins (nLung, tLung, tL/B, nLN, mLN, PE, mBrain) are included; no origin or cell-type selection was applied.",
        dataset_limitations=(
            "Author-provided Cell_type columns exist in the source artifact but were not used to build or name these clusters.",
            "Clusters may reflect sample, origin, dissociation, or other technical structure; biological cell types are not assigned.",
        ),
    ),
    "PDAC": DatasetConfig(
        indication="PDAC",
        accession="GSE205013",
        input_artifact="data/processed/experiments/pdac_200k_pca_test.h5ad",
        canonical_checkpoint="data/processed/experiments/pdac_200k.h5ad",
        sample_column="sample_id",
        reuse_existing=False,
        existing_cluster_column=None,
        representation_note="Stored obsm['X_pca'] (50 components) from the verified PDAC 200,000-cell PCA test artifact, which is a separate derivative of the canonical 200,000-cell checkpoint.",
        population_note="All 200,000 downsampled cells and 27 source sample IDs are included; no sample, treatment, or cell-type selection was applied.",
        dataset_limitations=(
            "The canonical PDAC checkpoint lacks PCA/neighbors; clustering uses the separate verified PCA test artifact derived from it.",
            "The obs 'sample' field is a processing batch, not a biological or treatment label; the sample_id field identifies source samples.",
            "No verified cell-type or normal-pancreas annotations are attached, so clusters cannot be interpreted as tissue or cell populations.",
        ),
    ),
    "HNSCC": DatasetConfig(
        indication="HNSCC",
        accession="GSE164690",
        input_artifact="data/processed/hnscc.h5ad",
        canonical_checkpoint="data/processed/hnscc.h5ad",
        sample_column="sample",
        reuse_existing=True,
        existing_cluster_column="leiden",
        representation_note="Stored obsm['X_pca'] (50 components) from the canonical 143,441-cell HNSCC checkpoint.",
        population_note="All 143,441 cells and 51 GEO library/sample IDs are included; the cohort contains PBL and tumor-derived fractions, and no fraction selection was applied.",
        dataset_limitations=(
            "Tissue/fraction annotations are not attached to these observations; clusters may reflect PBL versus tumor fraction or library structure.",
            "No cluster-to-cell-type map exists in the repository; cluster IDs are not biological labels.",
        ),
    ),
    "HCC": DatasetConfig(
        indication="HCC",
        accession="GSE156625",
        input_artifact="data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad",
        canonical_checkpoint="data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad",
        sample_column="patient_tumorsection",
        reuse_existing=False,
        existing_cluster_column=None,
        representation_note="Stored obsm['X_pca'] (50 components) from the canonical 73,589-cell HCC checkpoint.",
        population_note="All 73,589 cells, including tumor, adjacent-normal, and healthy-donor HN1 cells, are included; no lineage or tissue selection was applied.",
        dataset_limitations=(
            "The canonical HCC checkpoint has no graph or cluster assignments; the legacy hcc.h5ad author Louvain clusters are a separate artifact and are not reused.",
            "Tumor, adjacent-normal, and HN1 cells are clustered together; clusters are not malignant-cell or cell-type calls.",
        ),
    ),
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_file(path: Path, chunk_size: int = 8 * 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(chunk_size), b""):
            digest.update(block)
    return digest.hexdigest()


def file_sha256(path: Path) -> str:
    return sha256_file(path)


def finite_number(value: float | None) -> float | None:
    if value is None:
        return None
    value = float(value)
    return value if math.isfinite(value) else None


def load_artifact(config: DatasetConfig) -> dict[str, Any]:
    path = PROJECT_ROOT / config.input_artifact
    if not path.is_file():
        raise FileNotFoundError(f"Configured input artifact is missing: {config.input_artifact}")
    adata = ad.read_h5ad(path, backed="r")
    try:
        if "X_pca" not in adata.obsm:
            raise ValueError(f"{config.indication} input artifact has no obsm['X_pca'].")
        pca = np.asarray(adata.obsm["X_pca"], dtype=np.float32)
        if pca.ndim != 2 or pca.shape[0] != adata.n_obs or pca.shape[1] < 2:
            raise ValueError(f"{config.indication} X_pca has unexpected shape {pca.shape}.")
        if not np.isfinite(pca).all():
            raise ValueError(f"{config.indication} X_pca contains non-finite values.")
        if not adata.obs_names.is_unique:
            raise ValueError(f"{config.indication} observation names are not unique.")
        if config.sample_column not in adata.obs:
            raise ValueError(f"{config.indication} sample column {config.sample_column!r} is missing.")
        samples = adata.obs[config.sample_column].astype(str).to_numpy()
        if any(value.strip() == "" or value.lower() == "nan" for value in samples):
            raise ValueError(f"{config.indication} sample column contains blank or missing values.")
        existing_labels = None
        if config.reuse_existing:
            column = config.existing_cluster_column
            if column is None or column not in adata.obs:
                raise ValueError(f"{config.indication} existing cluster column is missing.")
            existing_labels = adata.obs[column].astype(str).to_numpy()
            if any(value.strip() == "" or value.lower() == "nan" for value in existing_labels):
                raise ValueError(f"{config.indication} existing cluster column has missing values.")
        graph = None
        if config.reuse_existing:
            if "connectivities" not in adata.obsp:
                raise ValueError(f"{config.indication} existing graph obsp['connectivities'] is missing.")
            graph = adata.obsp["connectivities"]
            if hasattr(graph, "to_memory"):
                graph = graph.to_memory()
            graph = sp.csr_matrix(graph)
            if graph.shape != (adata.n_obs, adata.n_obs) or graph.nnz == 0:
                raise ValueError(f"{config.indication} stored graph has an invalid shape or is empty.")
        variance_ratio_sum = None
        if "pca" in adata.uns and isinstance(adata.uns["pca"], dict):
            variance_ratio = adata.uns["pca"].get("variance_ratio")
            if variance_ratio is not None:
                values = np.asarray(variance_ratio, dtype=float)
                if values.ndim == 1 and values.size and np.isfinite(values).all():
                    variance_ratio_sum = float(values.sum())
        return {
            "path": path,
            "n_obs": int(adata.n_obs),
            "n_vars": int(adata.n_vars),
            "obs_names": adata.obs_names.to_numpy().copy(),
            "samples": samples,
            "pca": pca,
            "variance_ratio_sum": variance_ratio_sum,
            "existing_labels": existing_labels,
            "graph": graph,
        }
    finally:
        adata.file.close()


def make_minimal_adata(pca: np.ndarray, names: np.ndarray, graph: sp.csr_matrix | None = None) -> ad.AnnData:
    adata = ad.AnnData(X=np.zeros((pca.shape[0], 0), dtype=np.float32))
    adata.obsm["X_pca"] = pca
    adata.obs_names = names
    if graph is not None:
        adata.obsp["connectivities"] = graph
        adata.uns["neighbors"] = {
            "connectivities_key": "connectivities",
            "distances_key": "distances",
            "params": {"method": "umap", "metric": "euclidean", "n_neighbors": GRAPH_NEIGHBORS, "random_state": RANDOM_STATE},
        }
    return adata


def run_leiden(
    adata: ad.AnnData, *, flavor: str, seed: int, key: str, n_iterations: int, directed: bool,
) -> np.ndarray:
    sc.tl.leiden(
        adata,
        resolution=RESOLUTION,
        random_state=seed,
        key_added=key,
        flavor=flavor,
        directed=directed,
        use_weights=True,
        n_iterations=n_iterations,
        neighbors_key="neighbors",
    )
    return adata.obs[key].astype(str).to_numpy()


def graph_metrics(graph: sp.csr_matrix, labels: np.ndarray) -> tuple[float | None, float | None]:
    """Return (modularity, mean neighbor label agreement)."""
    n_obs = graph.shape[0]
    unique = np.unique(labels)
    codes = np.searchsorted(unique, labels)
    one_hot = np.zeros((n_obs, len(unique)), dtype=np.float32)
    one_hot[np.arange(n_obs), codes] = 1.0
    weighted_same = np.asarray(graph @ one_hot, dtype=np.float64)
    same = weighted_same[np.arange(n_obs), codes]
    totals = np.asarray(graph.sum(axis=1), dtype=np.float64).ravel()
    valid = totals > 0
    agreement = float(np.mean(same[valid] / totals[valid])) if valid.any() else None

    upper = sp.triu(graph, k=1).tocoo()
    if upper.nnz == 0:
        return None, agreement
    graph_igraph = igraph.Graph(n=n_obs, edges=list(zip(upper.row.tolist(), upper.col.tolist())), directed=False)
    graph_igraph.es["weight"] = upper.data.astype(float).tolist()
    membership = codes.tolist()
    modularity = float(graph_igraph.modularity(membership, weights="weight"))
    return modularity, agreement


def cluster_size_summary(labels: np.ndarray) -> tuple[dict[str, int], dict[str, int | float]]:
    counts = pd.Series(labels).value_counts().sort_index()
    sizes = [int(value) for value in counts.to_numpy()]
    summary = {
        "min": int(min(sizes)),
        "median": float(np.median(sizes)),
        "max": int(max(sizes)),
        "clusters_lt_10_cells": int(sum(1 for value in sizes if value < 10)),
        "singleton_clusters": int(sum(1 for value in sizes if value == 1)),
    }
    return {str(key): int(value) for key, value in counts.items()}, summary


def silhouettes(pca: np.ndarray, labels: np.ndarray) -> float | None:
    if len(set(labels)) < 2:
        return None
    if pca.shape[0] > SILHOUETTE_SAMPLE:
        rng = np.random.default_rng(RANDOM_STATE)
        index = np.sort(rng.choice(pca.shape[0], size=SILHOUETTE_SAMPLE, replace=False))
        pca = pca[index]
        labels = labels[index]
    codes = np.unique(labels, return_inverse=True)[1]
    return finite_number(silhouette_score(pca, codes, metric="euclidean"))


def subsample_validation(
    pca: np.ndarray, graph: sp.csr_matrix, existing_labels: np.ndarray,
) -> dict[str, float | None]:
    """Check determinism and seed sensitivity on a fixed induced subgraph."""
    n_obs = pca.shape[0]
    size = min(SUBSAMPLE_VALIDATION, n_obs)
    rng = np.random.default_rng(RANDOM_STATE)
    index = np.sort(rng.choice(n_obs, size=size, replace=False))
    sub_pca = pca[index]
    sub_graph = sp.csr_matrix(graph[index][:, index])
    sub_existing = existing_labels[index]
    sub = make_minimal_adata(sub_pca, np.asarray([str(i) for i in range(size)]), sub_graph)

    repeated_a = run_leiden(sub, flavor="leidenalg", seed=RANDOM_STATE, key="sub_repeat_a", n_iterations=-1, directed=True)
    repeated_b = run_leiden(sub, flavor="leidenalg", seed=RANDOM_STATE, key="sub_repeat_b", n_iterations=-1, directed=True)
    seeded = run_leiden(sub, flavor="leidenalg", seed=1, key="sub_seed1", n_iterations=-1, directed=True)
    return {
        "determinism_ari": finite_number(adjusted_rand_score(repeated_a, repeated_b)),
        "seed_stability_ari": finite_number(adjusted_rand_score(repeated_a, seeded)),
        "existing_label_stability_ari": finite_number(adjusted_rand_score(sub_existing, repeated_a)),
    }


def write_labels(
    output_path: Path, names: np.ndarray, labels: np.ndarray, samples: np.ndarray, config: DatasetConfig,
) -> tuple[str, str]:
    """Write deterministic gzip CSV and return (file_sha256, assignment_sha256)."""
    frame = pd.DataFrame({"cell_id": names, "cluster": labels, "sample_id": samples})
    output_path.parent.mkdir(parents=True, exist_ok=True)
    csv_bytes = frame.to_csv(index=False, lineterminator="\n").encode("utf-8")
    with output_path.open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=9) as handle:
            handle.write(csv_bytes)
    assignment_digest = hashlib.sha256()
    for cell_id, cluster, sample_id in zip(frame["cell_id"], frame["cluster"], frame["sample_id"]):
        assignment_digest.update(f"{cell_id}\t{cluster}\t{sample_id}\n".encode("utf-8"))
    return file_sha256(output_path), assignment_digest.hexdigest()


def validate_and_status(
    *, alignment_ok: bool, checks: dict[str, Any], metrics: dict[str, float | None],
) -> tuple[str, list[str]]:
    failures: list[str] = []
    if not alignment_ok:
        failures.append("Observation or label alignment failed.")
    if checks.get("graph_present") is not True:
        failures.append("A neighbor graph is not present.")
    if checks.get("input_hash_valid") is not True:
        failures.append("The input artifact hash could not be verified.")
    if checks.get("output_hash_valid") is not True:
        failures.append("The output assignment hash could not be verified.")
    determinism = metrics.get("determinism_ari")
    stability = metrics.get("seed_stability_ari")
    if determinism is None or determinism < MIN_DETERMINISM_ARI:
        failures.append(f"Same-seed determinism ARI is below {MIN_DETERMINISM_ARI}.")
    if stability is None or stability < MIN_STABILITY_ARI:
        failures.append(f"Seed-stability ARI is below {MIN_STABILITY_ARI}.")
    if metrics.get("silhouette_score") is None:
        failures.append("Silhouette score could not be computed.")
    if metrics.get("modularity") is None:
        failures.append("Graph modularity could not be computed.")
    status = "validated_computational" if not failures else "computed_unvalidated"
    return status, failures


def process(config: DatasetConfig, output_dir: Path) -> dict[str, Any]:
    input_path = PROJECT_ROOT / config.input_artifact
    input_hash = file_sha256(input_path)
    data = load_artifact(config)
    n_obs = data["n_obs"]
    names = data["obs_names"]
    labels_source = data["existing_labels"]
    graph = data["graph"]
    pca = data["pca"]

    altitude: dict[str, Any] = {}
    checks: dict[str, Any] = {"input_hash_valid": True, "graph_present": graph is not None}
    existing_parameters: dict[str, Any] | None = None

    existing_uns = None
    if config.reuse_existing:
        # Re-read only the small parameter records; the matrix remains untouched.
        adata = ad.read_h5ad(input_path, backed="r")
        try:
            existing_uns = {
                "neighbors": _plain(adata.uns.get("neighbors", {}).get("params")) if "neighbors" in adata.uns else None,
                "leiden": _plain(adata.uns.get("leiden", {}).get("params")) if "leiden" in adata.uns else None,
                "clustered_marker": bool(adata.uns.get("bspai_clustered", False)),
            }
        finally:
            adata.file.close()
        existing_parameters = existing_uns
        altitude["reused"] = True
        altitude["existing_cluster_column"] = config.existing_cluster_column
        altitude["existing_parameters"] = existing_uns
        labels = labels_source
        # Alternate-backend stability on the full stored graph.
        full = make_minimal_adata(pca, names, graph)
        alternative = run_leiden(full, flavor="igraph", seed=RANDOM_STATE, key="alt", n_iterations=N_ITERATIONS_IGRAPH, directed=False)
        alternate_backend_ari = finite_number(adjusted_rand_score(labels, alternative))
        sub = subsample_validation(pca, graph, labels)
        determinism = sub["determinism_ari"]
        seed_stability = sub["seed_stability_ari"]
        metrics = {
            "determinism_ari": determinism,
            "seed_stability_ari": seed_stability,
            "alternate_backend_stability_ari": alternate_backend_ari,
            "existing_label_subsample_stability_ari": sub["existing_label_stability_ari"],
        }
        altitude["algorithm"] = {
            "name": "leiden",
            "implementation": "stored Scanpy Leiden assignments; validated with Scanpy tl.leiden",
            "flavor": "leidenalg (stored assignments); igraph backend used for stability re-run",
            "resolution": RESOLUTION,
            "random_state": RANDOM_STATE,
            "n_iterations": -1,
            "directed": True,
            "use_weights": True,
            "cluster_key": config.existing_cluster_column,
        }
        altitude["graph"] = {
            "method": "stored Scanpy neighbors graph",
            "n_neighbors": GRAPH_NEIGHBORS,
            "metric": "euclidean",
            "random_state": RANDOM_STATE,
            "connectivities_key": "connectivities",
            "n_edges": int(graph.nnz),
        }
    else:
        altitude["reused"] = False
        altitude["existing_cluster_column"] = None
        altitude["existing_parameters"] = None
        adata = make_minimal_adata(pca, names)
        sc.pp.neighbors(adata, n_neighbors=GRAPH_NEIGHBORS, use_rep="X_pca", random_state=RANDOM_STATE)
        graph = sp.csr_matrix(adata.obsp["connectivities"])
        checks["graph_present"] = True
        labels = run_leiden(adata, flavor="igraph", seed=RANDOM_STATE, key="leiden", n_iterations=N_ITERATIONS_IGRAPH, directed=False)
        repeated = run_leiden(adata, flavor="igraph", seed=RANDOM_STATE, key="leiden_repeat", n_iterations=N_ITERATIONS_IGRAPH, directed=False)
        seeded = run_leiden(adata, flavor="igraph", seed=1, key="leiden_seed1", n_iterations=N_ITERATIONS_IGRAPH, directed=False)
        metrics = {
            "determinism_ari": finite_number(adjusted_rand_score(labels, repeated)),
            "seed_stability_ari": finite_number(adjusted_rand_score(labels, seeded)),
            "alternate_backend_stability_ari": None,
            "existing_label_subsample_stability_ari": None,
        }
        altitude["algorithm"] = {
            "name": "leiden",
            "implementation": "scanpy.tl.leiden",
            "flavor": "igraph",
            "resolution": RESOLUTION,
            "random_state": RANDOM_STATE,
            "n_iterations": N_ITERATIONS_IGRAPH,
            "directed": False,
            "use_weights": True,
            "cluster_key": "leiden",
        }
        altitude["graph"] = {
            "method": "scanpy.pp.neighbors",
            "n_neighbors": GRAPH_NEIGHBORS,
            "metric": "euclidean",
            "transformer": "pynndescent",
            "random_state": RANDOM_STATE,
            "connectivities_key": "connectivities",
            "n_edges": int(graph.nnz),
        }

    labels = np.asarray(labels, dtype=str)
    alignment_ok = (
        len(names) == n_obs
        and len(labels) == n_obs
        and len(data["samples"]) == n_obs
        and len(set(labels.tolist())) > 1
    )
    cluster_sizes, size_summary = cluster_size_summary(labels)
    modularity, agreement = graph_metrics(graph, labels)
    metrics.update({
        "silhouette_score": silhouettes(pca, labels),
        "modularity": modularity,
        "neighbor_label_agreement": agreement,
        "cluster_sample_ami": finite_number(adjusted_mutual_info_score(labels, data["samples"])),
        "n_clusters": len(cluster_sizes),
        "n_cells": n_obs,
    })

    output_name = f"{config.indication.lower()}_clusters_v1.csv.gz"
    output_path = output_dir / output_name
    output_hash, assignment_hash = write_labels(output_path, names, labels, data["samples"], config)
    checks["output_hash_valid"] = True

    status, failures = validate_and_status(
        alignment_ok=alignment_ok,
        checks=checks,
        metrics=metrics,
    )
    if config.reuse_existing:
        alt = metrics.get("alternate_backend_stability_ari")
        if alt is None or alt < MIN_STABILITY_ARI:
            status = "computed_unvalidated"
            failures.append(f"Alternate-backend stability ARI is below {MIN_STABILITY_ARI}.")

    canonical_path = PROJECT_ROOT / config.canonical_checkpoint
    canonical_hash = input_hash if canonical_path == input_path else file_sha256(canonical_path)
    report = {
        "schema_version": SCHEMA_VERSION,
        "generator": GENERATOR,
        "created_utc": utc_now(),
        "indication": config.indication,
        "dataset_accession": config.accession,
        "input_artifact": config.input_artifact,
        "input_sha256": input_hash,
        "input_size_bytes": int(input_path.stat().st_size),
        "input_shape": [n_obs, data["n_vars"]],
        "canonical_checkpoint": config.canonical_checkpoint,
        "canonical_checkpoint_sha256": canonical_hash,
        "representation": {
            "key": "X_pca",
            "n_components": int(pca.shape[1]),
            "dtype": "float32",
            "variance_ratio_sum": data["variance_ratio_sum"],
            "note": config.representation_note,
        },
        "population_note": config.population_note,
        "reuse": altitude["reused"],
        "existing_cluster_column": altitude["existing_cluster_column"],
        "existing_parameters": altitude["existing_parameters"],
        "graph": altitude["graph"],
        "algorithm": altitude["algorithm"],
        "parameters": {
            "n_neighbors": GRAPH_NEIGHBORS,
            "resolution": RESOLUTION,
            "random_state": RANDOM_STATE,
            "n_iterations": altitude["algorithm"]["n_iterations"],
            "directed": altitude["algorithm"]["directed"],
            "use_weights": True,
            "representation": "X_pca",
        },
        "software": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "pandas": pd.__version__,
            "anndata": ad.__version__,
            "scanpy": sc.__version__,
            "leidenalg": leidenalg.version,
            "igraph": igraph.__version__,
        },
        "observation_alignment": {
            "input_n_obs": n_obs,
            "output_n_obs": int(len(labels)),
            "unique_input_obs_names": bool(len(set(names.tolist())) == n_obs),
            "obs_names_sha256": hashlib.sha256("\n".join(map(str, names)).encode("utf-8")).hexdigest(),
            "missing_labels": int(sum(1 for value in labels if value.strip() == "" or value.lower() == "nan")),
            "label_set_count": len(cluster_sizes),
            "all_cells_labeled": alignment_ok,
            "sample_id_count": int(len(set(data["samples"].tolist()))),
        },
        "clusters": {
            "count": len(cluster_sizes),
            "sizes": cluster_sizes,
            "size_summary": size_summary,
        },
        "validation": {
            "status": status,
            "checks": checks,
            "metrics": metrics,
            "thresholds": {
                "min_determinism_ari": MIN_DETERMINISM_ARI,
                "min_stability_ari": MIN_STABILITY_ARI,
                "silhouette_sample_size": SILHOUETTE_SAMPLE,
                "subsample_validation_size": SUBSAMPLE_VALIDATION if config.reuse_existing else None,
            },
            "failures": failures,
            "note": "Computational validation only: structural alignment, determinism, stability, silhouette, modularity, and graph agreement. It is not biological validation.",
        },
        "biological_interpretation": {
            "status": "not_independently_validated",
            "cell_type_labels_provided": False,
            "note": "Cluster IDs are arbitrary computational assignments. No independent marker, histology, or cell-type validation was performed.",
        },
        "output_artifact": (
            output_path.relative_to(PROJECT_ROOT).as_posix()
            if output_path.is_relative_to(PROJECT_ROOT) else str(output_path.as_posix())
        ),
        "output_sha256": output_hash,
        "assignment_sha256": assignment_hash,
        "output_size_bytes": int(output_path.stat().st_size),
        "limitations": [
            "Each indication was clustered independently; no datasets or expression values were merged or compared.",
            "Clusters are exploratory computational groupings, not validated biological cell types, target activity, efficacy, safety, or clinical labels.",
            "No supervised target-pair ranking model or synthetic clinical label was used.",
            *config.dataset_limitations,
        ],
    }
    report_path = output_dir / f"{config.indication.lower()}_clustering_v1.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def _plain(value: Any) -> Any:
    """Convert NumPy/AnnData parameter objects into JSON-safe structures."""
    if isinstance(value, dict):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    if isinstance(value, np.ndarray):
        return [_plain(item) for item in value.tolist()]
    if isinstance(value, np.generic):
        return value.item()
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--indication", choices=[*CONFIGS, "all"], default="all")
    parser.add_argument("--output-dir", type=Path, default=PROJECT_ROOT / OUTPUT_DIR)
    args = parser.parse_args(argv)
    selections = list(CONFIGS) if args.indication == "all" else [args.indication]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    failures: list[str] = []
    for indication in selections:
        print(f"[{indication}] starting", flush=True)
        try:
            report = process(CONFIGS[indication], args.output_dir)
        except Exception as exc:  # noqa: BLE001 - CLI must report and stop without fallback
            failures.append(f"{indication}: {type(exc).__name__}: {exc}")
            print(f"[{indication}] FAILED: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
            continue
        print(
            f"[{indication}] {report['validation']['status']} · "
            f"{report['clusters']['count']} clusters · "
            f"determinism ARI {report['validation']['metrics']['determinism_ari']:.3f} · "
            f"seed ARI {report['validation']['metrics']['seed_stability_ari']:.3f} · "
            f"output {report['output_artifact']}",
            flush=True,
        )
    if failures:
        print("Clustering failed for: " + "; ".join(failures), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
