"""Metrics: ROC-AUC (primary), accuracy/precision/recall/F1, confusion matrix,
ranking (NDCG, MRR). All computed — never hardcoded."""
from __future__ import annotations

import numpy as np


def roc_auc_safe(y_true, y_score) -> float:
    from sklearn.metrics import roc_auc_score

    y_true = np.asarray(y_true).ravel()
    try:
        if len(np.unique(y_true)) < 2:
            return float("nan")
        return float(roc_auc_score(y_true, np.asarray(y_score).ravel()))
    except Exception:
        return float("nan")


def classification_report_dict(y_true, y_pred) -> dict:
    from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                                 precision_score, recall_score)

    y_true = np.asarray(y_true).ravel()
    y_pred = np.asarray(y_pred).ravel()
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist(),
    }


def dcg(relevances: list[float], k: int | None = None) -> float:
    rel = np.asarray(relevances[:k] if k else relevances, dtype=float)
    return float(np.sum((2 ** rel - 1) / np.log2(np.arange(2, len(rel) + 2))))


def ndcg(ranked_relevance: list[float], k: int | None = None) -> float:
    ideal = sorted(ranked_relevance, reverse=True)
    denom = dcg(ideal, k)
    return dcg(ranked_relevance, k) / denom if denom else 0.0


def mrr(first_relevant_ranks: list[int]) -> float:
    rr = [1.0 / r for r in first_relevant_ranks if r and r > 0]
    return float(np.mean(rr)) if rr else 0.0


def brier_score_safe(y_true, y_score) -> float:
    y = np.asarray(y_true, dtype=float).ravel()
    p = np.asarray(y_score, dtype=float).ravel()
    if y.size == 0 or y.size != p.size or not (np.isfinite(y).all() and np.isfinite(p).all()):
        return float("nan")
    p_clip = np.clip(p, 0.0, 1.0)
    return float(np.mean((p_clip - y) ** 2))


def log_loss_safe(y_true, y_score, eps: float = 1e-15) -> float:
    y = np.asarray(y_true, dtype=float).ravel()
    p = np.asarray(y_score, dtype=float).ravel()
    if y.size == 0 or y.size != p.size or not (np.isfinite(y).all() and np.isfinite(p).all()):
        return float("nan")
    if len(np.unique(y)) < 2:
        # Compute pointwise binary cross-entropy safely if single-class rather than sklearn ValueError.
        p_clip = np.clip(p, eps, 1.0 - eps)
        return float(-np.mean(y * np.log(p_clip) + (1.0 - y) * np.log(1.0 - p_clip)))
    from sklearn.metrics import log_loss

    p_clip = np.clip(p, eps, 1.0 - eps)
    return float(log_loss(y, p_clip, labels=[0, 1]))


def null_prior_baseline_probs(y_train, n_test: int) -> np.ndarray:
    """Deterministic training-fold class-1 prior baseline probability array."""
    y = np.asarray(y_train, dtype=float).ravel()
    if y.size == 0:
        raise ValueError("cannot compute prior baseline from empty y_train")
    prior = float(np.mean(y))
    return np.full(int(n_test), prior, dtype=float)


def pairwise_concordance(
    y_true,
    y_score,
    *,
    comparison_ids: list[str] | tuple[str, ...] | None = None,
) -> float:
    """Compute pairwise concordance (C-index fraction) on held-out comparisons.

    When mirrored `comparison_ids` are supplied (two rows per comparison with
    reversed signs and flipped labels), aggregates per comparison cleanly using
    the primary row's direction vs averaged symmetric preference score.
    """
    y = np.asarray(y_true, dtype=float).ravel()
    p = np.asarray(y_score, dtype=float).ravel()
    if y.size == 0 or y.size != p.size:
        return float("nan")

    if comparison_ids is None:
        scores = np.where((p > 0.5) & (y == 1) | (p < 0.5) & (y == 0), 1.0, np.where(p == 0.5, 0.5, 0.0))
        return float(np.mean(scores))

    if len(comparison_ids) != len(y):
        raise ValueError("comparison_ids length must match y_true")

    grouped: dict[str, list[tuple[float, float]]] = {}
    for cid, yi, pi in zip(comparison_ids, y.tolist(), p.tolist()):
        grouped.setdefault(str(cid), []).append((yi, pi))

    per_comp: list[float] = []
    for rows in grouped.values():
        y0, p0 = rows[0]
        if len(rows) >= 2 and rows[1][0] == 1.0 - y0:
            sym_p = 0.5 * (p0 + (1.0 - rows[1][1]))
        else:
            sym_p = p0
        if sym_p == 0.5:
            per_comp.append(0.5)
        elif (sym_p > 0.5 and y0 == 1.0) or (sym_p < 0.5 and y0 == 0.0):
            per_comp.append(1.0)
        else:
            per_comp.append(0.0)
    return float(np.mean(per_comp)) if per_comp else float("nan")


def orientation_symmetry_error(
    comparison_ids,
    orientations,
    y_score,
) -> dict[str, float | int]:
    """Measure |P(A>B) - (1 - P(B>A))| across mirrored comparison orientations."""
    probs = np.asarray(y_score, dtype=float).ravel()
    if not (len(comparison_ids) == len(orientations) == len(probs)):
        raise ValueError("comparison_ids, orientations, and y_score must share length")

    by_cid: dict[str, dict[str, float]] = {}
    for cid, orient, prob in zip(comparison_ids, orientations, probs.tolist()):
        by_cid.setdefault(str(cid), {})[str(orient)] = float(prob)

    errors = [
        abs(parts["pair1_minus_pair2"] - (1.0 - parts["pair2_minus_pair1"]))
        for parts in by_cid.values()
        if "pair1_minus_pair2" in parts and "pair2_minus_pair1" in parts
    ]
    if not errors:
        return {
            "n_mirrored_pairs": 0,
            "mean_symmetry_error": float("nan"),
            "max_symmetry_error": float("nan"),
        }
    return {
        "n_mirrored_pairs": len(errors),
        "mean_symmetry_error": float(np.mean(errors)),
        "max_symmetry_error": float(np.max(errors)),
    }


def transitivity_violation_rate(
    comparisons_with_probs: list[tuple[str, str, float]],
) -> dict[str, float | int]:
    """Count cyclic 3-node preference triples (A > B > C > A) in predicted ordering."""
    wins: dict[tuple[str, str], float] = {}
    nodes: set[str] = set()
    for left, right, prob in comparisons_with_probs:
        l_str, r_str = str(left), str(right)
        if l_str == r_str or prob == 0.5:
            continue
        nodes.update((l_str, r_str))
        if prob > 0.5:
            wins[(l_str, r_str)] = float(prob)
        else:
            wins[(r_str, l_str)] = float(1.0 - prob)

    ordered = sorted(nodes)
    triples = 0
    cycles = 0
    n = len(ordered)
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                a, b, c = ordered[i], ordered[j], ordered[k]
                ab = (a, b) in wins or (b, a) in wins
                bc = (b, c) in wins or (c, b) in wins
                ac = (a, c) in wins or (c, a) in wins
                if not (ab and bc and ac):
                    continue
                triples += 1
                cycle_forward = (a, b) in wins and (b, c) in wins and (c, a) in wins
                cycle_backward = (a, c) in wins and (c, b) in wins and (b, a) in wins
                if cycle_forward or cycle_backward:
                    cycles += 1
    return {
        "triples_evaluated": triples,
        "cyclic_violations": cycles,
        "violation_rate": float(cycles / triples) if triples else float("nan"),
    }


def arm_confounding_sensitivity(
    y_true,
    y_score,
    left_pairs,
    right_pairs,
    *,
    dominance_threshold: float = 0.35,
    comparison_ids=None,
) -> dict:
    """Evaluate concordance/AUC sensitivity after dropping dominant hub targets."""
    y = np.asarray(y_true, dtype=float).ravel()
    p = np.asarray(y_score, dtype=float).ravel()
    if not (len(y) == len(p) == len(left_pairs) == len(right_pairs)):
        raise ValueError("y_true, y_score, left_pairs, and right_pairs must align")
    if len(y) == 0:
        return {"dominant_targets": [], "per_hub": {}}

    gene_counts: dict[str, int] = {}
    row_genes: list[set[str]] = []
    for lp, rp in zip(left_pairs, right_pairs):
        genes = set(str(lp).split("__")) | set(str(rp).split("__"))
        genes.discard("")
        row_genes.append(genes)
        for gene in genes:
            gene_counts[gene] = gene_counts.get(gene, 0) + 1

    dominant = sorted(
        gene
        for gene, count in gene_counts.items()
        if (count / len(y)) >= dominance_threshold
    )
    per_hub: dict[str, dict] = {}
    for gene in dominant:
        keep = [i for i, genes in enumerate(row_genes) if gene not in genes]
        if not keep:
            per_hub[gene] = {
                "fraction_rows": float(gene_counts[gene] / len(y)),
                "remaining_rows": 0,
                "auc_excluding_hub": float("nan"),
                "concordance_excluding_hub": float("nan"),
            }
            continue
        sub_cids = [comparison_ids[i] for i in keep] if comparison_ids is not None else None
        per_hub[gene] = {
            "fraction_rows": float(gene_counts[gene] / len(y)),
            "remaining_rows": len(keep),
            "auc_excluding_hub": roc_auc_safe(y[keep], p[keep]),
            "concordance_excluding_hub": pairwise_concordance(y[keep], p[keep], comparison_ids=sub_cids),
        }
    return {"dominant_targets": dominant, "per_hub": per_hub}


def bootstrap_confidence_interval(
    values,
    *,
    confidence: float = 0.95,
    n_bootstrap: int = 1000,
    seed: int = 42,
) -> dict[str, float | int]:
    """Deterministic nonparametric percentile CI across finite fold/group estimates."""
    arr = np.asarray(values, dtype=float).ravel()
    finite = arr[np.isfinite(arr)]
    n = int(finite.size)
    if n == 0:
        return {
            "n_finite": 0,
            "mean": float("nan"),
            "std": float("nan"),
            "ci_low": float("nan"),
            "ci_high": float("nan"),
            "confidence": confidence,
        }
    mean = float(np.mean(finite))
    std = float(np.std(finite))
    if n < 2:
        return {
            "n_finite": n,
            "mean": mean,
            "std": std,
            "ci_low": float("nan"),
            "ci_high": float("nan"),
            "confidence": confidence,
        }
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_bootstrap, n))
    boot_means = np.mean(finite[idx], axis=1)
    alpha = (1.0 - confidence) / 2.0
    low, high = np.quantile(boot_means, [alpha, 1.0 - alpha])
    return {
        "n_finite": n,
        "mean": mean,
        "std": std,
        "ci_low": float(low),
        "ci_high": float(high),
        "confidence": confidence,
    }
