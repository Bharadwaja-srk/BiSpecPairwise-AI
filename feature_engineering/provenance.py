"""Validation helpers for feature-source provenance and reference selection."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any


def _looks_like_blood_reference(text: str) -> bool:
    normalized = " ".join(text.lower().replace("_", " ").replace("-", " ").split())
    return "pbl" in normalized or "peripheral blood" in normalized or "blood" in normalized


def validate_normal_reference_configuration(
    normal_selector: str | None,
    tumor_selector: str | None,
    reference_type: str | None,
    source: str | None,
) -> dict[str, Any]:
    """Require explicit, separate tumor and tissue-normal selectors.

    A missing configuration is represented as unavailable. A supplied but
    malformed or blood-based reference is rejected instead of being scored.
    """
    supplied = (normal_selector, tumor_selector, reference_type, source)
    if not any(value is not None and str(value).strip() for value in supplied):
        return {"status": "unavailable", "reason": "no normal reference was supplied"}
    if any(value is None or not str(value).strip() for value in supplied):
        raise ValueError(
            "a safety reference requires --normal-obs, --tumor-obs, "
            "--normal-reference-type, and --normal-reference-source"
        )
    if reference_type not in {"adjacent_tissue", "matched_tissue"}:
        raise ValueError("normal reference type must be adjacent_tissue or matched_tissue; blood/PBL is unsupported")
    if _looks_like_blood_reference(" ".join((normal_selector, tumor_selector, source))):
        raise ValueError("PBL/peripheral blood cannot be used as a normal head-and-neck tissue reference")

    def parse_selector(selector: str, label: str) -> tuple[str, str]:
        parts = selector.split(":", 1)
        if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
            raise ValueError(f"{label} selector must use OBS_COLUMN:VALUE format")
        return parts[0].strip(), parts[1].strip()

    normal_column, normal_value = parse_selector(str(normal_selector), "normal")
    tumor_column, tumor_value = parse_selector(str(tumor_selector), "tumor")
    if normal_column != tumor_column:
        raise ValueError("tumor and normal selectors must use the same observation column")
    return {
        "status": "configured",
        "column": normal_column,
        "normal_value": normal_value,
        "tumor_value": tumor_value,
        "reference_type": reference_type,
        "source": str(source).strip(),
    }


def resolve_normal_masks(
    obs: Mapping[str, Any], configuration: dict[str, Any]
) -> tuple[Any, Any, dict[str, Any]]:
    """Resolve non-overlapping tumor/normal masks from AnnData obs metadata."""
    import numpy as np

    if configuration.get("status") == "unavailable":
        return None, None, configuration
    column = configuration["column"]
    if column not in obs:
        raise ValueError(f"normal/tumor observation column {column!r} is absent from the input matrix")
    values = np.asarray(obs[column].astype(str))
    normal_mask = values == configuration["normal_value"]
    tumor_mask = values == configuration["tumor_value"]
    if np.any(normal_mask & tumor_mask):
        raise ValueError("tumor and normal reference selectors overlap")
    normal_count, tumor_count = int(normal_mask.sum()), int(tumor_mask.sum())
    if not normal_count:
        raise ValueError(f"normal selector {column}:{configuration['normal_value']} matched no cells")
    if not tumor_count:
        raise ValueError(f"tumor selector {column}:{configuration['tumor_value']} matched no cells")
    resolved = {
        **configuration,
        "status": "calculated",
        "normal_cells": normal_count,
        "tumor_cells": tumor_count,
    }
    return tumor_mask, normal_mask, resolved


def population_annotation_status(
    tumor: str, observation_column: str, evidence_source: str | None = None
) -> dict[str, str | None]:
    """Never treat cluster identifiers as verified biological cell types."""
    cluster_columns = {"leiden", "louvain", "cluster", "clusters"}
    if observation_column.strip().lower() in cluster_columns:
        return {
            "status": "review_required",
            "evidence_source": evidence_source,
            "reason": f"{observation_column} values are cluster identifiers, not verified biological cell types",
        }
    if tumor.strip().upper() == "HNSCC" and not evidence_source:
        return {
            "status": "review_required",
            "evidence_source": None,
            "reason": "no verified HNSCC cell-population annotation source was supplied",
        }
    return {
        "status": "source_recorded_unverified" if evidence_source else "review_required",
        "evidence_source": evidence_source,
        "reason": None if evidence_source else "no population-annotation evidence source was supplied",
    }
