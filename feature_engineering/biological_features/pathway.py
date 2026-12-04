"""Pathway / mechanism features (Zhang et al. 2024).

The score is generic over the pathway sets supplied through GMT/CSV adapters.
The current feature stores record a KEGG GMT; no GO resource or GO-specific
loader is configured. Memberships are never fabricated. A loaded resource
with no pair overlap yields zero; missing resources are recorded separately.
"""
from __future__ import annotations

import csv
import hashlib
from pathlib import Path
from typing import Dict, Set


def load_gmt(path: str) -> Dict[str, Set[str]]:
    """Load GMT file -> {pathway_id: {genes}}."""
    pathways: Dict[str, Set[str]] = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) >= 3:
                pathways[parts[0]] = set(parts[2:])
    return pathways


def pathway_resource_provenance(path: str | None, pathways: Dict[str, Set[str]] | None) -> dict:
    """Describe the actual GMT source; no source is distinct from zero overlap."""
    if path is None or not str(path).strip():
        return {
            "status": "unavailable",
            "format": None,
            "path": None,
            "pathway_count": 0,
            "gene_count": 0,
            "sha256": None,
            "reason": "no pathway resource was supplied; zero values are fallback placeholders",
        }
    resource = Path(path)
    if not resource.is_file():
        raise FileNotFoundError(f"pathway GMT resource does not exist: {resource}")
    if not pathways:
        raise ValueError(f"pathway GMT resource contains no valid pathway records: {resource}")
    genes = set().union(*pathways.values()) if pathways else set()
    digest = hashlib.sha256(resource.read_bytes()).hexdigest()
    return {
        "status": "loaded",
        "format": "GMT",
        "path": str(resource),
        "resource_id": resource.name,
        "pathway_count": len(pathways),
        "gene_count": len(genes),
        "sha256": digest,
        "reason": None,
    }


def load_csv_membership(path: str, pathway_col: str = "pathway",
                        gene_col: str = "gene") -> Dict[str, Set[str]]:
    pathways: Dict[str, Set[str]] = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            pathways.setdefault(row[pathway_col], set()).add(row[gene_col])
    return pathways


def pathway_features(
    gene1: str, gene2: str, pathways: Dict[str, Set[str]]
) -> dict:
    shared = sum(1 for genes in pathways.values()
                 if gene1 in genes and gene2 in genes)
    union = sum(1 for genes in pathways.values()
                if gene1 in genes or gene2 in genes)
    jaccard = (shared / union) if union else 0.0
    return {
        "pathway_shared_count": float(shared),
        "pathway_jaccard": float(jaccard),
        "pathway_similarity": float(jaccard),  # alias used by feature_builder
    }
