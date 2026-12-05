"""Validation-only pairwise comparison checks."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Mapping

from .provenance import validate_label_provenance
from .schema import (
    EndpointDefinition,
    LabelRecord,
    LabelStatus,
    PairwiseComparisonRecord,
)


@dataclass(frozen=True)
class ComparisonValidation:
    structurally_valid: bool
    accepted: bool
    label_status: LabelStatus
    issues: tuple[str, ...]


@dataclass(frozen=True)
class ComparisonCollectionValidation:
    duplicate_comparison_ids: tuple[str, ...]
    duplicate_comparison_keys: tuple[tuple[str, str, str], ...]
    issues: tuple[str, ...]


def _numeric(value: object) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def validate_pairwise_comparison(
    label_a: LabelRecord,
    label_b: LabelRecord,
    comparison: PairwiseComparisonRecord,
    *,
    endpoint_registry: Mapping[str, EndpointDefinition] | None = None,
) -> ComparisonValidation:
    issues: list[str] = []
    if comparison.label_id_a != label_a.label_id or comparison.label_id_b != label_b.label_id:
        issues.append("comparison label IDs do not match supplied labels")
    if label_a.dataset_id != label_b.dataset_id:
        issues.append("labels belong to different datasets")
    if label_a.indication.casefold() != label_b.indication.casefold():
        issues.append("labels belong to different indications")
    if not label_a.endpoint_name or label_a.endpoint_name != label_b.endpoint_name:
        issues.append("labels do not share the same endpoint")
    if not label_a.endpoint_definition or label_a.endpoint_definition.strip() != (label_b.endpoint_definition or "").strip():
        issues.append("endpoint definitions are missing or incompatible")
    if comparison.endpoint_name != label_a.endpoint_name:
        issues.append("comparison endpoint does not match both labels")
    if (comparison.endpoint_definition or "").strip() != (label_a.endpoint_definition or "").strip():
        issues.append("comparison endpoint definition does not match both labels")
    if comparison.direction is None:
        issues.append("comparison direction is not explicit")
    if label_a.conflicting_evidence or label_b.conflicting_evidence:
        issues.append("conflicting evidence prevents comparison acceptance")

    endpoint_registry = endpoint_registry or {}
    for label in (label_a, label_b):
        result = validate_label_provenance(label, endpoint_registry=endpoint_registry)
        if not result.eligible_for_pairwise:
            issues.append(f"label {label.label_id} is not eligible: {'; '.join(result.issues)}")

    value_a, value_b = _numeric(label_a.label_value), _numeric(label_b.label_value)
    if value_a is None or value_b is None:
        issues.append("pairwise ordering requires two numeric label values")
    elif value_a == value_b:
        if comparison.direction is not None and comparison.direction.value != "EQUAL":
            issues.append("equal label values cannot have a greater/less direction")
        return ComparisonValidation(
            structurally_valid=True,
            accepted=False,
            label_status=LabelStatus.UNCERTAIN,
            issues=tuple(dict.fromkeys(issues + ["equal label values are unresolved, not ordered"])),
        )
    elif comparison.direction is not None:
        expected = "A_GREATER_THAN_B" if value_a > value_b else "A_LESS_THAN_B"
        if comparison.direction.value != expected:
            issues.append("explicit comparison direction conflicts with label values")

    accepted = not issues and comparison.label_status == LabelStatus.ACCEPTED
    if not accepted and not issues:
        issues.append(f"comparison label_status is {comparison.label_status.value}, not ACCEPTED")
    status = LabelStatus.ACCEPTED if accepted else (
        comparison.label_status if comparison.label_status != LabelStatus.ACCEPTED else LabelStatus.PENDING_REVIEW
    )
    return ComparisonValidation(True, accepted, status, tuple(dict.fromkeys(issues)))


def validate_comparison_collection(
    comparisons: Iterable[PairwiseComparisonRecord],
) -> ComparisonCollectionValidation:
    seen_ids: set[str] = set()
    seen_keys: set[tuple[str, str, str]] = set()
    duplicate_ids: set[str] = set()
    duplicate_keys: set[tuple[str, str, str]] = set()
    for item in comparisons:
        if item.comparison_id in seen_ids:
            duplicate_ids.add(item.comparison_id)
        seen_ids.add(item.comparison_id)
        key = (
            item.endpoint_name or "",
            min(item.label_id_a, item.label_id_b),
            max(item.label_id_a, item.label_id_b),
        )
        if key in seen_keys:
            duplicate_keys.add(key)
        seen_keys.add(key)
    issues = [f"duplicate comparison_id: {value}" for value in sorted(duplicate_ids)]
    issues.extend(f"duplicate comparison: {key}" for key in sorted(duplicate_keys))
    return ComparisonCollectionValidation(
        tuple(sorted(duplicate_ids)),
        tuple(sorted(duplicate_keys)),
        tuple(issues),
    )
