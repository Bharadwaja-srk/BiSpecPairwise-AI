"""Multi-axis leakage prevention and connected-component splitting.

Implements Task 10D.104 Section 6: observations sharing any target_pair,
program_id, patient_group_id, sample_group_id, study_group_id, evidence_source,
or comparison_id (mirrored orientations) are merged via Union-Find into one
connected component and never separated across train, validation, test, or CV folds.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Iterable, Mapping, Sequence

import numpy as np


LEAKAGE_AXES: tuple[str, ...] = (
    "target_pair",
    "program_id",
    "patient_group_id",
    "sample_group_id",
    "study_group_id",
    "evidence_source",
    "comparison_id",
)


@dataclass(frozen=True)
class LeakageEntityRecord:
    """All grouping tokens attached to a single row/comparison orientation."""

    row_index: int
    comparison_id: str
    target_pairs: tuple[str, ...] = ()
    program_ids: tuple[str, ...] = ()
    patient_group_ids: tuple[str, ...] = ()
    sample_group_ids: tuple[str, ...] = ()
    study_group_ids: tuple[str, ...] = ()
    evidence_sources: tuple[str, ...] = ()

    def tokens_by_axis(self) -> dict[str, tuple[str, ...]]:
        def _clean_tuple(values: Iterable[str]) -> tuple[str, ...]:
            return tuple(
                dict.fromkeys(
                    str(v).strip()
                    for v in values
                    if v is not None and str(v).strip()
                )
            )

        return {
            "target_pair": _clean_tuple(self.target_pairs),
            "program_id": _clean_tuple(self.program_ids),
            "patient_group_id": _clean_tuple(self.patient_group_ids),
            "sample_group_id": _clean_tuple(self.sample_group_ids),
            "study_group_id": _clean_tuple(self.study_group_ids),
            "evidence_source": _clean_tuple(self.evidence_sources),
            "comparison_id": _clean_tuple((self.comparison_id,)),
        }


class _DisjointSet:
    def __init__(self, n: int) -> None:
        self.parent = list(range(n))
        self.rank = [0] * n

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1


@dataclass(frozen=True)
class ConnectedComponentsSummary:
    component_ids: tuple[str, ...]
    component_to_indices: dict[str, tuple[int, ...]]
    axis_shared_edges: dict[str, int]
    n_components: int


def assign_connected_components(
    records: Sequence[LeakageEntityRecord],
) -> ConnectedComponentsSummary:
    """Group records via Union-Find across all 7 multi-axis leakage edges."""
    n = len(records)
    if n == 0:
        raise ValueError("cannot assign connected components for empty record collection")

    dsu = _DisjointSet(n)
    first_seen_by_node: dict[tuple[str, str], int] = {}
    axis_members: dict[str, dict[str, set[int]]] = {axis: defaultdict(set) for axis in LEAKAGE_AXES}

    for idx, rec in enumerate(records):
        if rec.row_index != idx:
            raise ValueError(f"record index mismatch at position {idx}: row_index={rec.row_index}")
        for axis, tokens in rec.tokens_by_axis().items():
            for token in tokens:
                node = (axis, token)
                axis_members[axis][token].add(idx)
                if node in first_seen_by_node:
                    dsu.union(idx, first_seen_by_node[node])
                else:
                    first_seen_by_node[node] = idx

    root_to_indices: dict[int, list[int]] = defaultdict(list)
    for idx in range(n):
        root_to_indices[dsu.find(idx)].append(idx)

    # Order component IDs deterministically by earliest member index.
    ordered_groups = sorted(root_to_indices.values(), key=lambda idxs: idxs[0])
    component_ids = [""] * n
    component_to_indices: dict[str, tuple[int, ...]] = {}
    for comp_num, idxs in enumerate(ordered_groups, start=1):
        comp_id = f"COMP-{comp_num:04d}"
        component_to_indices[comp_id] = tuple(idxs)
        for idx in idxs:
            component_ids[idx] = comp_id

    axis_shared_edges = {
        axis: sum(1 for members in mapping.values() if len(members) > 1)
        for axis, mapping in axis_members.items()
    }
    return ConnectedComponentsSummary(
        component_ids=tuple(component_ids),
        component_to_indices=component_to_indices,
        axis_shared_edges=axis_shared_edges,
        n_components=len(component_to_indices),
    )


def verify_zero_multi_axis_leakage(
    records: Sequence[LeakageEntityRecord],
    split_labels: Sequence[str],
) -> tuple[str, ...]:
    """Verify no token on any leakage axis spans two distinct non-ignored partitions."""
    if len(records) != len(split_labels):
        raise ValueError(
            f"records/split_labels length mismatch: {len(records)} vs {len(split_labels)}"
        )
    token_partitions: dict[tuple[str, str], set[str]] = defaultdict(set)
    for rec, part in zip(records, split_labels):
        part_name = str(part or "").strip()
        if not part_name:
            raise ValueError(f"row {rec.row_index} has empty partition assignment")
        for axis, tokens in rec.tokens_by_axis().items():
            for token in tokens:
                token_partitions[(axis, token)].add(part_name)

    issues: list[str] = []
    for (axis, token), parts in sorted(token_partitions.items()):
        if len(parts) > 1:
            joined = "/".join(sorted(parts))
            issues.append(f"leakage across {joined}: {axis}={token}")
    return tuple(issues)


@dataclass(frozen=True)
class ComponentSplitPlan:
    component_summary: ConnectedComponentsSummary
    train_indices: np.ndarray
    val_indices: np.ndarray
    test_indices: np.ndarray
    train_components: tuple[str, ...]
    val_components: tuple[str, ...]
    test_components: tuple[str, ...]
    leakage_issues: tuple[str, ...]

    @property
    def is_leakage_free(self) -> bool:
        return not self.leakage_issues


def connected_component_cv_splits(
    records: Sequence[LeakageEntityRecord],
    y: Sequence[int] | np.ndarray | None = None,
    *,
    n_splits: int = 5,
    require_two_classes_in_train: bool = True,
) -> tuple[list[tuple[np.ndarray, np.ndarray]], ConnectedComponentsSummary]:
    """Generate deterministic GroupKFold splits over multi-axis connected components."""
    from sklearn.model_selection import GroupKFold

    summary = assign_connected_components(records)
    if n_splits < 2:
        raise ValueError(f"n_splits must be at least 2; received {n_splits}")
    if summary.n_components < 2:
        raise ValueError(
            f"connected-component CV requires at least 2 independent components; "
            f"found {summary.n_components}"
        )
    if n_splits > summary.n_components:
        raise ValueError(
            f"cannot make {n_splits} leakage-safe folds from {summary.n_components} "
            "connected components"
        )

    y_arr = np.asarray(y).ravel() if y is not None else None
    if y_arr is not None and len(y_arr) != len(records):
        raise ValueError(f"y length {len(y_arr)} != records length {len(records)}")

    groups = np.asarray(summary.component_ids, dtype=object)
    splitter = GroupKFold(n_splits=n_splits)
    folds: list[tuple[np.ndarray, np.ndarray]] = []
    for fold_id, (tr_idx, te_idx) in enumerate(splitter.split(np.zeros(len(records)), y_arr, groups=groups)):
        split_labels = ["train" if i in set(tr_idx.tolist()) else "test" for i in range(len(records))]
        issues = verify_zero_multi_axis_leakage(records, split_labels)
        if issues:
            raise RuntimeError(f"fold {fold_id} failed multi-axis zero-leakage check: {issues}")
        if y_arr is not None and require_two_classes_in_train and len(np.unique(y_arr[tr_idx])) < 2:
            raise ValueError(
                f"fold {fold_id} training partition collapsed to a single class; "
                "insufficient diverse connected components"
            )
        folds.append((tr_idx, te_idx))
    return folds, summary


def _assign_components_greedily(
    comp_ids: list[str],
    summary: ConnectedComponentsSummary,
    y_arr: np.ndarray | None,
    *,
    target_test: int,
    target_val: int,
    seed: int,
) -> tuple[list[str], list[str], list[str]]:
    """Assign unordered components into train / val / test keeping splits well-formed."""
    rng = np.random.default_rng(seed)
    shuffled = list(comp_ids)
    rng.shuffle(shuffled)

    def has_both_classes(cids: list[str]) -> bool:
        if y_arr is None:
            return True
        idxs = [i for cid in cids for i in summary.component_to_indices[cid]]
        return len(np.unique(y_arr[idxs])) >= 2 if idxs else False

    # Sort larger or dual-class components cleanly while picking test -> val -> train.
    test_comps: list[str] = []
    val_comps: list[str] = []
    remaining = list(shuffled)

    def take_until(dest: list[str], target_count: int) -> None:
        while len(dest) < target_count and remaining:
            # Prefer a component that moves us closer to 2 classes in dest when needed.
            chosen_idx = 0
            if y_arr is not None and not has_both_classes(dest):
                current_classes = {
                    int(y_arr[i])
                    for cid in dest
                    for i in summary.component_to_indices[cid]
                }
                for cand_i, cid in enumerate(remaining):
                    cand_classes = {int(y_arr[i]) for i in summary.component_to_indices[cid]}
                    if len(current_classes | cand_classes) > len(current_classes):
                        chosen_idx = cand_i
                        break
            dest.append(remaining.pop(chosen_idx))

    take_until(test_comps, target_test)
    take_until(val_comps, target_val)
    train_comps = remaining
    return train_comps, val_comps, test_comps


def connected_component_train_val_test_split(
    records: Sequence[LeakageEntityRecord],
    y: Sequence[int] | np.ndarray | None = None,
    *,
    test_size: float = 0.2,
    val_size: float = 0.2,
    external_component_ids: Sequence[str] | None = None,
    require_two_classes_per_split: bool = True,
    seed: int = 42,
) -> ComponentSplitPlan:
    """Split comparisons strictly along connected-component boundaries.

    If `external_component_ids` is supplied, those connected components form the
    lock-box `test` cohort, while remaining components split into `train`/`validation`.
    Never splits any connected component or shared entity axis across partitions.
    """
    summary = assign_connected_components(records)
    y_arr = np.asarray(y).ravel() if y is not None else None
    if y_arr is not None and len(y_arr) != len(records):
        raise ValueError(f"y length {len(y_arr)} != records length {len(records)}")

    if not (0.0 <= test_size < 1.0) or not (0.0 <= val_size < 1.0) or (test_size + val_size) >= 1.0:
        raise ValueError("test_size and val_size must be in [0, 1) and sum to < 1.0")

    all_comps = list(summary.component_to_indices.keys())
    if external_component_ids is not None:
        ext_set = set(external_component_ids)
        unknown = ext_set - set(all_comps)
        if unknown:
            raise ValueError(f"unknown external_component_ids: {sorted(unknown)}")
        test_comps = [cid for cid in all_comps if cid in ext_set]
        dev_comps = [cid for cid in all_comps if cid not in ext_set]
        if not test_comps or not dev_comps:
            raise ValueError("external holdout requires non-empty test and development components")
        n_val = int(round(len(dev_comps) * val_size)) if val_size > 0 else 0
        if val_size > 0 and n_val == 0:
            n_val = 1
        if n_val >= len(dev_comps) and val_size > 0:
            raise ValueError(
                f"insufficient development components ({len(dev_comps)}) for validation + train"
            )
        train_comps, val_comps, _ = _assign_components_greedily(
            dev_comps, summary, y_arr, target_test=0, target_val=n_val, seed=seed
        )
    else:
        min_comps = 3 if (test_size > 0 and val_size > 0) else (2 if (test_size > 0 or val_size > 0) else 1)
        if summary.n_components < min_comps:
            raise ValueError(
                f"split requires at least {min_comps} connected components; found {summary.n_components}"
            )
        n_test = max(1, int(round(summary.n_components * test_size))) if test_size > 0 else 0
        n_val = max(1, int(round(summary.n_components * val_size))) if val_size > 0 else 0
        while n_test + n_val >= summary.n_components:
            if n_val > 1:
                n_val -= 1
            elif n_test > 1:
                n_test -= 1
            else:
                raise ValueError(
                    f"only {summary.n_components} connected components available; cannot preserve train+val+test"
                )
        train_comps, val_comps, test_comps = _assign_components_greedily(
            all_comps, summary, y_arr, target_test=n_test, target_val=n_val, seed=seed
        )

    def _indices(comps: list[str]) -> np.ndarray:
        return np.asarray(
            sorted(i for cid in comps for i in summary.component_to_indices[cid]),
            dtype=int,
        )

    tr_idx = _indices(train_comps)
    va_idx = _indices(val_comps)
    te_idx = _indices(test_comps)

    if len(tr_idx) == 0:
        raise ValueError("connected-component split yielded empty training partition")
    if test_size > 0 and len(te_idx) == 0:
        raise ValueError("connected-component split yielded empty test partition")
    if val_size > 0 and len(va_idx) == 0:
        raise ValueError("connected-component split yielded empty validation partition")

    if y_arr is not None and require_two_classes_per_split:
        for name, idxs in (("train", tr_idx), ("validation", va_idx), ("test", te_idx)):
            if len(idxs) and len(np.unique(y_arr[idxs])) < 2:
                raise ValueError(
                    f"partition {name} collapsed to a single class ({np.unique(y_arr[idxs]).tolist()}); "
                    "insufficient independent connected components"
                )

    part_by_idx = [""] * len(records)
    for idx in tr_idx:
        part_by_idx[idx] = "train"
    for idx in va_idx:
        part_by_idx[idx] = "validation"
    for idx in te_idx:
        part_by_idx[idx] = "test"
    issues = verify_zero_multi_axis_leakage(records, part_by_idx)
    if issues:
        raise RuntimeError(f"connected-component split violated zero-leakage invariant: {issues}")

    return ComponentSplitPlan(
        component_summary=summary,
        train_indices=tr_idx,
        val_indices=va_idx,
        test_indices=te_idx,
        train_components=tuple(sorted(train_comps)),
        val_components=tuple(sorted(val_comps)),
        test_components=tuple(sorted(test_comps)),
        leakage_issues=issues,
    )
