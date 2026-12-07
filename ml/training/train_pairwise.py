"""Guarded XGBoost pairwise trainer (Task 10D.104 contract).

Trains an XGBoost classifier on validated, leakage-safe difference vectors
(X_left - X_right) with inner-fold reference computation, held-out evaluation,
and mandatory Task 10D.104 training-readiness enforcement.
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import os
from typing import Any, Sequence

import numpy as np

from feature_engineering.feature_schema import FEATURE_ORDER
from ml.config import RANDOM_SEED, seed_everything
from ml.data.datasets import save_artifact
from ml.data.pairwise import (
    build_pairwise_df,
    prohibit_stage_rank,
    validate_feature_matrix,
)
from ml.data.pairwise_loader import CanonicalPairwiseDataset
from ml.evaluation.cross_validation import (
    compute_fold_reference_vector,
    cross_validate_pairwise_dataset,
)
from ml.evaluation.evaluate import evaluate_pairwise_predictions
from ml.evaluation.reporting import (
    build_pairwise_evaluation_report,
    render_evaluation_markdown,
)
from ml.evaluation.splitting import connected_component_train_val_test_split
from ml.training.baselines import make_baseline
from ml.training.config import XGBoostHyperparameters
from ml.training.readiness import (
    TrainingReadinessError,
    check_training_readiness,
    evaluate_repository_readiness,
)
from ml.training.train_xgboost import DEFAULT_PARAMS, make_model


_PROTECTED_INDICATIONS = {"NSCLC", "HCC", "HNSCC", "PDAC"}


def train_pairwise_df(
    df,
    feature_cols: list[str],
    params: XGBoostHyperparameters | dict[str, Any] | None = None,
    max_pairs: int | None = None,
    seed: int = RANDOM_SEED,
    *,
    rank_col: str = "outcome_rank",
) -> dict[str, Any]:
    """Fit pairwise XGBoost from an explicit outcome-rank dataframe (rejects stage_rank)."""
    seed_everything(seed)
    prohibit_stage_rank(rank_col, context="train_pairwise_df")

    ind_col = "indication" if "indication" in df.columns else "indication_scope"
    indications = df[ind_col].astype(str).unique()
    if len(indications) != 1:
        raise ValueError("train one indication-specific pairwise model at a time")
    if str(indications[0]).strip().upper() in _PROTECTED_INDICATIONS:
        raise ValueError(
            f"direct dataframe fitting is blocked for protected indication {indications[0]}; "
            "use train_pairwise_xgboost with approved Task 10D.104 readiness gates instead"
        )

    built = build_pairwise_df(
        df, feature_cols, rank_col=rank_col, max_pairs=max_pairs, seed=seed
    )
    Xd = validate_feature_matrix(
        built["X_diff"],
        pair_ids=built["comparison_ids"],
        indications=built["indications"],
        feature_names=feature_cols,
    )
    if built["n_pairs"] == 0:
        raise ValueError(
            f"indication={indications[0]} has no valid unequal-outcome pairwise comparisons"
        )
    model = make_model(params, preset="small_sample_regularized", seed=seed)
    model.fit(Xd, built["y"])

    ranks = df[rank_col].to_numpy()
    best = validate_feature_matrix(
        df.loc[ranks == ranks.min(), feature_cols].to_numpy(),
        pair_ids=df.loc[ranks == ranks.min(), "pair_id"].astype(str).tolist()
        if "pair_id" in df
        else None,
        indications=[str(indications[0])] * int((ranks == ranks.min()).sum()),
        feature_names=feature_cols,
    )
    ref = best.mean(axis=0)
    return {
        "model": model,
        "features": list(feature_cols),
        "kind": "xgboost_pairwise",
        "reference": ref,
        "n_pairs": built["n_pairs"],
        "indication": str(indications[0]),
        "random_seed": seed,
    }


def _subset_dataset_for_cv(
    dataset: CanonicalPairwiseDataset,
    indices: np.ndarray,
) -> CanonicalPairwiseDataset:
    """Slice a CanonicalPairwiseDataset strictly to development rows for inner CV."""
    idx_list = [int(i) for i in indices]
    sub_leakage = tuple(
        dataclasses.replace(dataset.leakage_records[i], row_index=pos)
        for pos, i in enumerate(idx_list)
    )
    sub_meta = tuple(dataset.row_metadata[i] for i in idx_list)
    return dataclasses.replace(
        dataset,
        X_diff=dataset.X_diff[idx_list],
        y=dataset.y[idx_list],
        row_metadata=sub_meta,
        leakage_records=sub_leakage,
    )


def train_pairwise_xgboost(
    dataset: CanonicalPairwiseDataset,
    *,
    hyperparameters: XGBoostHyperparameters | None = None,
    n_cv_splits: int = 3,
    val_size: float = 0.0,
    test_size: float = 0.25,
    external_component_ids: Sequence[str] | None = None,
    require_external_cohort: bool = True,
    prediction_unit_reference: str | None = None,
    scientific_owner_authorization: str | None = None,
    seed: int = RANDOM_SEED,
) -> dict[str, Any]:
    """Run readiness gates, leakage-safe splitting, CV, and held-out XGBoost training."""
    seed_everything(seed)
    cfg = hyperparameters or XGBoostHyperparameters.small_sample_regularized(seed=seed)

    readiness = check_training_readiness(
        dataset,
        hyperparameters=cfg,
        min_components=max(2, n_cv_splits + (1 if require_external_cohort or test_size > 0 else 0)),
        n_cv_splits=n_cv_splits,
        external_component_ids=external_component_ids,
        require_external_cohort=require_external_cohort,
        prediction_unit_reference=prediction_unit_reference,
        scientific_owner_authorization=scientific_owner_authorization,
    )
    if not readiness.is_ready:
        raise TrainingReadinessError(readiness)

    split_plan = connected_component_train_val_test_split(
        dataset.leakage_records,
        dataset.y,
        test_size=test_size if external_component_ids is None else 0.0,
        val_size=val_size,
        external_component_ids=external_component_ids,
        seed=seed,
    )
    if not split_plan.is_leakage_free:
        raise RuntimeError(f"split violated leakage invariant: {split_plan.leakage_issues}")

    def _model_factory():
        return make_model(cfg, seed=seed)

    dev_dataset = _subset_dataset_for_cv(dataset, split_plan.train_indices)
    cv_result = cross_validate_pairwise_dataset(
        dev_dataset,
        _model_factory,
        n_splits=n_cv_splits,
        seed=seed,
        include_logreg_baseline=True,
    )

    # Fit final model exclusively on training indices.
    X_train = dataset.X_diff[split_plan.train_indices]
    y_train = dataset.y[split_plan.train_indices]
    model = _model_factory()
    model.fit(X_train, y_train)

    lower_better = bool(
        dataset.endpoint
        and "lower_is_better" in dataset.endpoint.endpoint_definition.lower()
    )
    reference = compute_fold_reference_vector(
        split_plan.train_indices,
        dataset.row_metadata,
        dataset.feature_store.complete_vectors,
        lower_is_better=lower_better,
    )

    val_metrics = None
    if len(split_plan.val_indices) > 0:
        val_meta = [dataset.row_metadata[int(i)] for i in split_plan.val_indices]
        val_probs = model.predict_proba(dataset.X_diff[split_plan.val_indices])[:, 1]
        val_metrics = evaluate_pairwise_predictions(
            dataset.y[split_plan.val_indices],
            val_probs,
            comparison_ids=[m["comparison_id"] for m in val_meta],
            orientations=[m["orientation"] for m in val_meta],
            left_pairs=[m["left_pair_id"] for m in val_meta],
            right_pairs=[m["right_pair_id"] for m in val_meta],
            y_train=y_train,
        )

    te_meta = [dataset.row_metadata[int(i)] for i in split_plan.test_indices]
    te_probs = model.predict_proba(dataset.X_diff[split_plan.test_indices])[:, 1]
    heldout_metrics = evaluate_pairwise_predictions(
        dataset.y[split_plan.test_indices],
        te_probs,
        comparison_ids=[m["comparison_id"] for m in te_meta],
        orientations=[m["orientation"] for m in te_meta],
        left_pairs=[m["left_pair_id"] for m in te_meta],
        right_pairs=[m["right_pair_id"] for m in te_meta],
        y_train=y_train,
    )

    lr = make_baseline("logreg", seed=seed)
    lr.fit(X_train, y_train)
    lr_te_probs = lr.predict_proba(dataset.X_diff[split_plan.test_indices])[:, 1]
    lr_heldout = evaluate_pairwise_predictions(
        dataset.y[split_plan.test_indices],
        lr_te_probs,
        comparison_ids=[m["comparison_id"] for m in te_meta],
        orientations=[m["orientation"] for m in te_meta],
        y_train=y_train,
    )

    eval_scope = (
        "external_designated_holdout"
        if external_component_ids is not None
        else "internal_connected_component_holdout"
    )
    report = build_pairwise_evaluation_report(
        indication=dataset.indication,
        endpoint_name=dataset.endpoint.endpoint_name if dataset.endpoint else "",
        evaluation_scope=eval_scope,
        hyperparameters=cfg.to_dict(),
        fold_results=cv_result["per_fold"],
        heldout_metrics=heldout_metrics,
        baseline_comparisons={
            "logreg_cv": cv_result.get("logreg_baseline_summary", {}),
            "logreg_heldout": {
                "concordance": lr_heldout["concordance"],
                "auc": lr_heldout["auc"],
                "brier_score": lr_heldout["brier_score"],
                "log_loss": lr_heldout["log_loss"],
            },
            "null_prior_heldout": heldout_metrics.get("null_prior_baseline", {}),
        },
        leakage_audit={
            "total_components": split_plan.component_summary.n_components,
            "axis_shared_edges": split_plan.component_summary.axis_shared_edges,
            "train_components": list(split_plan.train_components),
            "val_components": list(split_plan.val_components),
            "test_components": list(split_plan.test_components),
            "zero_leakage_verified": split_plan.is_leakage_free,
        },
        warnings=readiness.warnings,
        seed=seed,
    )
    markdown = render_evaluation_markdown(report)

    return {
        "bundle_version": "1.0",
        "model": model,
        "features": list(FEATURE_ORDER),
        "kind": "xgboost_pairwise",
        "reference": reference,
        "n_pairs": dataset.n_accepted_comparisons,
        "indication": dataset.indication,
        "endpoint_name": dataset.endpoint.endpoint_name if dataset.endpoint else None,
        "endpoint_definition": dataset.endpoint.endpoint_definition if dataset.endpoint else None,
        "hyperparameters": cfg.to_dict(),
        "random_seed": seed,
        "dataset_sha256_manifest": dict(dataset.sha256_manifest),
        "feature_store_sha256": dataset.feature_store.sha256,
        "readiness_report": readiness.to_dict(),
        "split_plan_summary": {
            "n_train_rows": int(len(split_plan.train_indices)),
            "n_val_rows": int(len(split_plan.val_indices)),
            "n_test_rows": int(len(split_plan.test_indices)),
            "train_components": list(split_plan.train_components),
            "val_components": list(split_plan.val_components),
            "test_components": list(split_plan.test_components),
        },
        "validation_metrics": val_metrics,
        "heldout_evaluation_summary": heldout_metrics,
        "cv_evaluation_summary": cv_result,
        "evaluation_report": report,
        "evaluation_markdown": markdown,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--check-repo-readiness",
        action="store_true",
        help="Verify live repository G1-G10 readiness without fitting any model",
    )
    ap.add_argument("--csv", required=False)
    ap.add_argument("--features", nargs="+", default=list(FEATURE_ORDER))
    ap.add_argument("--rank-col", default="outcome_rank")
    ap.add_argument("--out", default=os.getenv("MODEL_PATH", "models/xgb_pairwise_v1.pkl"))
    ap.add_argument("--max-pairs", type=int, default=None)
    ap.add_argument("--seed", type=int, default=RANDOM_SEED)
    args = ap.parse_args()

    if args.check_repo_readiness or not args.csv:
        report = evaluate_repository_readiness(".")
        print(json.dumps(report, indent=2))
        return 0 if report["verdict"] == "READY" else 2

    import pandas as pd

    df = pd.read_csv(args.csv)
    bundle = train_pairwise_df(
        df,
        args.features,
        max_pairs=args.max_pairs,
        seed=args.seed,
        rank_col=args.rank_col,
    )
    save_artifact(bundle, args.out)
    print(f"saved -> {args.out} (pairs={bundle['n_pairs']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
