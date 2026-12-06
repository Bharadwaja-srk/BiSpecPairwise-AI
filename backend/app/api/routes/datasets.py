"""Read-only dataset metadata endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.services.clustering_results import get_clustering_summary
from app.services.dataset_metadata import get_dataset_metadata, get_dataset_samples
from app.services.expression_analysis import ExpressionAnalysisError, get_dataset_gene_coverage
from app.services.target_store import FeatureStoreError

router = APIRouter()


@router.get("/datasets/{indication}")
def dataset_metadata(indication: str) -> dict:
    """Return compact verified metadata for one selected indication."""
    try:
        return get_dataset_metadata(indication)
    except FeatureStoreError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail={"code": exc.code, "message": str(exc)},
        ) from exc


@router.get("/datasets/{indication}/samples")
def dataset_samples(indication: str) -> dict:
    """Return distinct sample/specimen identifiers and their verified metadata."""
    try:
        return get_dataset_samples(indication)
    except FeatureStoreError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail={"code": exc.code, "message": str(exc)},
        ) from exc


@router.get("/datasets/{indication}/clustering")
def dataset_clustering(indication: str) -> dict:
    """Return computational clustering availability, results, and validation limits."""
    try:
        return get_clustering_summary(indication)
    except FeatureStoreError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail={"code": exc.code, "message": str(exc)},
        ) from exc


@router.get("/datasets/{indication}/target-gene-coverage")
def dataset_target_gene_coverage(indication: str) -> dict:
    """Return exact draft-candidate symbol presence in a configured expression matrix."""
    try:
        return get_dataset_gene_coverage(indication).model_dump()
    except ExpressionAnalysisError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail={"code": exc.code, "message": str(exc)},
        ) from exc
