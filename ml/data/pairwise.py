"""Strict indication-scoped pairwise learning data and group splitting."""
from __future__ import annotations

import itertools
import json
import math
from typing import Any, Sequence

import numpy as np
import pandas as pd

from feature_engineering.feature_schema import FEATURE_ORDER


def canonical_pair_id(target1: str, target2: str) -> str:
    """Return an order-independent pair ID and reject self-pairs."""
    a, b = str(target1).strip().upper(), str(target2).strip().upper()
    if not a or not b:
        raise ValueError("target pair requires two non-empty target symbols")
    if a == b:
        raise ValueError(f"same-canonical-pair comparison is invalid: {a}__{b}")
    return "__".join(sorted((a, b)))


def _canonicalize_pair_id(value: Any, *, row: int, indication: str) -> str:
    if isinstance(value, (tuple, list)) and len(value) == 2:
        return canonical_pair_id(value[0], value[1])
    parts = str(value or "").strip().split("__")
    if len(parts) != 2:
        raise ValueError(
            f"indication={indication} row={row} pair_id={value!r}: "
            "expected a canonical target1__target2 identity"
        )
    return canonical_pair_id(parts[0], parts[1])


def validate_feature_matrix(
    features: Any,
    *,
    pair_ids: Sequence[str] | None = None,
    indications: Sequence[str] | None = None,
    feature_names: Sequence[str] | None = None,
) -> np.ndarray:
    """Validate and convert a feature matrix without imputing any value."""
    raw = np.asarray(features)
    if raw.ndim != 2:
        raise ValueError(f"features must be a two-dimensional matrix; got shape {raw.shape}")
    if raw.shape[1] == 0:
        raise ValueError("feature matrix must contain at least one feature")
    if feature_names is not None and list(feature_names) != FEATURE_ORDER:
        raise ValueError(
            f"incorrect feature order; expected canonical order {FEATURE_ORDER}, "
            f"received {list(feature_names)}"
        )
    if feature_names is not None and raw.shape[1] != len(FEATURE_ORDER):
        raise ValueError(
            f"feature count mismatch: expected {len(FEATURE_ORDER)}, got {raw.shape[1]}"
        )

    n_rows, n_features = raw.shape
    pairs = list(pair_ids) if pair_ids is not None else [f"row:{i}" for i in range(n_rows)]
    tumors = list(indications) if indications is not None else ["unspecified"] * n_rows
    if len(pairs) != n_rows or len(tumors) != n_rows:
        raise ValueError("pair_ids and indications must have one value per feature row")
    names = list(feature_names) if feature_names is not None else [f"feature_{i}" for i in range(n_features)]

    X = np.empty((n_rows, n_features), dtype=float)
    for i in range(n_rows):
        indication = str(tumors[i] or "").strip()
        pair_id = str(pairs[i] or "").strip()
        invalid: list[str] = []
        for j, name in enumerate(names):
            value = raw[i, j]
            dtype = np.asarray(value).dtype
            if (
                value is None
                or isinstance(value, (bool, np.bool_))
                or not np.issubdtype(dtype, np.number)
                or np.issubdtype(dtype, np.complexfloating)
            ):
                invalid.append(name)
                continue
            numeric = float(value)
            if not math.isfinite(numeric):
                invalid.append(name)
                continue
            X[i, j] = numeric
        if invalid:
            raise ValueError(
                f"indication={indication or '<missing>'} pair_id={pair_id or '<missing>'}: "
                f"missing, nonnumeric or non-finite feature(s): {invalid}"
            )
    return X


def _validate_ranks(ranks: Any, n_rows: int, pair_ids: Sequence[str], indications: Sequence[str]) -> np.ndarray:
    raw = np.asarray(ranks).reshape(-1)
    if len(raw) != n_rows:
        raise ValueError(f"features/ranks length mismatch: {n_rows} features, {len(raw)} ranks")
    parsed: list[int] = []
    for i, value in enumerate(raw):
        if value is None or isinstance(value, (bool, np.bool_)):
            raise ValueError(f"indication={indications[i]} pair_id={pair_ids[i]}: clinical rank is missing or nonnumeric")
        try:
            number = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"indication={indications[i]} pair_id={pair_ids[i]}: clinical rank is nonnumeric") from exc
        if not math.isfinite(number) or not number.is_integer():
            raise ValueError(f"indication={indications[i]} pair_id={pair_ids[i]}: clinical rank must be a finite integer")
        parsed.append(int(number))
    return np.asarray(parsed, dtype=int)


def build_pairwise(
    features: np.ndarray,
    ranks: np.ndarray,
    pair_ids: Sequence[str] | None = None,
    max_pairs: int | None = None,
    seed: int = 42,
    *,
    indications: Sequence[str] | None = None,
    feature_names: Sequence[str] | None = None,
    source_ids: Sequence[str | None] | None = None,
    target_pairs: Sequence[Any] | None = None,
) -> dict:
    """Build mirrored comparisons only within an indication and across distinct pairs.

    The first emitted orientation always subtracts the lexicographically first
    canonical pair ID from the second. Its label is 1 iff the first pair has
    the more advanced (lower) clinical rank. The mirror reverses both fields.
    """
    raw = np.asarray(features)
    if raw.ndim != 2:
        raise ValueError(f"features must be a two-dimensional matrix; got shape {raw.shape}")
    n_rows = raw.shape[0]
    indications_list = list(indications) if indications is not None else ["unspecified"] * n_rows
    if len(indications_list) != n_rows:
        raise ValueError("indications must have one value per feature row")
    indications_list = [str(x or "").strip() for x in indications_list]
    if any(not x for x in indications_list):
        raise ValueError("each row requires a non-empty indication")

    raw_pair_ids = list(pair_ids) if pair_ids is not None else [f"ROW{i}__ROW{i}_PAIR" for i in range(n_rows)]
    if len(raw_pair_ids) != n_rows:
        raise ValueError("pair_ids must have one value per feature row")
    normalized_pairs = [
        _canonicalize_pair_id(value, row=i, indication=indications_list[i])
        if pair_ids is not None else str(value)
        for i, value in enumerate(raw_pair_ids)
    ]
    X = validate_feature_matrix(
        raw,
        pair_ids=normalized_pairs,
        indications=indications_list,
        feature_names=feature_names,
    )
    rank_values = _validate_ranks(ranks, n_rows, normalized_pairs, indications_list)
    sources = list(source_ids) if source_ids is not None else [None] * n_rows
    pairs_raw = list(target_pairs) if target_pairs is not None else list(normalized_pairs)
    if len(sources) != n_rows or len(pairs_raw) != n_rows:
        raise ValueError("source_ids and target_pairs must have one value per feature row")

    seen: set[tuple[str, str]] = set()
    for indication, pair_id in zip(indications_list, normalized_pairs):
        key = (indication, pair_id)
        if key in seen:
            raise ValueError(
                f"duplicate canonical pair row for indication={indication} pair_id={pair_id}; "
                "select one representative before comparison generation"
            )
        seen.add(key)

    if max_pairs is not None and max_pairs < 0:
        raise ValueError("max_pairs must be non-negative or None")
    combos: list[tuple[int, int]] = []
    for indication in sorted(set(indications_list)):
        indices = [i for i, value in enumerate(indications_list) if value == indication]
        combos.extend(
            (i, j)
            for i, j in itertools.combinations(indices, 2)
            if rank_values[i] != rank_values[j] and normalized_pairs[i] != normalized_pairs[j]
        )

    if max_pairs is not None and len(combos) > max_pairs:
        rng = np.random.default_rng(seed)
        selected = rng.choice(len(combos), max_pairs, replace=False)
        combos = [combos[i] for i in sorted(selected)]

    X_diff: list[np.ndarray] = []
    y: list[int] = []
    row_metadata: list[dict[str, Any]] = []
    comparisons: list[dict[str, Any]] = []
    for i, j in combos:
        if normalized_pairs[i] > normalized_pairs[j]:
            i, j = j, i
        indication = indications_list[i]
        pair1, pair2 = normalized_pairs[i], normalized_pairs[j]
        rank1, rank2 = int(rank_values[i]), int(rank_values[j])
        comparison_id = json.dumps([indication, pair1, pair2], separators=(",", ":"))
        label = int(rank1 < rank2)
        comparisons.append({
            "comparison_id": comparison_id,
            "indication": indication,
            "pair1_id": pair1,
            "pair2_id": pair2,
            "rank1": rank1,
            "rank2": rank2,
            "source_record_id_1": sources[i],
            "source_record_id_2": sources[j],
            "target_pair_1": pairs_raw[i],
            "target_pair_2": pairs_raw[j],
        })
        for orientation, left, right, diff, target in (
            ("pair1_minus_pair2", i, j, X[i] - X[j], label),
            ("pair2_minus_pair1", j, i, X[j] - X[i], 1 - label),
        ):
            X_diff.append(diff)
            y.append(target)
            row_metadata.append({
                "comparison_id": comparison_id,
                "indication": indication,
                "pair1_id": normalized_pairs[left],
                "pair2_id": normalized_pairs[right],
                "rank1": int(rank_values[left]),
                "rank2": int(rank_values[right]),
                "source_record_id_1": sources[left],
                "source_record_id_2": sources[right],
                "target_pair_1": pairs_raw[left],
                "target_pair_2": pairs_raw[right],
                "orientation": orientation,
                "group_pair_ids": (pair1, pair2),
            })

    n_features = X.shape[1]
    return {
        "X_diff": np.asarray(X_diff, dtype=float).reshape((-1, n_features)),
        "y": np.asarray(y, dtype=int),
        "n_source": n_rows,
        "n_pairs": len(comparisons),
        "n_oriented_rows": len(y),
        "comparisons": comparisons,
        "metadata": row_metadata,
        "comparison_ids": [row["comparison_id"] for row in row_metadata],
        "indications": [row["indication"] for row in row_metadata],
        "group_pair_ids": [row["group_pair_ids"] for row in row_metadata],
    }


def prohibit_stage_rank(column_name: str | None, *, context: str = "pairwise training") -> None:
    """Block legacy stage_rank usage as a efficacy or training target column."""
    normalized = str(column_name or "").strip().lower()
    if normalized == "stage_rank":
        raise ValueError(
            f"{context}: 'stage_rank' is prohibited as a training or evaluation label "
            "(Task 10D.88A / 10D.104); supply validated EndpointDefinition-backed outcomes instead."
        )


def group_split(
    pair_ids: Sequence[str], n_splits: int = 5, seed: int = 42
) -> list[tuple[np.ndarray, np.ndarray]]:
    """Return strict GroupKFold splits; infeasible requests raise, never fall back."""
    del seed  # GroupKFold is deterministic and does not use a shuffle seed.
    from sklearn.model_selection import GroupKFold

    ids = np.asarray(pair_ids, dtype=object).reshape(-1)
    if len(ids) == 0 or any(value is None or not str(value).strip() for value in ids):
        raise ValueError("group split requires a non-empty group ID for every row")
    unique_groups = set(str(value) for value in ids)
    if n_splits < 2:
        raise ValueError(f"n_splits must be at least 2; received {n_splits}")
    if n_splits > len(unique_groups):
        raise ValueError(
            f"cannot make {n_splits} leakage-safe folds from {len(unique_groups)} "
            "unique canonical target pairs"
        )
    splitter = GroupKFold(n_splits=n_splits)
    return [(train, test) for train, test in splitter.split(np.zeros(len(ids)), groups=ids)]


def multi_axis_group_split(
    records: Sequence[Any],
    *,
    n_splits: int = 5,
    y: Sequence[int] | np.ndarray | None = None,
) -> tuple[list[tuple[np.ndarray, np.ndarray]], Any]:
    """Return deterministic GroupKFold splits over multi-axis connected components."""
    from ml.evaluation.splitting import connected_component_cv_splits

    return connected_component_cv_splits(records, y=y, n_splits=n_splits)


def build_pairwise_df(
    df: pd.DataFrame,
    feature_cols: list[str],
    rank_col: str = "outcome_rank",
    max_pairs: int | None = None,
    seed: int = 42,
) -> dict:
    """Build strict comparisons from records with canonical feature order and IDs."""
    prohibit_stage_rank(rank_col, context="build_pairwise_df")
    if list(feature_cols) != FEATURE_ORDER:
        raise ValueError(
            f"incorrect feature order; expected canonical order {FEATURE_ORDER}, "
            f"received {list(feature_cols)}"
        )
    missing_features = [name for name in FEATURE_ORDER if name not in df.columns]
    missing_metadata = [name for name in (rank_col,) if name not in df.columns]
    indication_col = "indication" if "indication" in df.columns else "indication_scope"
    if indication_col not in df.columns:
        missing_metadata.append("indication (or indication_scope)")
    if missing_features or missing_metadata:
        context = f" ({indication_col}={df[indication_col].iloc[0]})" if indication_col in df and len(df) else ""
        raise ValueError(
            f"missing training columns{context}: features={missing_features}, metadata={missing_metadata}"
        )

    if "target1" in df.columns and "target2" in df.columns:
        raw_pairs = list(zip(df["target1"].tolist(), df["target2"].tolist()))
        pair_ids = [canonical_pair_id(a, b) for a, b in raw_pairs]
    elif "pair_id" in df.columns:
        raw_pairs = list(df["pair_id"].tolist())
        pair_ids = [
            _canonicalize_pair_id(value, row=i, indication=str(df[indication_col].iloc[i]))
            for i, value in enumerate(raw_pairs)
        ]
    else:
        raise ValueError("training rows require target1/target2 or a canonical pair_id column")

    source_col = next((col for col in ("source_record_id", "source_id", "drug", "source_url") if col in df.columns), None)
    source_ids = df[source_col].astype(str).tolist() if source_col else [None] * len(df)
    return build_pairwise(
        df.loc[:, FEATURE_ORDER].to_numpy(),
        df[rank_col].to_numpy(),
        pair_ids,
        max_pairs=max_pairs,
        seed=seed,
        indications=df[indication_col].astype(str).tolist(),
        feature_names=FEATURE_ORDER,
        source_ids=source_ids,
        target_pairs=raw_pairs,
    )
