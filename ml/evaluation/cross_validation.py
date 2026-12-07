"""Leakage-aware cross-validation; grouped inputs never fall back to row splits."""
from __future__ import annotations

from typing import Any, Callable, Sequence

import numpy as np

from ml.config import RANDOM_SEED, seed_everything
from ml.evaluation.evaluate import evaluate_pairwise_predictions, evaluate_proba
from ml.evaluation.reporting import summarize_fold_metrics
from ml.evaluation.splitting import connected_component_cv_splits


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


def compute_fold_reference_vector(
    row_indices: Sequence[int] | np.ndarray,
    row_metadata: Sequence[dict[str, Any]],
    feature_vectors_by_pair: dict[str, np.ndarray],
    *,
    lower_is_better: bool = False,
) -> np.ndarray:
    """Compute pairwise reference centroid strictly from top-valued training rows."""
    best_by_label: dict[str, tuple[float, np.ndarray]] = {}
    for idx in row_indices:
        meta = row_metadata[int(idx)]
        for side_prefix in ("left", "right"):
            lid = str(meta[f"{side_prefix}_label_id"])
            pair_id = str(meta[f"{side_prefix}_pair_id"])
            val = float(meta[f"{side_prefix}_value"])
            vec = feature_vectors_by_pair[pair_id]
            best_by_label[lid] = (val, vec)
    if not best_by_label:
        raise ValueError("cannot compute training reference vector from empty fold")
    values = [v for v, _ in best_by_label.values()]
    ref_target = min(values) if lower_is_better else max(values)
    selected = np.vstack([vec for v, vec in best_by_label.values() if v == ref_target])
    return np.mean(selected, axis=0).astype(np.float64)


def cross_validate_pairwise_dataset(
    dataset,
    make_fn: Callable[[], Any],
    *,
    n_splits: int = 5,
    seed: int = RANDOM_SEED,
    include_logreg_baseline: bool = True,
) -> dict[str, Any]:
    """Run connected-component CV with inner-fold reference & structural diagnostics."""
    from ml.data.pairwise import validate_feature_matrix
    from ml.training.baselines import make_baseline

    seed_everything(seed)
    X = validate_feature_matrix(dataset.X_diff)
    y = np.asarray(dataset.y, dtype=int).ravel()
    folds, summary = connected_component_cv_splits(
        dataset.leakage_records, y=y, n_splits=n_splits
    )
    lower_better = bool(
        dataset.endpoint
        and "lower_is_better" in dataset.endpoint.endpoint_definition.lower()
    )
    vectors = dataset.feature_store.complete_vectors

    per_fold: list[dict[str, Any]] = []
    logreg_fold_aucs: list[float] = []
    logreg_fold_concs: list[float] = []

    for fold_id, (tr_idx, te_idx) in enumerate(folds):
        fold_ref = compute_fold_reference_vector(
            tr_idx,
            dataset.row_metadata,
            vectors,
            lower_is_better=lower_better,
        )
        model = make_fn()
        model.fit(X[tr_idx], y[tr_idx])
        proba = model.predict_proba(X[te_idx])[:, 1]

        te_meta = [dataset.row_metadata[int(i)] for i in te_idx]
        eval_dict = evaluate_pairwise_predictions(
            y[te_idx],
            proba,
            comparison_ids=[m["comparison_id"] for m in te_meta],
            orientations=[m["orientation"] for m in te_meta],
            left_pairs=[m["left_pair_id"] for m in te_meta],
            right_pairs=[m["right_pair_id"] for m in te_meta],
            y_train=y[tr_idx],
        )
        train_comps = sorted({summary.component_ids[int(i)] for i in tr_idx})
        test_comps = sorted({summary.component_ids[int(i)] for i in te_idx})
        eval_dict["fold"] = fold_id
        eval_dict["n_train_rows"] = int(len(tr_idx))
        eval_dict["n_test_rows"] = int(len(te_idx))
        eval_dict["n_train_components"] = len(train_comps)
        eval_dict["n_test_components"] = len(test_comps)
        eval_dict["test_components"] = test_comps
        eval_dict["fold_reference_norm"] = float(np.linalg.norm(fold_ref))

        if include_logreg_baseline:
            lr = make_baseline("logreg", seed=seed)
            lr.fit(X[tr_idx], y[tr_idx])
            lr_proba = lr.predict_proba(X[te_idx])[:, 1]
            lr_eval = evaluate_pairwise_predictions(
                y[te_idx],
                lr_proba,
                comparison_ids=[m["comparison_id"] for m in te_meta],
            )
            eval_dict["logreg_baseline"] = {
                "auc": lr_eval["auc"],
                "concordance": lr_eval["concordance"],
                "brier_score": lr_eval["brier_score"],
                "log_loss": lr_eval["log_loss"],
            }
            logreg_fold_aucs.append(lr_eval["auc"])
            logreg_fold_concs.append(lr_eval["concordance"])

        per_fold.append(eval_dict)

    return {
        "n_splits": n_splits,
        "n_components": summary.n_components,
        "axis_shared_edges": summary.axis_shared_edges,
        "per_fold": per_fold,
        "summary": summarize_fold_metrics(per_fold, seed=seed),
        "logreg_baseline_summary": {
            "auc_mean": float(np.nanmean(logreg_fold_aucs)) if logreg_fold_aucs else float("nan"),
            "concordance_mean": float(np.nanmean(logreg_fold_concs)) if logreg_fold_concs else float("nan"),
        } if include_logreg_baseline else {},
    }
