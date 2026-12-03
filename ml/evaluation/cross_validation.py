"""Leakage-aware cross-validation; grouped inputs never fall back to row splits."""
from __future__ import annotations

import numpy as np

from .evaluate import evaluate_proba


def cross_validate(
    X, y, make_fn, groups: list[str] | None = None,
    n_splits: int = 5, seed: int = 42,
) -> dict:
    from sklearn.model_selection import GroupKFold
    from ml.data.pairwise import validate_feature_matrix

    X = validate_feature_matrix(X)
    y = np.asarray(y).ravel()
    if len(X) != len(y):
        raise ValueError(f"feature/label length mismatch: {len(X)} features, {len(y)} labels")
    if groups is None:
        raise ValueError("leakage-safe cross-validation requires canonical target-pair groups")
    group_values = np.asarray(groups, dtype=object).reshape(-1)
    if len(group_values) != len(X):
        raise ValueError("groups must have one canonical identity per row")
    unique_groups = set(group_values.tolist())
    if n_splits < 2 or n_splits > len(unique_groups):
        raise ValueError(
            f"cannot make {n_splits} group folds from {len(unique_groups)} unique groups"
        )
    splitter = GroupKFold(n_splits=n_splits).split(X, y, groups=group_values)
    aucs = []
    for tr, te in splitter:
        m = make_fn()
        m.fit(X[tr], y[tr])
        proba = m.predict_proba(X[te])[:, 1]
        aucs.append(evaluate_proba(y[te], proba)["auc"])
    aucs = np.array(aucs, dtype=float)
    return {"auc_per_fold": aucs.tolist(),
            "auc_mean": float(np.nanmean(aucs)),
            "auc_std": float(np.nanstd(aucs))}
