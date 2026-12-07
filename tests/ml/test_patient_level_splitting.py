"""Patient-level, multi-axis leakage-safe splitting on the real NSCLC crosswalk.

Uses the Task 10D.114 crosswalk (58 samples -> 44 patients). A single GEO study
identifier is deliberately not attached: every sample belongs to GSE131907, so a
shared study axis would (correctly) collapse the cohort into one component. The
test isolates the patient axis to prove the 44-patient bound directly.
"""
from __future__ import annotations

import csv
from pathlib import Path

import pytest

from ml.evaluation.splitting import (
    LeakageEntityRecord,
    assign_connected_components,
    connected_component_cv_splits,
    connected_component_train_val_test_split,
    verify_zero_multi_axis_leakage,
)


CROSSWALK = Path("docs/task_10d_114_nsclc_patient_crosswalk.csv")


def _load_rows() -> list[dict[str, str]]:
    if not CROSSWALK.is_file():
        pytest.skip(f"real patient crosswalk absent: {CROSSWALK}")
    with CROSSWALK.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _records(rows: list[dict[str, str]]) -> list[LeakageEntityRecord]:
    return [
        LeakageEntityRecord(
            row_index=idx,
            comparison_id=f"CMP-{row['sample_id']}",
            patient_group_ids=(str(row["patient_id"]).strip(),),
            sample_group_ids=(str(row["sample_id"]).strip(),),
        )
        for idx, row in enumerate(rows)
    ]


def test_crosswalk_has_58_samples_and_44_patients() -> None:
    rows = _load_rows()
    assert len(rows) == 58
    assert len({str(r["patient_id"]).strip() for r in rows}) == 44


def test_patient_axis_yields_one_component_per_patient() -> None:
    rows = _load_rows()
    summary = assign_connected_components(_records(rows))
    assert summary.n_components == 44
    assert len(summary.component_ids) == len(rows)

    patient_components: dict[str, set[str]] = {}
    for row, component_id in zip(rows, summary.component_ids):
        patient_components.setdefault(str(row["patient_id"]).strip(), set()).add(
            component_id
        )
    # No patient is split across components.
    assert all(len(comps) == 1 for comps in patient_components.values())
    # 14 patients contribute two samples and remain one component each.
    multi = {p: c for p, c in patient_components.items() if len(c) == 1}
    assert sum(
        1
        for patient in multi
        if sum(1 for r in rows if str(r["patient_id"]).strip() == patient) == 2
    ) == 14


def test_cv_folds_never_share_a_patient() -> None:
    rows = _load_rows()
    records = _records(rows)
    folds, summary = connected_component_cv_splits(
        records, y=None, n_splits=4, require_two_classes_in_train=False
    )
    assert summary.n_components == 44
    assert len(folds) == 4

    for fold_id, (train_idx, test_idx) in enumerate(folds):
        labels = [
            "train" if i in set(train_idx.tolist()) else "test"
            for i in range(len(records))
        ]
        assert verify_zero_multi_axis_leakage(records, labels) == (), fold_id

        train_patients = {str(rows[int(i)]["patient_id"]).strip() for i in train_idx}
        test_patients = {str(rows[int(i)]["patient_id"]).strip() for i in test_idx}
        assert train_patients.isdisjoint(test_patients), fold_id
        # Both partitions contain samples, and the fold covers every sample once.
        assert len(train_idx) > 0 and len(test_idx) > 0, fold_id
        assert len(train_idx) + len(test_idx) == len(records), fold_id


def test_train_val_test_split_never_shares_a_patient() -> None:
    rows = _load_rows()
    records = _records(rows)
    plan = connected_component_train_val_test_split(
        records, y=None, test_size=0.2, val_size=0.2, seed=42
    )
    assert plan.is_leakage_free
    assert len(plan.train_indices) > 0
    assert len(plan.val_indices) > 0
    assert len(plan.test_indices) > 0

    def patients(indices) -> set[str]:
        return {str(rows[int(i)]["patient_id"]).strip() for i in indices}

    train_patients = patients(plan.train_indices)
    val_patients = patients(plan.val_indices)
    test_patients = patients(plan.test_indices)
    assert train_patients.isdisjoint(val_patients)
    assert train_patients.isdisjoint(test_patients)
    assert val_patients.isdisjoint(test_patients)

    # No sample is duplicated across partitions.
    all_indices = (
        list(plan.train_indices.tolist())
        + list(plan.val_indices.tolist())
        + list(plan.test_indices.tolist())
    )
    assert sorted(all_indices) == list(range(len(rows)))


def test_shared_study_axis_collapses_cohort_into_one_component() -> None:
    """A shared study token is a real leakage edge and must merge every sample."""
    rows = _load_rows()
    records = [
        LeakageEntityRecord(
            row_index=idx,
            comparison_id=f"CMP-{row['sample_id']}",
            patient_group_ids=(str(row["patient_id"]).strip(),),
            sample_group_ids=(str(row["sample_id"]).strip(),),
            study_group_ids=("GSE131907",),
        )
        for idx, row in enumerate(rows)
    ]
    summary = assign_connected_components(records)
    assert summary.n_components == 1
    assert summary.axis_shared_edges["study_group_id"] == 1
