"""Canonical pairwise dataset loader implementing the Task 10D.104 data contract.

Loads validated EndpointDefinition, LabelRecord, PairwiseComparisonRecord, and
11-feature store snapshots into leakage-audited mirrored difference vectors
without using legacy stage_rank surrogates or imputing missing values.
"""
from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

from feature_engineering.feature_schema import FEATURE_ORDER
from ml.data.feature_contract import (
    FeatureStoreSnapshot,
    compute_feature_delta,
    load_feature_store,
    sha256_file,
)
from ml.data.pairwise import canonical_pair_id, prohibit_stage_rank
from ml.evaluation.splitting import (
    ConnectedComponentsSummary,
    LeakageEntityRecord,
    assign_connected_components,
)
from ml.labels.comparisons import (
    ComparisonValidation,
    validate_comparison_collection,
    validate_pairwise_comparison,
)
from ml.labels.independence import IndependenceReport, audit_independence
from ml.labels.provenance import LabelValidation, validate_label_provenance
from ml.labels.schema import (
    ComparisonDirection,
    EndpointDefinition,
    LabelRecord,
    LabelStatus,
    PairwiseComparisonRecord,
)


def _label_program_tokens(label: LabelRecord) -> tuple[str, ...]:
    meta = label.source_metadata or {}
    tokens = [
        str(meta[k]).strip()
        for k in ("program_id", "program", "drug")
        if isinstance(meta.get(k), str) and meta[k].strip()
    ]
    return tuple(dict.fromkeys(tokens))


def _label_sample_tokens(
    label: LabelRecord,
    feature_store: FeatureStoreSnapshot | None = None,
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    meta = label.source_metadata or {}
    patients: list[str] = []
    samples: list[str] = []
    if label.patient_group_id:
        patients.append(label.patient_group_id)
    for key in ("patient_ids", "patient_groups"):
        val = meta.get(key)
        if isinstance(val, (list, tuple, set)):
            patients.extend(str(v).strip() for v in val if str(v).strip())
    for key in ("sample_group_id", "sample_id", "specimen_id"):
        val = meta.get(key)
        if isinstance(val, str) and val.strip():
            samples.append(val.strip())
    for key in ("sample_ids", "specimen_ids"):
        val = meta.get(key)
        if isinstance(val, (list, tuple, set)):
            samples.extend(str(v).strip() for v in val if str(v).strip())

    if feature_store is not None:
        fs_row = feature_store.rows_by_pair.get(label.target_pair)
        if fs_row is not None:
            patients.extend(fs_row.patient_ids)
            samples.extend(fs_row.sample_ids)

    return tuple(dict.fromkeys(patients)), tuple(dict.fromkeys(samples))


@dataclass(frozen=True)
class CanonicalPairwiseDataset:
    indication: str
    endpoint: EndpointDefinition | None
    labels: tuple[LabelRecord, ...]
    label_validations: tuple[LabelValidation, ...]
    comparisons: tuple[PairwiseComparisonRecord, ...]
    comparison_validations: tuple[ComparisonValidation, ...]
    accepted_labels: tuple[LabelRecord, ...]
    positive_labels: tuple[LabelRecord, ...]
    negative_labels: tuple[LabelRecord, ...]
    tie_comparisons: tuple[PairwiseComparisonRecord, ...]
    inconclusive_labels: tuple[LabelRecord, ...]
    rejected_labels: tuple[LabelRecord, ...]
    rejected_comparisons: tuple[PairwiseComparisonRecord, ...]
    feature_store: FeatureStoreSnapshot
    X_diff: np.ndarray
    y: np.ndarray
    row_metadata: tuple[dict[str, Any], ...]
    leakage_records: tuple[LeakageEntityRecord, ...]
    component_summary: ConnectedComponentsSummary | None
    independence_report: IndependenceReport
    blocking_issues: tuple[str, ...]
    sha256_manifest: dict[str, str]

    @property
    def n_accepted_comparisons(self) -> int:
        return len(self.y) // 2

    @property
    def n_oriented_rows(self) -> int:
        return int(len(self.y))

    @property
    def component_ids(self) -> tuple[str, ...]:
        return self.component_summary.component_ids if self.component_summary else ()


def _classify_outcome_polarity(
    accepted_labels: Sequence[LabelRecord],
    endpoint: EndpointDefinition | None,
) -> tuple[tuple[LabelRecord, ...], tuple[LabelRecord, ...]]:
    """Classify ACCEPTED numeric labels into positive vs negative outcomes without fabrication.

    Uses numeric threshold heuristics ONLY on explicitly ACCEPTED, non-null outcomes:
    - If binary {0, 1}: 1 is positive, 0 is negative (or inverted if endpoint explicitly states lower_is_better).
    - If ordinal/continuous: split strictly relative to neutral/negative cutoff (0.0 for signed/binary,
      or median/lower vs upper tiers only when distinct unequal values exist). Note: ties or
      PENDING_REVIEW/REJECTED never enter `accepted_labels`.
    """
    numeric_vals: list[tuple[LabelRecord, float]] = []
    for rec in accepted_labels:
        if isinstance(rec.label_value, bool) or not isinstance(rec.label_value, (int, float)):
            continue
        numeric_vals.append((rec, float(rec.label_value)))
    if not numeric_vals:
        return (), ()

    distinct = sorted({val for _, val in numeric_vals})
    lower_better = bool(
        endpoint and "lower_is_better" in endpoint.endpoint_definition.lower()
    )
    if set(distinct).issubset({0.0, 1.0}):
        pos = tuple(r for r, v in numeric_vals if (v == 0.0 if lower_better else v == 1.0))
        neg = tuple(r for r, v in numeric_vals if (v == 1.0 if lower_better else v == 0.0))
        return pos, neg

    if len(distinct) < 2:
        # Single non-zero tier -> positive only if > 0 else negative only; never invent missing contrast.
        only = distinct[0]
        if only > 0:
            return tuple(r for r, _ in numeric_vals), ()
        return (), tuple(r for r, _ in numeric_vals)

    cutoff = 0.0 if any(v <= 0.0 for v in distinct) and any(v > 0.0 for v in distinct) else distinct[0]
    if lower_better:
        pos = tuple(r for r, v in numeric_vals if v < distinct[-1])
        neg = tuple(r for r, v in numeric_vals if v >= distinct[-1])
    else:
        pos = tuple(r for r, v in numeric_vals if v > cutoff)
        neg = tuple(r for r, v in numeric_vals if v <= cutoff)
    return pos, neg


def load_canonical_pairwise_dataset(
    *,
    indication: str,
    endpoints: Mapping[str, EndpointDefinition] | Sequence[EndpointDefinition],
    labels: Sequence[LabelRecord],
    comparisons: Sequence[PairwiseComparisonRecord],
    feature_store: FeatureStoreSnapshot,
    expected_dataset_id: str | None = None,
    sha256_manifest: Mapping[str, str] | None = None,
) -> CanonicalPairwiseDataset:
    """Assemble and validate mirrored Task 10D.104 pairwise training arrays."""
    norm_indication = str(indication or "").strip().upper()
    if not norm_indication:
        raise ValueError("indication is required")

    endpoint_registry: dict[str, EndpointDefinition] = (
        dict(endpoints)
        if isinstance(endpoints, Mapping)
        else {ep.endpoint_name: ep for ep in endpoints}
    )

    blocking_issues: list[str] = []
    if not endpoint_registry:
        blocking_issues.append("no EndpointDefinition entries supplied")
    if feature_store.indication and feature_store.indication.upper() != norm_indication:
        blocking_issues.append(
            f"feature store indication {feature_store.indication} does not match dataset {norm_indication}"
        )

    ind_labels = tuple(rec for rec in labels if rec.indication.strip().upper() == norm_indication)
    label_map: dict[str, LabelRecord] = {}
    for rec in ind_labels:
        if rec.label_id in label_map:
            blocking_issues.append(f"duplicate label_id: {rec.label_id}")
        label_map[rec.label_id] = rec

    label_validations = tuple(
        validate_label_provenance(
            rec,
            endpoint_registry=endpoint_registry,
            expected_dataset_id=expected_dataset_id,
            expected_indication=norm_indication,
        )
        for rec in ind_labels
    )
    accepted_labels = tuple(
        lv.record
        for lv in label_validations
        if lv.record is not None and lv.eligible_for_pairwise
    )
    inconclusive_labels = tuple(
        rec for rec in ind_labels
        if rec.label_status in {LabelStatus.PENDING_REVIEW, LabelStatus.UNCERTAIN}
    )
    rejected_labels = tuple(
        rec for rec in ind_labels if rec.label_status == LabelStatus.REJECTED
    )

    # Identify active endpoint if consistent across accepted labels or registry.
    endpoint_names = sorted({r.endpoint_name for r in accepted_labels if r.endpoint_name})
    if len(endpoint_names) > 1:
        blocking_issues.append(
            f"multiple distinct endpoints in single dataset batch: {endpoint_names}"
        )
    primary_endpoint = (
        endpoint_registry.get(endpoint_names[0])
        if endpoint_names
        else (next(iter(endpoint_registry.values()), None))
    )
    if primary_endpoint is not None and not primary_endpoint.scientifically_approved:
        blocking_issues.append(
            f"endpoint {primary_endpoint.endpoint_name!r} is not scientifically_approved"
        )

    positive_labels, negative_labels = _classify_outcome_polarity(accepted_labels, primary_endpoint)

    ind_audit = audit_independence(ind_labels, predictor_feature_names=FEATURE_ORDER)
    blocking_issues.extend(ind_audit.issues)

    # Validate comparisons collection uniqueness first.
    comp_tuple = tuple(comparisons)
    collection_check = validate_comparison_collection(comp_tuple)
    blocking_issues.extend(collection_check.issues)

    comp_validations: list[ComparisonValidation] = []
    accepted_comparisons: list[PairwiseComparisonRecord] = []
    tie_comparisons: list[PairwiseComparisonRecord] = []
    rejected_comparisons: list[PairwiseComparisonRecord] = []

    for comp in comp_tuple:
        la = label_map.get(comp.label_id_a)
        lb = label_map.get(comp.label_id_b)
        if la is None or lb is None:
            missing_ids = [lid for lid, obj in ((comp.label_id_a, la), (comp.label_id_b, lb)) if obj is None]
            cv = ComparisonValidation(
                structurally_valid=False,
                accepted=False,
                label_status=LabelStatus.REJECTED,
                issues=(f"comparison {comp.comparison_id} references unknown or cross-indication labels: {missing_ids}",),
            )
            comp_validations.append(cv)
            rejected_comparisons.append(comp)
            continue

        cv = validate_pairwise_comparison(la, lb, comp, endpoint_registry=endpoint_registry)
        comp_validations.append(cv)
        if comp.direction == ComparisonDirection.EQUAL or (
            isinstance(la.label_value, (int, float))
            and not isinstance(la.label_value, bool)
            and isinstance(lb.label_value, (int, float))
            and not isinstance(lb.label_value, bool)
            and float(la.label_value) == float(lb.label_value)
        ):
            tie_comparisons.append(comp)
        elif cv.accepted:
            accepted_comparisons.append(comp)
        else:
            rejected_comparisons.append(comp)

    vectors = feature_store.complete_vectors
    delta_rows: list[np.ndarray] = []
    y_rows: list[int] = []
    metadata_rows: list[dict[str, Any]] = []
    leakage_records: list[LeakageEntityRecord] = []

    lower_better = bool(
        primary_endpoint and "lower_is_better" in primary_endpoint.endpoint_definition.lower()
    )

    for comp in accepted_comparisons:
        la = label_map[comp.label_id_a]
        lb = label_map[comp.label_id_b]
        if la.target_pair == lb.target_pair:
            # Within-pair comparison carries identical target_pair features (zero delta) and leaks pair features.
            blocking_issues.append(
                f"comparison {comp.comparison_id} compares identical canonical target_pair {la.target_pair}"
            )
            continue
        vec_a = vectors.get(la.target_pair)
        vec_b = vectors.get(lb.target_pair)
        if vec_a is None or vec_b is None:
            missing_pairs = [p for p, v in ((la.target_pair, vec_a), (lb.target_pair, vec_b)) if v is None]
            blocking_issues.append(
                f"comparison {comp.comparison_id} missing complete finite feature vector(s) for {missing_pairs}"
            )
            continue

        # Label=1 iff left entity is superior under endpoint directionality.
        if comp.direction == ComparisonDirection.A_GREATER_THAN_B:
            y_ab = 0 if lower_better else 1
        elif comp.direction == ComparisonDirection.A_LESS_THAN_B:
            y_ab = 1 if lower_better else 0
        else:
            continue

        delta_ab = compute_feature_delta(
            vec_a, vec_b, comparison_id=comp.comparison_id, indication=norm_indication
        )
        delta_ba = -delta_ab

        pat_a, samp_a = _label_sample_tokens(la, feature_store)
        pat_b, samp_b = _label_sample_tokens(lb, feature_store)
        prog_a = _label_program_tokens(la)
        prog_b = _label_program_tokens(lb)
        study_tokens = tuple(x for x in (la.study_group_id, lb.study_group_id) if x)
        ev_tokens = tuple(
            x
            for x in (
                la.evidence_identifier or la.evidence_source,
                lb.evidence_identifier or lb.evidence_source,
                *comp.evidence_source_ids,
            )
            if x
        )

        for orientation, left, right, vec_delta, target in (
            ("pair1_minus_pair2", la, lb, delta_ab, y_ab),
            ("pair2_minus_pair1", lb, la, delta_ba, 1 - y_ab),
        ):
            row_idx = len(y_rows)
            delta_rows.append(vec_delta)
            y_rows.append(int(target))
            meta_row = {
                "comparison_id": comp.comparison_id,
                "indication": norm_indication,
                "endpoint_name": comp.endpoint_name,
                "orientation": orientation,
                "left_label_id": left.label_id,
                "right_label_id": right.label_id,
                "left_pair_id": left.target_pair,
                "right_pair_id": right.target_pair,
                "left_value": float(left.label_value),
                "right_value": float(right.label_value),
                "left_program_ids": _label_program_tokens(left),
                "right_program_ids": _label_program_tokens(right),
                "study_group_ids": study_tokens,
                "patient_group_ids": tuple(dict.fromkeys((*pat_a, *pat_b))),
                "sample_group_ids": tuple(dict.fromkeys((*samp_a, *samp_b))),
                "evidence_sources": tuple(dict.fromkeys(ev_tokens)),
            }
            metadata_rows.append(meta_row)
            leakage_records.append(
                LeakageEntityRecord(
                    row_index=row_idx,
                    comparison_id=comp.comparison_id,
                    target_pairs=(la.target_pair, lb.target_pair),
                    program_ids=tuple(dict.fromkeys((*prog_a, *prog_b))),
                    patient_group_ids=tuple(dict.fromkeys((*pat_a, *pat_b))),
                    sample_group_ids=tuple(dict.fromkeys((*samp_a, *samp_b))),
                    study_group_ids=tuple(dict.fromkeys(study_tokens)),
                    evidence_sources=tuple(dict.fromkeys(ev_tokens)),
                )
            )

    X_diff = (
        np.vstack(delta_rows).astype(np.float64)
        if delta_rows
        else np.empty((0, len(FEATURE_ORDER)), dtype=np.float64)
    )
    y_arr = np.asarray(y_rows, dtype=np.int64)
    component_summary = (
        assign_connected_components(leakage_records) if leakage_records else None
    )

    if component_summary is not None:
        comp_ids = component_summary.component_ids
        for idx, meta_row in enumerate(metadata_rows):
            meta_row["connected_component_id"] = comp_ids[idx]

    return CanonicalPairwiseDataset(
        indication=norm_indication,
        endpoint=primary_endpoint,
        labels=ind_labels,
        label_validations=label_validations,
        comparisons=comp_tuple,
        comparison_validations=tuple(comp_validations),
        accepted_labels=accepted_labels,
        positive_labels=positive_labels,
        negative_labels=negative_labels,
        tie_comparisons=tuple(tie_comparisons),
        inconclusive_labels=inconclusive_labels,
        rejected_labels=rejected_labels,
        rejected_comparisons=tuple(rejected_comparisons),
        feature_store=feature_store,
        X_diff=X_diff,
        y=y_arr,
        row_metadata=tuple(metadata_rows),
        leakage_records=tuple(leakage_records),
        component_summary=component_summary,
        independence_report=ind_audit,
        blocking_issues=tuple(dict.fromkeys(blocking_issues)),
        sha256_manifest=dict(sha256_manifest or {}),
    )


def inspect_versioned_training_package(package_dir: str | Path) -> dict[str, Any]:
    """Read-only inspection of a packaged dataset dir (e.g., data/training/nsclc_v2_3)."""
    root = Path(package_dir)
    if not root.is_dir():
        raise FileNotFoundError(f"training package directory does not exist: {root}")

    schema_path = root / "dataset_schema.json"
    endpoint_path = root / "endpoint_assessment.json"
    comp_path = root / "pairwise_comparisons.csv"
    repro_path = root / "reproducibility.json"

    schema = json.loads(schema_path.read_text(encoding="utf-8")) if schema_path.is_file() else {}
    endpoint = json.loads(endpoint_path.read_text(encoding="utf-8")) if endpoint_path.is_file() else {}
    repro = json.loads(repro_path.read_text(encoding="utf-8")) if repro_path.is_file() else {}

    comparison_rows: list[dict[str, str]] = []
    headers: list[str] = []
    if comp_path.is_file():
        with comp_path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            headers = list(reader.fieldnames or [])
            comparison_rows = list(reader)

    prohibit_stage_rank(
        "stage_rank" if "stage_rank" in headers and "label" not in headers else None,
        context=f"inspect_versioned_training_package({root.as_posix()})",
    )

    hashes = {
        file.name: sha256_file(file)
        for file in (schema_path, endpoint_path, comp_path, repro_path)
        if file.is_file()
    }
    return {
        "package_dir": root.as_posix(),
        "dataset_version": schema.get("dataset_version"),
        "row_count": len(comparison_rows),
        "declared_row_count": schema.get("row_count"),
        "empty_reason": schema.get("empty_reason"),
        "endpoint_decision": endpoint.get("decision"),
        "training_ready": bool(schema.get("training_ready", False)),
        "headers": headers,
        "feature_order": schema.get("feature_order", []),
        "counts": schema.get("counts", {}),
        "sha256_manifest": hashes,
    }


def inspect_curated_label_proposal(proposal_path: str | Path) -> dict[str, Any]:
    """Read-only inspection of docs/target_universe/curated_label_proposal_v1.json."""
    path = Path(proposal_path)
    if not path.is_file():
        raise FileNotFoundError(f"label proposal file does not exist: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    candidates = [item["label_record"] for item in payload.get("candidate_records", ())]
    labels = tuple(LabelRecord.model_validate(item) for item in candidates)
    validations = tuple(validate_label_provenance(rec, endpoint_registry={}) for rec in labels)
    ind_report = audit_independence(labels, predictor_feature_names=FEATURE_ORDER)
    return {
        "path": path.as_posix(),
        "sha256": sha256_file(path),
        "status": payload.get("status"),
        "scientific_endpoint_registry": payload.get("scientific_endpoint_registry"),
        "declared_counts": payload.get("counts", {}),
        "candidate_count": len(labels),
        "accepted_count": sum(1 for r in labels if r.label_status == LabelStatus.ACCEPTED),
        "pending_review_count": sum(1 for r in labels if r.label_status == LabelStatus.PENDING_REVIEW),
        "uncertain_count": sum(1 for r in labels if r.label_status == LabelStatus.UNCERTAIN),
        "rejected_count": sum(1 for r in labels if r.label_status == LabelStatus.REJECTED),
        "non_null_value_count": sum(1 for r in labels if r.label_value is not None),
        "provenance_valid_count": sum(1 for v in validations if v.provenance_valid),
        "pairwise_eligible_count": sum(1 for v in validations if v.eligible_for_pairwise),
        "missing_patient_group_id_count": sum(1 for r in labels if not r.patient_group_id),
        "missing_study_group_id_count": sum(1 for r in labels if not r.study_group_id),
        "independence_report": ind_report,
    }
