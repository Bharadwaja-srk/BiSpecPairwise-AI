"""Baseline models with a common fit/predict interface (paper §Experimental settings).

LogReg (L2 C=10 ~ 1/0.1, 1000 iter), DT (min_leaf 5, depth 10),
RF (100 trees), GBDT (lr 0.1, 100 trees), MLP baseline (DNN-lite).
All metrics computed by caller — never hardcoded.
"""
from __future__ import annotations

import numpy as np
from feature_engineering.feature_schema import FEATURE_ORDER


def _clean(
    X: np.ndarray,
    *,
    feature_names: list[str] | None = None,
    row_ids: list[str] | None = None,
    input_name: str = "features",
) -> np.ndarray:
    """Convert a feature matrix only after verifying every value is finite.

    Missing biological values are not imputed. Error messages identify the
    affected row and feature so callers can repair the source data or exclude
    the incomplete example explicitly.
    """
    raw = np.asarray(X, dtype=object)
    if raw.ndim != 2:
        raise ValueError(f"{input_name} must be a two-dimensional feature matrix; got shape {raw.shape}")
    if raw.shape[1] == 0:
        raise ValueError(f"{input_name} must contain at least one feature")

    if feature_names is None:
        names = FEATURE_ORDER if raw.shape[1] == len(FEATURE_ORDER) else [
            f"feature_{i}" for i in range(raw.shape[1])
        ]
    else:
        names = list(feature_names)
        if len(names) != raw.shape[1]:
            raise ValueError(
                f"{input_name} feature_names has {len(names)} entries; "
                f"matrix has {raw.shape[1]} columns"
            )
    if row_ids is not None and len(row_ids) != raw.shape[0]:
        raise ValueError(
            f"{input_name} row_ids has {len(row_ids)} entries; matrix has {raw.shape[0]} rows"
        )

    clean = np.empty(raw.shape, dtype=float)
    invalid_rows: list[str] = []
    for i in range(raw.shape[0]):
        invalid_features: list[str] = []
        for j, value in enumerate(raw[i]):
            try:
                if value is None or isinstance(value, (bool, np.bool_)):
                    raise ValueError
                number = float(value)
                if not np.isfinite(number):
                    raise ValueError
                clean[i, j] = number
            except (TypeError, ValueError, OverflowError):
                invalid_features.append(names[j])
        if invalid_features:
            row_label = str(row_ids[i]) if row_ids is not None else str(i)
            invalid_rows.append(f"row {row_label}: {', '.join(invalid_features)}")

    if invalid_rows:
        raise ValueError(
            f"{input_name} must contain finite numeric values; missing, nonnumeric, "
            f"or non-finite values found at {'; '.join(invalid_rows)}. "
            "No rows were dropped or imputed."
        )
    return clean


def make_baseline(name: str, seed: int = 42):
    from sklearn.ensemble import (GradientBoostingClassifier,
                                  RandomForestClassifier)
    from sklearn.linear_model import LogisticRegression
    from sklearn.neural_network import MLPClassifier
    from sklearn.tree import DecisionTreeClassifier

    if name == "logreg":
        return LogisticRegression(C=10.0, max_iter=1000, random_state=seed)
    if name == "tree":
        return DecisionTreeClassifier(min_samples_leaf=5, max_depth=10,
                                      random_state=seed)
    if name == "rf":
        return RandomForestClassifier(n_estimators=100, random_state=seed,
                                      n_jobs=-1)
    if name == "gbdt":
        return GradientBoostingClassifier(learning_rate=0.1, n_estimators=100,
                                          random_state=seed)
    if name == "dnn":
        return MLPClassifier(hidden_layer_sizes=(256, 128, 64, 32),
                             activation="relu", max_iter=500,
                             random_state=seed)
    raise ValueError(f"unknown baseline: {name}")


BASELINES = ["logreg", "tree", "rf", "gbdt", "dnn"]


def train_baseline(
    X, y, name: str, seed: int = 42, *, feature_names: list[str] | None = None,
    row_ids: list[str] | None = None,
):
    clean = _clean(X, feature_names=feature_names, row_ids=row_ids, input_name="training features")
    labels = np.asarray(y).ravel()
    if len(labels) != len(clean):
        raise ValueError(f"training labels has {len(labels)} rows; features has {len(clean)} rows")
    m = make_baseline(name, seed)
    m.fit(clean, labels)
    return m


def compare(
    X_tr, y_tr, X_te, y_te, seed: int = 42, *,
    feature_names: list[str] | None = None,
    train_row_ids: list[str] | None = None,
    test_row_ids: list[str] | None = None,
) -> dict:
    from ml.evaluation.metrics import roc_auc_safe

    X_train = _clean(
        X_tr, feature_names=feature_names, row_ids=train_row_ids,
        input_name="training features",
    )
    X_test = _clean(
        X_te, feature_names=feature_names, row_ids=test_row_ids,
        input_name="scoring features",
    )
    y_train = np.asarray(y_tr).ravel()
    y_test = np.asarray(y_te).ravel()
    if len(y_train) != len(X_train):
        raise ValueError(f"training labels has {len(y_train)} rows; features has {len(X_train)} rows")
    if len(y_test) != len(X_test):
        raise ValueError(f"scoring labels has {len(y_test)} rows; features has {len(X_test)} rows")

    out: dict = {}
    for name in BASELINES:
        try:
            m = train_baseline(X_train, y_train, name, seed, feature_names=feature_names)
            proba = m.predict_proba(X_test)[:, 1]
            out[name] = {"auc": roc_auc_safe(y_test, proba)}
        except Exception as e:  # e.g. tiny synthetic data
            out[name] = {"auc": float("nan"), "error": str(e)}
    return out
