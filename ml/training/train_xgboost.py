"""XGBoost pointwise training (paper defaults: lr=0.1, 100 trees, depth=10).

Training logic lives here — never inside FastAPI. Reproducible via seed.
"""
from __future__ import annotations

import argparse
import os

from typing import Any

from ml.config import RANDOM_SEED, seed_everything
from ml.data.datasets import save_artifact
from ml.data.pairwise import prohibit_stage_rank, validate_feature_matrix
from ml.training.config import XGBoostHyperparameters


SMALL_SAMPLE_PARAMS: dict[str, Any] = XGBoostHyperparameters.small_sample_regularized().to_xgb_params()
DEFAULT_PARAMS: dict[str, Any] = XGBoostHyperparameters.paper_default().to_xgb_params()


def resolve_hyperparameters(
    params: XGBoostHyperparameters | dict[str, Any] | None = None,
    *,
    preset: str = "small_sample_regularized",
    seed: int = RANDOM_SEED,
) -> XGBoostHyperparameters:
    """Resolve and validate XGBoostHyperparameters from config object, dict, or preset."""
    if isinstance(params, XGBoostHyperparameters):
        return XGBoostHyperparameters.from_preset(
            params.preset,
            overrides={**params.to_dict(), "random_state": seed},
            seed=seed,
        )
    return XGBoostHyperparameters.from_preset(
        preset,
        overrides=params,
        seed=seed,
    )


def make_model(
    params: XGBoostHyperparameters | dict[str, Any] | None = None,
    *,
    preset: str = "paper_default",
    seed: int = RANDOM_SEED,
):
    from xgboost import XGBClassifier

    if isinstance(params, XGBoostHyperparameters):
        cfg = params
    elif params is None and preset == "paper_default":
        cfg = XGBoostHyperparameters.from_preset("paper_default", seed=seed)
    else:
        cfg = resolve_hyperparameters(params, preset=preset, seed=seed)
    return XGBClassifier(**cfg.to_xgb_params())


def train(df, feature_cols: list[str], label_col: str = "label",
          params: XGBoostHyperparameters | dict[str, Any] | None = None,
          seed: int = RANDOM_SEED,
          *,
          preset: str = "small_sample_regularized"):
    seed_everything(seed)
    prohibit_stage_rank(label_col, context="train_xgboost.train")
    missing = [name for name in feature_cols if name not in df.columns]
    if missing:
        raise ValueError(f"missing feature columns: {missing}")
    X = validate_feature_matrix(df.loc[:, feature_cols].to_numpy(), feature_names=feature_cols)
    y = df[label_col].to_numpy()
    cfg = resolve_hyperparameters(params, preset=preset, seed=seed)
    model = make_model(cfg, seed=seed)
    model.fit(X, y)
    return model


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--features", nargs="+", required=True)
    ap.add_argument("--label", default="label")
    ap.add_argument("--out", default=os.getenv("MODEL_PATH",
                                               "models/xgb_pointwise.pkl"))
    ap.add_argument("--seed", type=int, default=RANDOM_SEED)
    args = ap.parse_args()
    import pandas as pd

    df = pd.read_csv(args.csv)
    model = train(df, args.features, args.label, seed=args.seed)
    save_artifact({"model": model, "features": args.features,
                   "kind": "xgboost_pointwise"}, args.out)
    print(f"saved -> {args.out}")


if __name__ == "__main__":
    main()
