"""Canonical 11-feature contract, alignment, store provenance, and delta generation."""
from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

from feature_engineering.feature_builder import build_features
from feature_engineering.feature_schema import FEATURE_ORDER
from ml.data.pairwise import canonical_pair_id, validate_feature_matrix


def sha256_file(path: str | Path, block_bytes: int = 8 * 1024 * 1024) -> str:
    """Compute hex SHA-256 checksum for an input artifact."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        while chunk := handle.read(block_bytes):
            digest.update(chunk)
    return digest.hexdigest()


def align_canonical_pair_features(
    features: Mapping[str, Any] | Sequence[Any],
    target1: str,
    target2: str,
    *,
    indication: str = "unspecified",
) -> tuple[str, np.ndarray]:
    """Return canonical A__B ID and finite 11-feature vector ordered to canonical targets.

    Order-sensitive target activity features (`target_activity_1`, `target_activity_2`)
    are swapped iff `(target1, target2)` differs from alphabetical canonical order.
    Missing or non-finite values are never imputed.
    """
    pair_id = canonical_pair_id(target1, target2)
    canonical_targets = tuple(pair_id.split("__"))
    raw_targets = (str(target1 or "").strip().upper(), str(target2 or "").strip().upper())

    if isinstance(features, Mapping):
        missing = [name for name in FEATURE_ORDER if name not in features]
        extra = [name for name in features if name not in FEATURE_ORDER]
        if missing or extra:
            raise ValueError(
                f"indication={indication} pair_id={pair_id}: feature keys must match canonical "
                f"FEATURE_ORDER (missing={missing}, extra={extra})"
            )
        ordered = [features[name] for name in FEATURE_ORDER]
    else:
        ordered = list(features)
        if len(ordered) != len(FEATURE_ORDER):
            raise ValueError(
                f"indication={indication} pair_id={pair_id}: expected {len(FEATURE_ORDER)} "
                f"features, received {len(ordered)}"
            )

    if raw_targets != canonical_targets:
        idx1 = FEATURE_ORDER.index("target_activity_1")
        idx2 = FEATURE_ORDER.index("target_activity_2")
        ordered[idx1], ordered[idx2] = ordered[idx2], ordered[idx1]

    validated = validate_feature_matrix(
        [ordered],
        pair_ids=[pair_id],
        indications=[indication],
        feature_names=FEATURE_ORDER,
    )
    return pair_id, validated[0].astype(np.float64, copy=False)


def generate_canonical_pair_features(
    target1: str,
    target2: str,
    expr1: np.ndarray,
    expr2: np.ndarray,
    *,
    expr_tumor_1: float = float("nan"),
    expr_normal_1: float = float("nan"),
    expr_tumor_2: float = float("nan"),
    expr_normal_2: float = float("nan"),
    pathways: dict | None = None,
    embeddings: dict | None = None,
    threshold: float = 0.0,
    indication: str = "unspecified",
) -> tuple[str, np.ndarray, dict[str, Any]]:
    """Compute canonical 11 features via feature_builder and validate finiteness."""
    built = build_features(
        target1=target1,
        target2=target2,
        expr1=expr1,
        expr2=expr2,
        expr_tumor_1=expr_tumor_1,
        expr_normal_1=expr_normal_1,
        expr_tumor_2=expr_tumor_2,
        expr_normal_2=expr_normal_2,
        pathways=pathways,
        embeddings=embeddings,
        threshold=threshold,
    )
    pair_id, vector = align_canonical_pair_features(
        built["features"],
        target1,
        target2,
        indication=indication,
    )
    return pair_id, vector, built


def compute_feature_delta(
    left_vector: Sequence[float] | np.ndarray,
    right_vector: Sequence[float] | np.ndarray,
    *,
    comparison_id: str = "",
    indication: str = "unspecified",
) -> np.ndarray:
    """Compute finite 11-feature delta X_left - X_right in canonical FEATURE_ORDER."""
    pair_tag = comparison_id or "comparison"
    matrix = validate_feature_matrix(
        [list(left_vector), list(right_vector)],
        pair_ids=[f"{pair_tag}:left", f"{pair_tag}:right"],
        indications=[indication, indication],
        feature_names=FEATURE_ORDER,
    )
    delta = (matrix[0] - matrix[1]).astype(np.float64)
    if not np.isfinite(delta).all():
        raise ValueError(f"indication={indication} comparison={pair_tag}: non-finite feature delta")
    return delta


@dataclass(frozen=True)
class FeatureStoreRow:
    pair_id: str
    raw_targets: tuple[str, str]
    indication: str
    vector: np.ndarray | None
    complete: bool
    missing_features: tuple[str, ...]
    readiness_status: str | None
    patient_ids: tuple[str, ...]
    sample_ids: tuple[str, ...]
    provenance: dict[str, Any]


@dataclass(frozen=True)
class FeatureStoreSnapshot:
    path: str | None
    sha256: str | None
    version: str | None
    dataset_id: str | None
    indication: str
    feature_order: tuple[str, ...]
    rows_by_pair: dict[str, FeatureStoreRow]
    complete_pairs: tuple[str, ...]
    incomplete_pairs: tuple[str, ...]
    training_ready: bool
    feature_readiness: str | None
    training_readiness: str | None
    provenance_issues: tuple[str, ...]

    @property
    def complete_vectors(self) -> dict[str, np.ndarray]:
        return {
            pair_id: row.vector
            for pair_id, row in self.rows_by_pair.items()
            if row.complete and row.vector is not None
        }


def _row_patient_and_sample_ids(row: Mapping[str, Any]) -> tuple[tuple[str, ...], tuple[str, ...]]:
    patients: list[str] = []
    samples: list[str] = []
    for entry in row.get("patient_features") or ():
        if not isinstance(entry, Mapping):
            continue
        pid = entry.get("patient_id") or entry.get("patientno")
        if pid is not None and str(pid).strip():
            patients.append(str(pid).strip())
        for key in ("tumor_specimen", "normal_specimen", "tumor_geo_accession", "normal_geo_accession"):
            val = entry.get(key)
            if val is not None and str(val).strip():
                samples.append(str(val).strip())
    provenance = row.get("provenance") if isinstance(row.get("provenance"), Mapping) else {}
    for pid in provenance.get("patients_contributing") or ():
        if str(pid).strip():
            patients.append(str(pid).strip())
    return tuple(dict.fromkeys(patients)), tuple(dict.fromkeys(samples))


def _store_provenance_issues(
    store: Mapping[str, Any],
    rows_by_pair: Mapping[str, FeatureStoreRow],
    *,
    biological_validation_status: str | None = None,
) -> list[str]:
    issues: list[str] = []
    declared_order = store.get("feature_order")
    if list(declared_order or []) != FEATURE_ORDER:
        issues.append(
            f"feature store feature_order does not match canonical 11 features: {declared_order!r}"
        )

    training_ready = store.get("training_ready")
    if training_ready is False:
        issues.append("feature store declares training_ready=false")
    training_readiness = str(store.get("training_readiness") or "").strip()
    if training_readiness and (
        "blocked" in training_readiness.lower() or "review_required" in training_readiness.lower()
    ):
        issues.append(f"feature store training_readiness blocker: {training_readiness}")

    feature_readiness = str(store.get("feature_readiness") or "").strip()
    if feature_readiness and "review_required" in feature_readiness.lower():
        issues.append(f"feature store feature_readiness review required: {feature_readiness}")

    pop_ann = store.get("population_annotation")
    if isinstance(pop_ann, Mapping) and pop_ann.get("status") == "review_required":
        issues.append(f"population_annotation requires review: {pop_ann.get('reason') or 'unspecified'}")

    sample_sel = store.get("sample_selection")
    if isinstance(sample_sel, Mapping) and sample_sel.get("status") == "review_required":
        issues.append(f"sample_selection requires review: {sample_sel.get('reason') or 'unspecified'}")

    safety_ref = store.get("safety_reference")
    if isinstance(safety_ref, Mapping):
        ref_status = str(safety_ref.get("status") or "").lower()
        if ref_status == "unavailable":
            issues.append("safety_reference is unavailable")
        if "pbl" in str(safety_ref.get("reason") or "").lower() or "blood" in str(safety_ref.get("reference_type") or "").lower():
            issues.append("safety_reference cannot rely on blood/PBL comparator")

    incomplete = sorted(pair for pair, row in rows_by_pair.items() if not row.complete)
    if incomplete:
        issues.append(f"incomplete feature rows (non-finite or missing features): {incomplete}")

    for pair_id, row in sorted(rows_by_pair.items()):
        if row.readiness_status and "review_required" in row.readiness_status.lower():
            issues.append(f"row {pair_id} has readiness_status={row.readiness_status}")
            break

    if biological_validation_status:
        status_upper = biological_validation_status.strip().upper()
        blocked_tokens = ("NOT BIOLOGICALLY VALIDATED", "INSUFFICIENT", "PENDING", "BLOCKED", "OUT OF SCOPE")
        if any(token in status_upper for token in blocked_tokens):
            issues.append(f"biological validation status blocks training: {biological_validation_status}")

    return issues


def load_feature_store_dict(
    store: Mapping[str, Any],
    *,
    indication: str | None = None,
    source_path: str | None = None,
    source_sha256: str | None = None,
    biological_validation_status: str | None = None,
) -> FeatureStoreSnapshot:
    """Parse an in-memory BSPAI JSON feature store preserving provenance and missingness."""
    tumor = str(indication or store.get("tumor") or "").strip().upper()
    if not tumor:
        dataset = str(store.get("dataset") or "")
        tumor = {
            "GSE131907": "NSCLC",
            "GSE156625": "HCC",
            "GSE164690": "HNSCC",
            "GSE205013": "PDAC",
        }.get(dataset, "UNSPECIFIED")

    rows_by_pair: dict[str, FeatureStoreRow] = {}
    extra_issues: list[str] = []
    for raw_row in store.get("rows") or ():
        t1 = str(raw_row.get("target1") or "").strip().upper()
        t2 = str(raw_row.get("target2") or "").strip().upper()
        pair_id = canonical_pair_id(t1, t2)
        if pair_id in rows_by_pair:
            extra_issues.append(f"duplicate canonical target pair row in feature store: {pair_id}")
            continue
        features_dict = raw_row.get("features") if isinstance(raw_row.get("features"), Mapping) else {}
        declared_missing = list(raw_row.get("missing_features") or ())
        vector: np.ndarray | None = None
        missing_names = list(declared_missing)
        try:
            _, vector = align_canonical_pair_features(features_dict, t1, t2, indication=tumor)
        except ValueError:
            missing_names.extend(
                name
                for name in FEATURE_ORDER
                if name not in features_dict
                or isinstance(features_dict[name], bool)
                or not isinstance(features_dict[name], (int, float))
                or not math.isfinite(float(features_dict[name]))
            )
        missing_unique = tuple(name for name in FEATURE_ORDER if name in set(missing_names))
        complete = vector is not None and not missing_unique and raw_row.get("feature_status", "complete") == "complete"
        patients, samples = _row_patient_and_sample_ids(raw_row)
        provenance = dict(raw_row.get("provenance") or {})
        rows_by_pair[pair_id] = FeatureStoreRow(
            pair_id=pair_id,
            raw_targets=(t1, t2),
            indication=str(raw_row.get("tumor") or tumor).strip().upper(),
            vector=vector if complete else None,
            complete=complete,
            missing_features=missing_unique,
            readiness_status=raw_row.get("readiness_status"),
            patient_ids=patients,
            sample_ids=samples,
            provenance=provenance,
        )

    issues = extra_issues + _store_provenance_issues(
        store,
        rows_by_pair,
        biological_validation_status=biological_validation_status,
    )
    complete_pairs = tuple(sorted(p for p, r in rows_by_pair.items() if r.complete))
    incomplete_pairs = tuple(sorted(p for p, r in rows_by_pair.items() if not r.complete))

    raw_ready = store.get("training_ready")
    training_ready = (raw_ready is True) and bool(complete_pairs) and not issues

    return FeatureStoreSnapshot(
        path=source_path,
        sha256=source_sha256,
        version=store.get("version"),
        dataset_id=store.get("dataset"),
        indication=tumor,
        feature_order=tuple(store.get("feature_order") or ()),
        rows_by_pair=rows_by_pair,
        complete_pairs=complete_pairs,
        incomplete_pairs=incomplete_pairs,
        training_ready=training_ready,
        feature_readiness=store.get("feature_readiness"),
        training_readiness=store.get("training_readiness"),
        provenance_issues=tuple(dict.fromkeys(issues)),
    )


def load_feature_store(
    path: str | Path,
    *,
    indication: str | None = None,
    biological_validation_status: str | None = None,
) -> FeatureStoreSnapshot:
    """Load and validate an on-disk BSPAI JSON feature store."""
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError(f"feature store not found: {file_path}")
    raw = json.loads(file_path.read_text(encoding="utf-8"))
    return load_feature_store_dict(
        raw,
        indication=indication,
        source_path=file_path.as_posix(),
        source_sha256=sha256_file(file_path),
        biological_validation_status=biological_validation_status,
    )
