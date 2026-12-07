"""Independence and leakage diagnostics; never creates train/test splits."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Mapping, Sequence

from .schema import LabelRecord, LabelStatus


@dataclass(frozen=True)
class IndependenceReport:
    issues: tuple[str, ...]
    warnings: tuple[str, ...]
    duplicate_label_ids: tuple[str, ...]
    duplicate_pair_observations: tuple[tuple[str, str, str, str], ...]
    train_test_overlaps: tuple[str, ...]
    ready_for_independent_evaluation: bool


def _metadata_text(label: LabelRecord, *keys: str) -> str | None:
    meta = label.source_metadata or {}
    for key in keys:
        value = meta.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def _sample_tokens(label: LabelRecord) -> tuple[str, ...]:
    meta = label.source_metadata or {}
    tokens: list[str] = []
    for key in ("sample_group_id", "sample_id", "specimen_id"):
        value = meta.get(key)
        if isinstance(value, str) and value.strip():
            tokens.append(value.strip())
    for key in ("sample_ids", "specimen_ids", "patient_ids"):
        value = meta.get(key)
        if isinstance(value, (list, tuple, set)):
            for item in value:
                text = str(item).strip()
                if text:
                    tokens.append(text)
    return tuple(dict.fromkeys(tokens))


def audit_independence(
    labels: Sequence[LabelRecord],
    *,
    split_assignments: Mapping[str, str] | None = None,
    predictor_feature_names: Sequence[str] = (),
) -> IndependenceReport:
    """Flag duplicate/repeated groups and leakage; no split is generated."""
    issues: list[str] = []
    warnings: list[str] = []
    duplicate_ids: set[str] = set()
    duplicate_pairs: set[tuple[str, str, str, str]] = set()
    overlaps: set[str] = set()

    ids: set[str] = set()
    pair_rows: dict[tuple[str, str, str, str], list[LabelRecord]] = defaultdict(list)
    for label in labels:
        if label.label_id in ids:
            duplicate_ids.add(label.label_id)
        ids.add(label.label_id)
        pair_rows[(
            label.dataset_id,
            label.indication.casefold(),
            label.endpoint_name or "",
            label.target_pair,
        )].append(label)
        if label.label_status == LabelStatus.ACCEPTED:
            if not label.patient_group_id:
                warnings.append(f"accepted label {label.label_id} has no patient_group_id")
            if not label.study_group_id:
                warnings.append(f"accepted label {label.label_id} has no study_group_id")
        if label.label_origin.value == "EXPRESSION_DERIVED":
            issues.append(f"label {label.label_id} is derived from expression features")
        overlap = set(label.label_feature_inputs) & set(predictor_feature_names)
        if overlap:
            issues.append(
                f"label {label.label_id} uses predictor feature(s) to define its value: {sorted(overlap)}"
            )

    for key, rows in pair_rows.items():
        if len(rows) > 1:
            duplicate_pairs.add(key)
            warnings.append(
                f"repeated target-pair observations for {key}; preserve program/study identity and do not count as independent pairs"
            )
    if duplicate_ids:
        issues.extend(f"duplicate label_id: {value}" for value in sorted(duplicate_ids))

    by_patient: dict[str, list[LabelRecord]] = defaultdict(list)
    by_study: dict[str, list[LabelRecord]] = defaultdict(list)
    by_source: dict[str, list[LabelRecord]] = defaultdict(list)
    by_program: dict[str, list[LabelRecord]] = defaultdict(list)
    by_sample: dict[str, list[LabelRecord]] = defaultdict(list)
    for label in labels:
        if label.patient_group_id:
            by_patient[label.patient_group_id].append(label)
        if label.study_group_id:
            by_study[label.study_group_id].append(label)
        source_key = label.evidence_identifier or label.evidence_source
        if source_key:
            by_source[source_key].append(label)
        program_key = _metadata_text(label, "program_id", "program", "drug")
        if program_key:
            by_program[program_key].append(label)
        for sample_key in _sample_tokens(label):
            by_sample[sample_key].append(label)

    for axis_label, mapping in (
        ("patient group", by_patient),
        ("study group", by_study),
        ("program", by_program),
        ("sample/specimen", by_sample),
    ):
        warnings.extend(
            f"{axis_label} {key} appears in {len(rows)} labels; keep the group together in any future split"
            for key, rows in sorted(mapping.items()) if len(rows) > 1
        )
    warnings.extend(
        f"evidence source {key} is shared by {len(rows)} labels"
        for key, rows in sorted(by_source.items()) if len(rows) > 1
    )

    assignments = dict(split_assignments or {})
    unknown = set(assignments) - ids
    if unknown:
        issues.append(f"split assignments reference unknown label IDs: {sorted(unknown)}")
    partitions = {label_id: value.strip().lower() for label_id, value in assignments.items()}
    invalid_partitions = sorted({value for value in partitions.values() if value not in {"train", "test", "validation"}})
    if invalid_partitions:
        issues.append(f"unsupported split names: {invalid_partitions}")

    if assignments:
        groups = {
            "target_pair": lambda x: (x.target_pair,),
            "patient_group": lambda x: (x.patient_group_id,) if x.patient_group_id else (),
            "study_group": lambda x: (x.study_group_id,) if x.study_group_id else (),
            "evidence": lambda x: (x.evidence_identifier or x.evidence_source,) if (x.evidence_identifier or x.evidence_source) else (),
            "program": lambda x: (p,) if (p := _metadata_text(x, "program_id", "program", "drug")) else (),
            "sample_group": _sample_tokens,
        }
        for group_name, selector in groups.items():
            by_value: dict[str, set[str]] = defaultdict(set)
            for label in labels:
                part = partitions.get(label.label_id)
                if not part:
                    continue
                for value in selector(label):
                    if value:
                        by_value[str(value)].add(part)
            for value, parts in sorted(by_value.items()):
                if len(parts) > 1:
                    ordered = "/".join(sorted(parts, key=lambda p: {"train": 0, "validation": 1, "test": 2}[p]))
                    overlaps.add(f"{group_name}={value} overlaps {ordered}")
        issues.extend(sorted(overlaps))

    return IndependenceReport(
        issues=tuple(dict.fromkeys(issues)),
        warnings=tuple(dict.fromkeys(warnings)),
        duplicate_label_ids=tuple(sorted(duplicate_ids)),
        duplicate_pair_observations=tuple(sorted(duplicate_pairs)),
        train_test_overlaps=tuple(sorted(overlaps)),
        ready_for_independent_evaluation=not issues and not warnings and bool(labels),
    )
