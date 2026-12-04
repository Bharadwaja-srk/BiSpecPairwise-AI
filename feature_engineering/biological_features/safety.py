"""Safety score (Zhang et al. 2024, verbatim).

d = expr_tumor - expr_normal (per target)
score_safe = dx * dy / (dx + dy)   (harmonic-mean form; higher = safer)

Assumptions: inputs are mean expressions (same units/scale) for tumor and
adjacent normal. Negative d (higher normal expression) lowers safety.
dx + dy == 0 -> returns 0.0 (documented edge case).
"""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class SafetyScoreResult:
    value: float
    status: str
    reason: str | None = None


def calculate_safety_score(
    expr_tumor_1: float | None,
    expr_normal_1: float | None,
    expr_tumor_2: float | None,
    expr_normal_2: float | None,
    *,
    reference_status: str = "available",
) -> SafetyScoreResult:
    """Calculate safety only from finite, explicitly available reference means."""
    if reference_status == "unavailable":
        return SafetyScoreResult(float("nan"), "unavailable", "normal reference was not supplied")
    if reference_status == "unsupported":
        return SafetyScoreResult(float("nan"), "unsupported", "normal reference is not an appropriate tissue reference")
    if reference_status != "available":
        return SafetyScoreResult(float("nan"), "invalid", f"unsupported reference status: {reference_status}")

    values = (expr_tumor_1, expr_normal_1, expr_tumor_2, expr_normal_2)
    if any(value is None for value in values):
        return SafetyScoreResult(float("nan"), "unavailable", "one or more tumor/normal means are missing")
    if any(isinstance(value, bool) for value in values):
        return SafetyScoreResult(float("nan"), "invalid", "tumor/normal means must be numeric, not boolean")
    try:
        numeric = tuple(float(value) for value in values)
    except (TypeError, ValueError, OverflowError):
        return SafetyScoreResult(float("nan"), "invalid", "tumor/normal means contain a nonnumeric value")
    if any(math.isnan(value) for value in numeric):
        return SafetyScoreResult(float("nan"), "unavailable", "one or more tumor/normal means are missing")
    if any(not math.isfinite(value) for value in numeric):
        return SafetyScoreResult(float("nan"), "invalid", "tumor/normal means must be finite")

    dx = tumor_normal_diff(numeric[0], numeric[1])
    dy = tumor_normal_diff(numeric[2], numeric[3])
    denominator = dx + dy
    score = 0.0 if denominator == 0 else float(dx * dy / denominator)
    if not math.isfinite(score):
        return SafetyScoreResult(float("nan"), "invalid", "calculated safety score is not finite")
    return SafetyScoreResult(score, "calculated")


def tumor_normal_diff(expr_tumor: float, expr_normal: float) -> float:
    return float(expr_tumor) - float(expr_normal)


def safety_score(
    expr_tumor_1: float,
    expr_normal_1: float,
    expr_tumor_2: float,
    expr_normal_2: float,
) -> float:
    result = calculate_safety_score(
        expr_tumor_1, expr_normal_1, expr_tumor_2, expr_normal_2
    )
    if result.status == "invalid":
        raise ValueError(result.reason or "invalid safety-score inputs")
    if result.status == "unsupported":
        raise ValueError(result.reason or "unsupported normal reference")
    return result.value
