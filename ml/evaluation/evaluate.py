"""Unified evaluation: proba -> AUC + classification report + pairwise diagnostics."""
from __future__ import annotations

from typing import Any, Sequence

import numpy as np

from .metrics import (
    arm_confounding_sensitivity,
    brier_score_safe,
    classification_report_dict,
    log_loss_safe,
    null_prior_baseline_probs,
    orientation_symmetry_error,
    pairwise_concordance,
    roc_auc_safe,
    transitivity_violation_rate,
)


def evaluate_proba(y_true, y_score, threshold: float = 0.5) -> dict:
    y_score = np.asarray(y_score, dtype=float).ravel()
    y_pred = (y_score >= threshold).astype(int)
    out = {"auc": roc_auc_safe(y_true, y_score), "threshold": threshold}
    out.update(classification_report_dict(y_true, y_pred))
    return out


def evaluate_pairwise_predictions(
    y_true,
    y_score,
    *,
    comparison_ids: Sequence[str] | None = None,
    orientations: Sequence[str] | None = None,
    left_pairs: Sequence[str] | None = None,
    right_pairs: Sequence[str] | None = None,
    y_train=None,
    threshold: float = 0.5,
) -> dict[str, Any]:
    """Compute held-out discrimination, calibration, pairwise structural, and null checks."""
    y_arr = np.asarray(y_true, dtype=int).ravel()
    p_arr = np.asarray(y_score, dtype=float).ravel()
    report = evaluate_proba(y_arr, p_arr, threshold=threshold)
    report["n_rows"] = int(len(y_arr))
    report["brier_score"] = brier_score_safe(y_arr, p_arr)
    report["log_loss"] = log_loss_safe(y_arr, p_arr)
    report["concordance"] = pairwise_concordance(y_arr, p_arr, comparison_ids=comparison_ids)

    if comparison_ids is not None and orientations is not None:
        report["symmetry"] = orientation_symmetry_error(comparison_ids, orientations, p_arr)
    else:
        report["symmetry"] = {
            "n_mirrored_pairs": 0,
            "mean_symmetry_error": float("nan"),
            "max_symmetry_error": float("nan"),
        }

    if left_pairs is not None and right_pairs is not None:
        edge_list: list[tuple[str, str, float]] = []
        if orientations is not None:
            for l_id, r_id, orient, prob in zip(left_pairs, right_pairs, orientations, p_arr.tolist()):
                if orient == "pair1_minus_pair2":
                    edge_list.append((str(l_id), str(r_id), float(prob)))
        else:
            for l_id, r_id, prob in zip(left_pairs, right_pairs, p_arr.tolist()):
                edge_list.append((str(l_id), str(r_id), float(prob)))
        report["transitivity"] = transitivity_violation_rate(edge_list)
        report["arm_confounding"] = arm_confounding_sensitivity(
            y_arr, p_arr, left_pairs, right_pairs, comparison_ids=comparison_ids
        )
    else:
        report["transitivity"] = {"triples_evaluated": 0, "cyclic_violations": 0, "violation_rate": float("nan")}
        report["arm_confounding"] = {"dominant_targets": [], "per_hub": {}}

    if y_train is not None and len(y_arr) > 0:
        null_p = null_prior_baseline_probs(y_train, len(y_arr))
        report["null_prior_baseline"] = {
            "prior_positive_rate": float(null_p[0]),
            "auc": roc_auc_safe(y_arr, null_p),
            "concordance": pairwise_concordance(y_arr, null_p, comparison_ids=comparison_ids),
            "brier_score": brier_score_safe(y_arr, null_p),
            "log_loss": log_loss_safe(y_arr, null_p),
        }
    return report
