"""Validated XGBoost hyperparameter configurations and small-N presets."""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Mapping

from ml.config import RANDOM_SEED


@dataclass(frozen=True)
class XGBoostHyperparameters:
    """Validated hyperparameter configuration for pairwise/pointwise XGBoost."""

    preset: str = "small_sample_regularized"
    learning_rate: float = 0.05
    n_estimators: int = 50
    max_depth: int = 3
    min_child_weight: float = 2.0
    subsample: float = 0.8
    colsample_bytree: float = 0.8
    reg_lambda: float = 5.0
    reg_alpha: float = 1.0
    gamma: float = 0.1
    eval_metric: str = "logloss"
    n_jobs: int = 1
    random_state: int = RANDOM_SEED

    def __post_init__(self) -> None:
        if self.preset not in {"small_sample_regularized", "paper_default", "custom"}:
            raise ValueError(
                f"unsupported hyperparameter preset {self.preset!r}; expected "
                "'small_sample_regularized', 'paper_default', or 'custom'"
            )
        if not math.isfinite(self.learning_rate) or not (0.0 < self.learning_rate <= 1.0):
            raise ValueError(f"learning_rate must be in (0, 1]; got {self.learning_rate}")
        if isinstance(self.n_estimators, bool) or self.n_estimators < 1:
            raise ValueError(f"n_estimators must be an integer >= 1; got {self.n_estimators}")
        if isinstance(self.max_depth, bool) or self.max_depth < 1:
            raise ValueError(f"max_depth must be an integer >= 1; got {self.max_depth}")
        if not math.isfinite(self.min_child_weight) or self.min_child_weight < 0.0:
            raise ValueError(f"min_child_weight must be >= 0; got {self.min_child_weight}")
        if not math.isfinite(self.subsample) or not (0.0 < self.subsample <= 1.0):
            raise ValueError(f"subsample must be in (0, 1]; got {self.subsample}")
        if not math.isfinite(self.colsample_bytree) or not (0.0 < self.colsample_bytree <= 1.0):
            raise ValueError(f"colsample_bytree must be in (0, 1]; got {self.colsample_bytree}")
        if not math.isfinite(self.reg_lambda) or self.reg_lambda < 0.0:
            raise ValueError(f"reg_lambda must be >= 0; got {self.reg_lambda}")
        if not math.isfinite(self.reg_alpha) or self.reg_alpha < 0.0:
            raise ValueError(f"reg_alpha must be >= 0; got {self.reg_alpha}")
        if not math.isfinite(self.gamma) or self.gamma < 0.0:
            raise ValueError(f"gamma must be >= 0; got {self.gamma}")
        if not str(self.eval_metric).strip():
            raise ValueError("eval_metric must be non-empty")
        if isinstance(self.n_jobs, bool) or self.n_jobs == 0:
            raise ValueError(f"n_jobs must be non-zero integer; got {self.n_jobs}")
        if isinstance(self.random_state, bool):
            raise ValueError("random_state cannot be boolean")

    @classmethod
    def small_sample_regularized(cls, *, seed: int = RANDOM_SEED) -> "XGBoostHyperparameters":
        """Task 10D.104 Section 4 regularized preset for small pilot group counts."""
        return cls(
            preset="small_sample_regularized",
            learning_rate=0.05,
            n_estimators=50,
            max_depth=3,
            min_child_weight=2.0,
            subsample=0.8,
            colsample_bytree=0.8,
            reg_lambda=5.0,
            reg_alpha=1.0,
            gamma=0.1,
            eval_metric="logloss",
            n_jobs=1,
            random_state=seed,
        )

    @classmethod
    def paper_default(cls, *, seed: int = RANDOM_SEED) -> "XGBoostHyperparameters":
        """Zhang et al. 2024 baseline parameters (high depth; unsuitable for small N)."""
        return cls(
            preset="paper_default",
            learning_rate=0.1,
            n_estimators=100,
            max_depth=10,
            min_child_weight=1.0,
            subsample=0.9,
            colsample_bytree=0.9,
            reg_lambda=1.0,
            reg_alpha=0.0,
            gamma=0.0,
            eval_metric="logloss",
            n_jobs=1,
            random_state=seed,
        )

    @classmethod
    def from_preset(
        cls,
        preset: str = "small_sample_regularized",
        *,
        overrides: Mapping[str, Any] | None = None,
        seed: int = RANDOM_SEED,
    ) -> "XGBoostHyperparameters":
        if preset == "small_sample_regularized":
            base = cls.small_sample_regularized(seed=seed)
        elif preset == "paper_default":
            base = cls.paper_default(seed=seed)
        elif preset == "custom":
            base = cls(preset="custom", random_state=seed)
        else:
            raise ValueError(f"unknown preset: {preset!r}")

        if not overrides:
            return base
        merged = {**base.to_dict(), **dict(overrides)}
        if "preset" not in overrides:
            merged["preset"] = "custom" if any(
                k != "random_state" and overrides[k] != getattr(base, k)
                for k in overrides
                if hasattr(base, k)
            ) else base.preset
        return cls(**merged)

    def check_sample_size_suitability(self, n_independent_groups: int) -> tuple[str, ...]:
        """Flag tree depth/capacity settings likely to overfit small component counts."""
        warnings: list[str] = []
        if n_independent_groups < 50 and self.max_depth > 4:
            warnings.append(
                f"max_depth={self.max_depth} is overly expressive for small independent group count "
                f"({n_independent_groups} < 50); use small_sample_regularized (max_depth <= 4)"
            )
        if n_independent_groups < 30 and self.reg_lambda < 2.0:
            warnings.append(
                f"reg_lambda={self.reg_lambda} provides weak L2 regularization for {n_independent_groups} groups"
            )
        return tuple(warnings)

    def to_xgb_params(self) -> dict[str, Any]:
        """Return constructor kwargs accepted by xgboost.XGBClassifier."""
        params = asdict(self)
        params.pop("preset", None)
        return params

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
