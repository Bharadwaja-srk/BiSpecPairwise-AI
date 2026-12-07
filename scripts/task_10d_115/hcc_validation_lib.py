"""Shared constants and pure verification helpers for Task 10D.115 HCC validation."""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import numpy as np

PANELS: dict[str, list[str]] = {
    "Hepatocyte": ["ALB", "FABP1", "TTR", "ASGR1", "APOB", "CYP3A4"],
    "Cholangiocyte_epithelial": ["EPCAM", "KRT7", "KRT19", "KRT8", "SOX9"],
    "Endothelial": ["CLEC4G", "FCN3", "PECAM1", "VWF", "CLEC14A", "PLVAP"],
    "Fibroblast_HSC": ["DCN", "COL1A1", "COL3A1", "ACTA2", "RBP1", "THY1"],
    "Myeloid": ["C1QA", "C1QB", "LYZ", "S100A8", "S100A9", "TYROBP", "CD68", "MARCO"],
    "T_cell": ["CD3D", "CD3E", "TRAC", "IL7R", "CD8A"],
    "NK": ["NKG7", "GNLY", "NCAM1", "NCR1", "KLRF1"],
    "B_plasma": ["MS4A1", "CD79A", "MZB1", "IGKC", "CD79B"],
    "Treg": ["FOXP3", "IL2RA", "CTLA4", "TIGIT"],
    "Mast": ["KIT", "TPSAB1", "CPA3", "MS4A2"],
}

EXPECTED_GSE149614_LABEL: dict[str, str] = {
    "Hepatocyte": "Hepatocyte",
    "Endothelial": "Endothelial",
    "Fibroblast_HSC": "Fibroblast",
    "Myeloid": "Myeloid",
    "T_cell": "T/NK",
    "NK": "T/NK",
    "B_plasma": "B",
    "Treg": "T/NK",
}

CANDIDATE_PANEL_BY_CLUSTER: dict[int, str] = {
    0: "T_cell",
    1: "Treg",
    2: "T_cell",
    3: "Mast",
    4: "NK",
    5: "T_cell",
    6: "NK",
    7: "Myeloid",
    8: "T_cell",
    9: "T_cell",
    10: "T_cell",
    11: "T_cell",
    12: "B_plasma",
    13: "Endothelial",
    14: "Endothelial",
    15: "Fibroblast_HSC",
    16: "Cholangiocyte_epithelial",
    17: "Hepatocyte",
    18: "Hepatocyte",
    19: "Hepatocyte",
    20: "Hepatocyte",
}

SOURCE_CONFLICT_CLUSTERS: frozenset[int] = frozenset({8, 10, 11})
POOLED_LYMPHOID_PANELS: frozenset[str] = frozenset({"T_cell", "NK"})
UNMAPPED_EXTERNAL_PANELS: frozenset[str] = frozenset({"Treg", "Mast", "Cholangiocyte_epithelial"})


def ordered_panel_genes() -> list[str]:
    """Return unique ordered symbols across all 10 broad-lineage panels (54 symbols)."""
    return list(dict.fromkeys(gene for genes in PANELS.values() for gene in genes))


def sha256_file(path: Path) -> str:
    """Compute hex SHA-256 checksum via 4 MiB streaming reads."""
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(4 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_mean(arr: np.ndarray) -> float:
    """Return arithmetic mean as Python float, or NaN when empty."""
    return float(np.mean(arr)) if arr.size else float("nan")


def panel_detection_metrics(
    detected: np.ndarray,
    lognorm: np.ndarray | None,
    group_mask: np.ndarray,
    other_mask: np.ndarray,
) -> dict[str, float]:
    """Compute detection rate, >=2 co-detection rate, and optional mean log1p(CP10k)."""
    exp_det = safe_mean(detected[:, group_mask])
    oth_det = safe_mean(detected[:, other_mask])
    co_exp = safe_mean(detected[:, group_mask].sum(axis=0) >= 2)
    co_oth = safe_mean(detected[:, other_mask].sum(axis=0) >= 2)
    out: dict[str, float] = {
        "expected_detection_pct": round(exp_det * 100.0, 4),
        "other_detection_pct": round(oth_det * 100.0, 4),
        "relative_ratio": round(exp_det / oth_det, 6) if oth_det > 0 else float("inf"),
        "coexpress2_expected_pct": round(co_exp * 100.0, 4),
        "coexpress2_other_pct": round(co_oth * 100.0, 4),
        "coexpress2_diff_pp": round((co_exp - co_oth) * 100.0, 4),
    }
    if lognorm is not None:
        out["expected_lognorm_mean"] = round(safe_mean(lognorm[:, group_mask]), 6)
        out["other_lognorm_mean"] = round(safe_mean(lognorm[:, other_mask]), 6)
    return out


def classify_cluster_v1_1(
    cluster_id: int,
    candidate_panel: str,
    local_marker_pass: bool,
    coexpression_pass: bool,
    patient_pass: bool,
    external_pass: bool,
    panel_detection_pct: dict[str, float],
) -> tuple[str, bool]:
    """Apply frozen Task 10D.73 v1.1 operational classification rules.

    Returns (classification, conflicting_signal_flag).
    """
    if candidate_panel in UNMAPPED_EXTERNAL_PANELS:
        return "Not assessable", False

    comp = sorted(
        [(pct, pname) for pname, pct in panel_detection_pct.items() if pname != candidate_panel],
        reverse=True,
    )
    top_comp_panel = comp[0][1] if comp else None
    top_comp_pct = comp[0][0] if comp else 0.0
    cand_pct = panel_detection_pct[candidate_panel]
    lymphoid_conflict = (
        candidate_panel in POOLED_LYMPHOID_PANELS
        and top_comp_panel in POOLED_LYMPHOID_PANELS
        and abs(cand_pct - top_comp_pct) < 20.0
    )
    conflicting = bool(lymphoid_conflict or (cluster_id in SOURCE_CONFLICT_CLUSTERS))
    if conflicting:
        return "Ambiguous", True
    if local_marker_pass and coexpression_pass and patient_pass and external_pass:
        return "Supported", False
    return "Partially supported", False
