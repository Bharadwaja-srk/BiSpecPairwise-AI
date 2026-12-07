"""Structured evaluation reporting for BSPAI pairwise models."""
from __future__ import annotations

import math
from typing import Any, Mapping, Sequence

from ml.evaluation.metrics import bootstrap_confidence_interval


def _fmt_float(val: Any) -> str:
    try:
        num = float(val)
    except (TypeError, ValueError):
        return "N/A"
    return "NaN" if not math.isfinite(num) else f"{num:.4f}"


def summarize_fold_metrics(
    fold_results: Sequence[Mapping[str, Any]],
    *,
    seed: int = 42,
) -> dict[str, Any]:
    """Summarize per-fold metrics with deterministic bootstrap confidence intervals."""
    metrics = ("auc", "concordance", "brier_score", "log_loss", "accuracy")
    summary: dict[str, Any] = {"n_folds": len(fold_results), "metrics": {}}
    for metric in metrics:
        vals = [fold.get(metric, float("nan")) for fold in fold_results]
        summary["metrics"][metric] = bootstrap_confidence_interval(vals, seed=seed)
    return summary


def build_pairwise_evaluation_report(
    *,
    indication: str,
    endpoint_name: str,
    evaluation_scope: str,
    hyperparameters: Mapping[str, Any],
    fold_results: Sequence[Mapping[str, Any]],
    heldout_metrics: Mapping[str, Any] | None = None,
    baseline_comparisons: Mapping[str, Any] | None = None,
    leakage_audit: Mapping[str, Any] | None = None,
    warnings: Sequence[str] = (),
    seed: int = 42,
) -> dict[str, Any]:
    """Assemble JSON-serializable report separating internal CV vs external holdout."""
    return {
        "indication": indication,
        "endpoint_name": endpoint_name,
        "evaluation_scope": evaluation_scope,
        "hyperparameters": dict(hyperparameters),
        "internal_connected_component_cv": {
            "per_fold": list(fold_results),
            "summary": summarize_fold_metrics(fold_results, seed=seed),
        },
        "external_heldout_evaluation": dict(heldout_metrics) if heldout_metrics is not None else None,
        "baseline_comparisons": dict(baseline_comparisons or {}),
        "leakage_audit": dict(leakage_audit or {}),
        "warnings": list(warnings),
    }


def render_evaluation_markdown(report: Mapping[str, Any]) -> str:
    """Render a compact Markdown report with per-fold table and aggregate CIs."""
    lines: list[str] = [
        f"# Pairwise Evaluation Report — {report.get('indication', 'UNKNOWN')}",
        "",
        f"- **Endpoint:** `{report.get('endpoint_name', 'UNSPECIFIED')}`",
        f"- **Scope:** `{report.get('evaluation_scope', 'UNSPECIFIED')}`",
        "",
        "## Internal Connected-Component Cross-Validation (Per-Fold)",
        "",
        "| Fold | Train Rows | Test Rows | Train Comps | Test Comps | Concordance | ROC-AUC | Brier | Log-Loss | Null Prior Conc. |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    cv = report.get("internal_connected_component_cv") or {}
    for fold in cv.get("per_fold") or ():
        null_conc = (fold.get("null_prior_baseline") or {}).get("concordance")
        lines.append(
            f"| {fold.get('fold')} | {fold.get('n_train_rows')} | {fold.get('n_test_rows')} | "
            f"{fold.get('n_train_components')} | {fold.get('n_test_components')} | "
            f"{_fmt_float(fold.get('concordance'))} | {_fmt_float(fold.get('auc'))} | "
            f"{_fmt_float(fold.get('brier_score'))} | {_fmt_float(fold.get('log_loss'))} | "
            f"{_fmt_float(null_conc)} |"
        )

    lines.extend(["", "## Aggregate CV Summary (Bootstrap 95% CI)", ""])
    summary = (cv.get("summary") or {}).get("metrics") or {}
    for metric_name, stats in summary.items():
        lines.append(
            f"- **{metric_name}:** mean `{_fmt_float(stats.get('mean'))}`, "
            f"std `{_fmt_float(stats.get('std'))}`, "
            f"95% CI `[{_fmt_float(stats.get('ci_low'))}, {_fmt_float(stats.get('ci_high'))}]`"
        )

    heldout = report.get("external_heldout_evaluation")
    if heldout:
        lines.extend(["", "## Held-Out Evaluation Partition", ""])
        for key in ("n_rows", "concordance", "auc", "brier_score", "log_loss", "accuracy"):
            if key in heldout:
                lines.append(f"- **{key}:** `{_fmt_float(heldout[key]) if key != 'n_rows' else heldout[key]}`")
        sym = heldout.get("symmetry") or {}
        if sym:
            lines.append(
                f"- **Orientation symmetry error (mean / max):** "
                f"`{_fmt_float(sym.get('mean_symmetry_error'))}` / `{_fmt_float(sym.get('max_symmetry_error'))}`"
            )
    return "\n".join(lines) + "\n"
