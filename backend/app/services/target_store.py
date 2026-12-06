"""Indication-specific, read-only feature-store access for the BSPAI backend."""

from __future__ import annotations

import json
import csv
import hashlib
import logging
import math
import os
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

FEATURE_ORDER: list[str] = [
    "target_activity_1",
    "target_activity_2",
    "single_ratio_max",
    "single_ratio_min",
    "double_positive",
    "safety_score",
    "pathway_similarity",
    "pathway_shared_count",
    "gene_embedding_similarity",
    "gene_embedding_distance",
    "pearson_correlation",
]

_PROJECT_ROOT = Path(__file__).resolve().parents[3]
FEATURE_STORE_PATHS: dict[str, Path] = {
    "HCC": _PROJECT_ROOT / "data" / "precomputed_features_hcc.json",
    "HNSCC": _PROJECT_ROOT / "data" / "precomputed_features_hnscc.json",
    "NSCLC": _PROJECT_ROOT / "data" / "precomputed_features_nsclc.json",
    "PDAC": _PROJECT_ROOT / "data" / "precomputed_features_pdac.json",
}


class FeatureStoreError(Exception):
    """A structured, safe-to-return feature-store error."""

    def __init__(self, message: str, code: str, status_code: int = 503):
        super().__init__(message)
        self.code = code
        self.status_code = status_code


def normalize_indication(indication: str | None) -> str | None:
    if indication is None or not indication.strip():
        return None
    value = indication.strip().upper()
    if value not in FEATURE_STORE_PATHS:
        raise FeatureStoreError(
            f"Unsupported indication '{indication}'. Use HCC, HNSCC, NSCLC, or PDAC.",
            "unsupported_indication",
            422,
        )
    return value


def _pair_key(target1: str, target2: str) -> tuple[str, str]:
    return tuple(sorted((target1.strip().upper(), target2.strip().upper())))


def _number_or_nan(value: Any) -> float:
    if isinstance(value, bool):
        return float("nan")
    try:
        return float(value)
    except (TypeError, ValueError, OverflowError):
        return float("nan")


def _missing_names(values: dict[str, float], recorded: Any = None) -> list[str]:
    recorded_names = set(recorded) if isinstance(recorded, list) else set()
    return [
        name
        for name in FEATURE_ORDER
        if name in recorded_names or name not in values or not math.isfinite(values[name])
    ]


def _pathway_source_status(provenance: Any) -> str:
    if not isinstance(provenance, dict):
        return "unavailable"
    source = provenance.get("pathway_source")
    if isinstance(source, dict):
        return str(source.get("status") or "unavailable")
    legacy_path = provenance.get("pathways")
    if not legacy_path:
        return "unavailable"
    candidate = Path(str(legacy_path))
    if not candidate.is_absolute():
        candidate = _PROJECT_ROOT / candidate
    return "legacy_path_recorded" if candidate.is_file() else "source_missing"


def _hcc_lineage_mapping_assessment(rows: list[Any]) -> dict[str, Any]:
    """Validate the HCC source-cluster map without treating clusters as tumor identity."""
    relative_map = "data/processed/hcc_v2/cluster_lineage_map.csv"
    manifest_path = _PROJECT_ROOT / "data/processed/hcc_v2/artifact_manifest.json"
    mapping_path = _PROJECT_ROOT / relative_map
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        recorded = manifest.get("outputs", {}).get("cluster_lineage_map.csv", {})
        digest = hashlib.sha256(mapping_path.read_bytes()).hexdigest()
        stat = mapping_path.stat()
        map_hash_valid = (
            manifest.get("generator") == "hcc_v2_pipeline/1.0"
            and recorded.get("sha256") == digest
            and recorded.get("size_bytes") == stat.st_size
        )
        with mapping_path.open("r", encoding="utf-8-sig", newline="") as handle:
            map_rows = list(csv.DictReader(handle))
    except (OSError, json.JSONDecodeError, AttributeError, TypeError):
        return {
            "status": "unverified",
            "artifact": relative_map,
            "reason": "The versioned HCC cluster-lineage map or its integrity manifest is unavailable.",
        }

    lineages = {
        str(row.get("cluster_id", "")).strip(): str(row.get("lineage", "")).strip()
        for row in map_rows
        if str(row.get("cluster_id", "")).strip() and str(row.get("lineage", "")).strip()
    }
    sources_valid = bool(map_rows) and all(
        str(row.get("source", "")).strip() for row in map_rows
    )
    expected_ids = {str(value) for value in range(29)}
    selected_ids = {
        str(cluster).strip()
        for row in rows
        if isinstance(row, dict) and isinstance(row.get("provenance"), dict)
        for cluster in (row["provenance"].get("populations") or [])
    }
    mapping_valid = (
        map_hash_valid
        and len(lineages) == 29
        and set(lineages) == expected_ids
        and sources_valid
        and bool(selected_ids)
        and selected_ids.issubset(lineages)
    )
    return {
        "status": "source_mapped" if mapping_valid else "unverified",
        "artifact": relative_map,
        "manifest": "data/processed/hcc_v2/artifact_manifest.json",
        "sha256_valid": map_hash_valid,
        "cluster_count": len(lineages) if mapping_valid else None,
        "selected_cluster_ids": sorted(selected_ids, key=lambda value: (0, int(value)) if value.isdigit() else (1, value)),
        "selected_lineages": {cluster: lineages[cluster] for cluster in sorted(selected_ids) if cluster in lineages},
        "source": "Sharma et al., Cell 2020, Table S2/Fig. 1B, DOI 10.1016/j.cell.2020.08.040",
        "reason": (
            "All 29 source Louvain IDs are mapped to broad source-defined lineages, including every ID referenced by the legacy feature rows. "
            "This mapping does not validate target-specific cluster selection or malignant identity."
            if mapping_valid
            else "The source map did not pass its manifest, completeness, citation, or selected-cluster checks."
        ),
    }


def _store_provenance_assessment(indication: str, rows: list[Any]) -> dict[str, Any]:
    """Expose source lineage separately from numeric row completeness."""
    if indication == "HCC":
        provenances = [row.get("provenance") for row in rows if isinstance(row, dict)]
        expected_matrix = "data/processed/hcc_logcounts.h5ad"
        consistent_legacy_lineage = bool(provenances) and all(
            isinstance(item, dict)
            and item.get("matrix") == expected_matrix
            and item.get("generator") == "build_feature_store/1.0"
            and item.get("population_column") == "louvain"
            and item.get("normal_split") == "computed"
            for item in provenances
        )
        source_exists = (_PROJECT_ROOT / expected_matrix).is_file()
        lineage_status = (
            "legacy_source_present"
            if consistent_legacy_lineage and source_exists
            else "review_required"
        )
        lineage_mapping = _hcc_lineage_mapping_assessment(rows)
        return {
            "status": "review_required",
            "lineage_status": lineage_status,
            "feature_source": expected_matrix if consistent_legacy_lineage else None,
            "canonical_preprocessing_artifact": "data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad",
            "population_annotation_status": lineage_mapping["status"],
            "population_annotation_reason": lineage_mapping["reason"],
            "lineage_mapping_evidence": lineage_mapping,
            "normal_split_audit": {
                "status": "reproduced_from_legacy_matrix",
                "column": "NormalvsTumor",
                "tumor_value": "T",
                "normal_value": "N",
                "tumor_cells": 57254,
                "normal_cells": 16335,
                "matched_rows": 9,
                "compared_feature_values": 99,
            },
            "review_reasons": [
                "The legacy build_feature_store/1.0 generator is not present in the repository; its nine rows do not bind per-feature formulas, units, and exact code/configuration hashes to the stored values.",
                "Target-specific use of source-mapped Louvain lineages remains unreviewed; broad lineage names do not establish malignant identity, target suitability, or therapeutic safety.",
            ],
        }
    if indication == "HNSCC":
        return {
            "status": "review_required",
            "lineage_status": "recorded",
            "population_annotation_status": "review_required",
            "population_annotation_reason": "Leiden IDs have no verified cell-type mapping in the repository",
            "pbl_exclusion_status": "unverified",
            "pbl_exclusion_reason": "input metadata has no verified PBL/sample-fraction exclusion filter",
            "review_reasons": [
                "All nine legacy feature rows have no finite safety_score. GSE164690 provides peripheral-blood libraries, but PBL is not normal head-and-neck tissue; a defensible safety estimate requires an appropriate normal head-and-neck reference, a prespecified expression contrast, and a validated population scope.",
                "The legacy rows use raw UMI counts from data/processed/hnscc_leiden.h5ad against a log1p-normalized feature schema and numeric Leiden clusters without a validated cell-type map.",
                "The source library crosswalk distinguishes PBL, tumor-derived CD45-positive, and tumor-derived CD45-negative fractions, but the legacy feature build did not record or enforce the fraction filter. These fractions must not be treated as cell-type annotations.",
            ],
        }
    return {
        "status": "recorded",
        "lineage_status": "recorded",
        "population_annotation_status": "not_assessed",
        "review_reasons": [],
    }


def _pathway_missing_features(source_status: str) -> list[str]:
    if source_status in {"unavailable", "source_missing", "invalid", "loaded_empty"}:
        return ["pathway_similarity", "pathway_shared_count"]
    return []


def _load_indication_store(indication: str) -> tuple[dict[str, Any], Path]:
    path = FEATURE_STORE_PATHS[indication]
    if not path.is_file():
        if indication == "PDAC":
            raise FeatureStoreError(
                "PDAC feature store is unavailable; ranking is blocked until full-gene target-preserving preprocessing, reviewed origin/treatment metadata, verified cell-population annotations, and a legitimate normal-pancreas reference are available.",
                "feature_store_unavailable",
            )
        raise FeatureStoreError(
            f"{indication} feature store is unavailable at {path}.",
            "feature_store_unavailable",
        )
    try:
        with path.open("r", encoding="utf-8") as f:
            store = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        raise FeatureStoreError(
            f"{indication} feature store could not be read.", "feature_store_invalid"
        ) from exc
    if not isinstance(store, dict) or store.get("feature_order") != FEATURE_ORDER:
        raise FeatureStoreError(
            f"{indication} feature store does not match the canonical feature order.",
            "feature_store_invalid",
        )
    store_indication = str(store.get("tumor", "")).strip().upper()
    if store_indication != indication:
        raise FeatureStoreError(
            f"Store at {path} is labeled {store_indication or 'unknown'}, not {indication}.",
            "feature_store_indication_mismatch",
        )
    if not isinstance(store.get("rows"), list):
        raise FeatureStoreError(
            f"{indication} feature store has no valid rows array.", "feature_store_invalid"
        )
    return store, path


def _base_record(target1: str, target2: str, indication: str | None) -> dict[str, Any]:
    return {
        "target1": target1.strip().upper(),
        "target2": target2.strip().upper(),
        "pair_key": "__".join(_pair_key(target1, target2)),
        "indication": indication,
        "features": {name: float("nan") for name in FEATURE_ORDER},
        "missing_features": list(FEATURE_ORDER),
        "feature_status": "incomplete",
        "feature_source": "nan-fill",
        "store_metadata": None,
        "provenance": None,
        "provenance_status": "unavailable",
        "readiness_status": "incomplete",
        "pathway_source_status": "unavailable",
        "review_reasons": [],
    }


def _legacy_pair_features(target1: str, target2: str) -> tuple[dict[str, Any] | None, str | None]:
    """Keep support for the old operator-provided pair-map store when no indication is given."""
    path = os.getenv("FEATURE_STORE_PATH", "data/precomputed_features.json")
    if not path or not Path(path).is_file():
        return None, None
    try:
        with Path(path).open("r", encoding="utf-8") as f:
            raw = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        logger.warning("Could not read legacy feature store %s: %s", path, exc)
        return None, path
    if not isinstance(raw, dict):
        return None, path
    for key in (f"{target1}__{target2}", f"{target2}__{target1}"):
        entry = raw.get(key.upper(), raw.get(key))
        if isinstance(entry, dict):
            return entry, path
    return None, path


def resolve_feature_record(
    target1: str,
    target2: str,
    supplied: dict[str, Any] | None = None,
    indication: str | None = None,
) -> dict[str, Any]:
    """Resolve one pair while retaining availability metadata and provenance."""
    t1, t2 = target1.strip().upper(), target2.strip().upper()
    normalized_indication = normalize_indication(indication)
    record = _base_record(t1, t2, normalized_indication)

    # An explicit indication selects its authoritative store. Caller-provided
    # values must not bypass indication-specific availability (especially the
    # incomplete HNSCC and unavailable PDAC stores).
    if supplied is not None and normalized_indication is None:
        values = {name: _number_or_nan(supplied.get(name)) for name in FEATURE_ORDER}
        missing = _missing_names(values, [name for name in FEATURE_ORDER if name not in supplied])
        record.update(
            features=values,
            missing_features=missing,
            feature_status="complete" if not missing else "incomplete",
            feature_source="caller",
            provenance={"source": "caller-supplied"},
        )
        return record

    if normalized_indication is not None:
        store, path = _load_indication_store(normalized_indication)
        key = _pair_key(t1, t2)
        row = next(
            (
                candidate
                for candidate in store["rows"]
                if isinstance(candidate, dict)
                and _pair_key(str(candidate.get("target1", "")), str(candidate.get("target2", ""))) == key
            ),
            None,
        )
        metadata = {
            "path": str(path),
            "tumor": store.get("tumor"),
            "dataset": store.get("dataset"),
            "version": store.get("version"),
            "created": store.get("created"),
        }
        if row is None:
            record.update(
                feature_source="precomputed",
                store_metadata=metadata,
                provenance={"reason": "target pair not found in indication-matched store"},
            )
            return record

        row_features = row.get("features") if isinstance(row.get("features"), dict) else {}
        values = {name: _number_or_nan(row_features.get(name)) for name in FEATURE_ORDER}
        row_t1 = str(row.get("target1", "")).strip().upper()
        row_t2 = str(row.get("target2", "")).strip().upper()
        if (t1, t2) == (row_t2, row_t1):
            values["target_activity_1"], values["target_activity_2"] = (
                values["target_activity_2"], values["target_activity_1"]
            )
        missing = _missing_names(values, row.get("missing_features"))
        pathway_status = _pathway_source_status(row.get("provenance"))
        missing = [
            name for name in FEATURE_ORDER
            if name in set(missing + _pathway_missing_features(pathway_status))
        ]
        provenance_assessment = _store_provenance_assessment(
            normalized_indication, store["rows"]
        )
        readiness_status = (
            "review_required"
            if provenance_assessment["status"] == "review_required"
            else "incomplete" if missing else "complete"
        )
        record.update(
            features=values,
            missing_features=missing,
            feature_status="complete" if not missing else "incomplete",
            readiness_status=readiness_status,
            provenance_status=provenance_assessment["lineage_status"],
            provenance_assessment=provenance_assessment,
            pathway_source_status=pathway_status,
            review_reasons=provenance_assessment.get("review_reasons", []),
            feature_source="precomputed",
            store_metadata=metadata,
            provenance=row.get("provenance"),
            source_feature_status=row.get("feature_status"),
            store_target_pair={"target1": row_t1, "target2": row_t2},
        )
        return record

    legacy, legacy_path = _legacy_pair_features(t1, t2)
    if legacy is not None:
        raw_features = legacy.get("features") if isinstance(legacy.get("features"), dict) else legacy
        values = {name: _number_or_nan(raw_features.get(name)) for name in FEATURE_ORDER}
        missing = _missing_names(values, legacy.get("missing_features"))
        record.update(
            features=values,
            missing_features=missing,
            feature_status="complete" if not missing else "incomplete",
            feature_source="precomputed",
            store_metadata={"path": legacy_path},
            provenance=legacy.get("provenance"),
        )
    return record


def resolve_features(
    target1: str,
    target2: str,
    supplied: dict[str, Any] | None = None,
    indication: str | None = None,
) -> tuple[dict[str, float], list[str], str]:
    """Compatibility wrapper returning the ordered feature vector and status inputs."""
    record = resolve_feature_record(target1, target2, supplied, indication)
    return record["features"], record["missing_features"], record["feature_source"]


def feature_status(missing: list[str]) -> str:
    return "complete" if not missing else "incomplete"


def get_feature_stores_summary() -> dict[str, Any]:
    """Read-only readiness summary for the four indication stores."""
    stores: dict[str, Any] = {}
    for indication, path in FEATURE_STORE_PATHS.items():
        try:
            store, loaded_path = _load_indication_store(indication)
        except FeatureStoreError as exc:
            stores[indication] = {
                "available": False,
                "status": "unavailable",
                "technical_completeness_status": "unavailable",
                "scientific_validation_status": "unverified",
                "path": str(path),
                "row_count": 0,
                "complete_rows": 0,
                "incomplete_rows": 0,
                "missing_features": [],
                "error": {"code": exc.code, "message": str(exc)},
            }
            continue

        complete_rows = 0
        incomplete_rows = 0
        missing_counts = {name: 0 for name in FEATURE_ORDER}
        pathway_status_counts: dict[str, int] = {}
        for row in store["rows"]:
            if not isinstance(row, dict):
                incomplete_rows += 1
                continue
            features = row.get("features") if isinstance(row.get("features"), dict) else {}
            values = {name: _number_or_nan(features.get(name)) for name in FEATURE_ORDER}
            missing = _missing_names(values, row.get("missing_features"))
            pathway_status = _pathway_source_status(row.get("provenance"))
            pathway_status_counts[pathway_status] = pathway_status_counts.get(pathway_status, 0) + 1
            missing = [
                name for name in FEATURE_ORDER
                if name in set(missing + _pathway_missing_features(pathway_status))
            ]
            if missing:
                incomplete_rows += 1
                for name in missing:
                    missing_counts[name] += 1
            else:
                complete_rows += 1
        provenance_assessment = _store_provenance_assessment(indication, store["rows"])
        status = (
            "incomplete" if incomplete_rows else
            "review_required" if provenance_assessment["status"] == "review_required" else
            "complete"
        )
        stores[indication] = {
            "available": True,
            "status": status,
            "technical_completeness_status": "complete" if incomplete_rows == 0 else "incomplete",
            "scientific_validation_status": provenance_assessment.get("status", "unverified"),
            "path": str(loaded_path),
            "tumor": store.get("tumor"),
            "dataset": store.get("dataset"),
            "version": store.get("version"),
            "feature_order": list(store["feature_order"]),
            "row_count": len(store["rows"]),
            "complete_rows": complete_rows,
            "incomplete_rows": incomplete_rows,
            "missing_features": [name for name in FEATURE_ORDER if missing_counts[name]],
            "missing_feature_counts": {k: v for k, v in missing_counts.items() if v},
            "provenance": provenance_assessment,
            "provenance_status": provenance_assessment["lineage_status"],
            "population_annotation_status": provenance_assessment.get("population_annotation_status"),
            "pbl_exclusion_status": provenance_assessment.get("pbl_exclusion_status"),
            "pathway_source_status_counts": pathway_status_counts,
        }
    return {"feature_order": list(FEATURE_ORDER), "stores": stores}


# --- Clearly-marked development target catalogue (NOT real biology) ---
DEV_TARGETS: list[dict[str, Any]] = [
    {"gene_symbol": s, "gene_name": n, "description": "DEV-ONLY placeholder; not real biological data."}
    for s, n in [
        ("CD274", "PD-L1 (dev placeholder)"),
        ("CTLA4", "CTLA-4 (dev placeholder)"),
        ("PDCD1", "PD-1 (dev placeholder)"),
        ("EGFR", "EGFR (dev placeholder)"),
        ("ERBB2", "HER2 (dev placeholder)"),
        ("CD47", "CD47 (dev placeholder)"),
        ("LAG3", "LAG-3 (dev placeholder)"),
        ("TNFRSF9", "4-1BB (dev placeholder)"),
        ("ICOS", "ICOS (dev placeholder)"),
        ("MUC1", "MUC1 (dev placeholder)"),
    ]
]
