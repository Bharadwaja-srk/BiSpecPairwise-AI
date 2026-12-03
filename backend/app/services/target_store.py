"""Indication-specific, read-only feature-store access for the BSPAI backend."""

from __future__ import annotations

import json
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


def _load_indication_store(indication: str) -> tuple[dict[str, Any], Path]:
    path = FEATURE_STORE_PATHS[indication]
    if not path.is_file():
        if indication == "PDAC":
            raise FeatureStoreError(
                "PDAC feature store is unavailable; no genuine PDAC store exists.",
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
        record.update(
            features=values,
            missing_features=missing,
            feature_status="complete" if not missing else "incomplete",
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
        for row in store["rows"]:
            if not isinstance(row, dict):
                incomplete_rows += 1
                continue
            features = row.get("features") if isinstance(row.get("features"), dict) else {}
            values = {name: _number_or_nan(features.get(name)) for name in FEATURE_ORDER}
            missing = _missing_names(values, row.get("missing_features"))
            if missing:
                incomplete_rows += 1
                for name in missing:
                    missing_counts[name] += 1
            else:
                complete_rows += 1
        status = "complete" if incomplete_rows == 0 else "incomplete"
        stores[indication] = {
            "available": True,
            "status": status,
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
