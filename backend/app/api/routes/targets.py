"""Read-only target candidate routes backed by the explicitly unapproved draft registry."""

from __future__ import annotations

import csv
from pathlib import Path

from fastapi import APIRouter, HTTPException

router = APIRouter()
PROJECT_ROOT = Path(__file__).resolve().parents[4]
CANDIDATE_TARGETS_PATH = PROJECT_ROOT / "docs" / "target_universe" / "target_universe_draft_v3.csv"


def _read_candidate_symbols(path: Path) -> list[str]:
    """Read symbols from the documented draft universe without implying approval."""
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or "gene_symbol" not in reader.fieldnames:
            raise ValueError("Candidate target source is missing the gene_symbol column.")
        symbols: list[str] = []
        seen: set[str] = set()
        for row in reader:
            symbol = str(row.get("gene_symbol") or "").strip().upper()
            if symbol and symbol not in seen:
                symbols.append(symbol)
                seen.add(symbol)
    if not symbols:
        raise ValueError("Candidate target source contains no gene symbols.")
    return symbols


@router.get("/target-candidates")
def list_target_candidates():
    """Return documented draft candidates, explicitly marked as unapproved."""
    try:
        symbols = _read_candidate_symbols(CANDIDATE_TARGETS_PATH)
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail={"code": "candidate_registry_unavailable", "message": "The documented draft target catalogue is not installed."},
        ) from exc
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        raise HTTPException(
            status_code=503,
            detail={"code": "candidate_registry_invalid", "message": "The documented draft target catalogue could not be validated."},
        ) from exc
    return {
        "source": "docs/target_universe/target_universe_draft_v3.csv",
        "universe_version": "draft_v3",
        "approval_status": "pending_scientific_approval",
        "scientifically_approved": False,
        "gene_coverage_verified": False,
        "items": [{"gene_symbol": symbol, "status": "proposed_unapproved"} for symbol in symbols],
    }


@router.get("/targets")
def list_targets():
    """Compatibility endpoint with explicit draft and approval metadata."""
    catalogue = list_target_candidates()
    return {**catalogue, "total": len(catalogue["items"])}


@router.get("/targets/{symbol}")
def get_target(symbol: str):
    sym = symbol.strip().upper()
    catalogue = list_target_candidates()
    candidate = next((item for item in catalogue["items"] if item["gene_symbol"] == sym), None)
    if candidate is None:
        raise HTTPException(status_code=404, detail=f"Candidate target '{sym}' is not in the documented draft registry.")
    return {
        **candidate,
        "source": catalogue["source"],
        "approval_status": catalogue["approval_status"],
        "scientifically_approved": False,
        "gene_coverage_verified": False,
    }
