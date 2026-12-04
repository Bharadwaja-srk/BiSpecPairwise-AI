import numpy as np
import pytest

from ml.training.baselines import _clean, compare, train_baseline


@pytest.mark.parametrize("bad_value", [None, np.nan, np.inf, -np.inf, "not-a-number"])
def test_clean_rejects_missing_non_numeric_and_non_finite_values(bad_value):
    with pytest.raises(ValueError, match=r"row 0: safety_score"):
        _clean(
            [[0.0, bad_value]],
            feature_names=["target_activity_1", "safety_score"],
        )


def test_clean_preserves_a_genuine_numeric_zero():
    cleaned = _clean([[0.0, 1.0]], feature_names=["a", "b"])
    assert cleaned[0, 0] == 0.0
    assert np.isfinite(cleaned).all()


def test_baseline_fit_rejects_incomplete_features_with_actionable_location():
    X = [[0.0, np.nan], [1.0, 2.0]]
    with pytest.raises(ValueError, match=r"training features.*row pair-A: safety_score"):
        train_baseline(
            X,
            [0, 1],
            "logreg",
            feature_names=["target_activity_1", "safety_score"],
            row_ids=["pair-A", "pair-B"],
        )


def test_baseline_scoring_rejects_incomplete_features_before_fitting(monkeypatch):
    def unexpected_fit(*args, **kwargs):
        pytest.fail("comparison attempted to fit before validating scoring features")

    monkeypatch.setattr("ml.training.baselines.train_baseline", unexpected_fit)
    with pytest.raises(ValueError, match=r"scoring features.*row pair-test: safety_score"):
        compare(
            [[0.0, 1.0], [1.0, 0.0]],
            [0, 1],
            [[np.inf, 1.0]],
            [0],
            feature_names=["safety_score", "target_activity_1"],
            test_row_ids=["pair-test"],
        )


def test_baseline_validation_accepts_finite_zero_values():
    cleaned = _clean([[0.0, 1.0], [2.0, 0.0]])
    assert np.count_nonzero(cleaned == 0.0) == 2
    assert np.isfinite(cleaned).all()

