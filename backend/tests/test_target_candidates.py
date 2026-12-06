from __future__ import annotations

import csv
import sys
from pathlib import Path

import pytest
from fastapi import HTTPException

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.api.routes import targets  # noqa: E402


def _write_catalogue(path: Path, symbols: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["gene_symbol", "inclusion_status"])
        writer.writeheader()
        for symbol in symbols:
            writer.writerow({"gene_symbol": symbol, "inclusion_status": "eligible"})


def test_candidate_endpoint_labels_draft_symbols_unapproved(monkeypatch, tmp_path):
    catalogue = tmp_path / "target_universe_draft_v3.csv"
    _write_catalogue(catalogue, ["CD274", "CTLA4", "CD274"])
    monkeypatch.setattr(targets, "CANDIDATE_TARGETS_PATH", catalogue)

    result = targets.list_target_candidates()

    assert result["scientifically_approved"] is False
    assert result["approval_status"] == "pending_scientific_approval"
    assert result["gene_coverage_verified"] is False
    assert [item["gene_symbol"] for item in result["items"]] == ["CD274", "CTLA4"]
    assert all(item["status"] == "proposed_unapproved" for item in result["items"])
    assert "draft_v3" in result["source"]


def test_candidate_endpoint_does_not_fall_back_when_source_is_missing(monkeypatch, tmp_path):
    monkeypatch.setattr(targets, "CANDIDATE_TARGETS_PATH", tmp_path / "missing.csv")

    with pytest.raises(HTTPException) as error:
        targets.list_target_candidates()

    assert error.value.status_code == 503
    assert error.value.detail["code"] == "candidate_registry_unavailable"


def test_candidate_source_requires_gene_symbol_column(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("gene,name\nCD274,PD-L1\n", encoding="utf-8")

    with pytest.raises(ValueError, match="gene_symbol"):
        targets._read_candidate_symbols(path)


def test_target_candidate_route_is_registered_in_the_backend_api():
    from app.main import app

    assert "/api/target-candidates" in app.openapi()["paths"]


def test_legacy_target_list_uses_the_same_unapproved_draft_source(monkeypatch, tmp_path):
    catalogue_path = tmp_path / "target_universe_draft_v3.csv"
    _write_catalogue(catalogue_path, ["CD274", "CTLA4"])
    monkeypatch.setattr(targets, "CANDIDATE_TARGETS_PATH", catalogue_path)

    response = targets.list_targets()

    assert response["total"] == 2
    assert response["scientifically_approved"] is False
    assert response["gene_coverage_verified"] is False
    assert response["source"].endswith("target_universe_draft_v3.csv")
    assert all(item["status"] == "proposed_unapproved" for item in response["items"])


def test_target_detail_does_not_return_unlisted_dev_placeholders(monkeypatch, tmp_path):
    catalogue_path = tmp_path / "target_universe_draft_v3.csv"
    _write_catalogue(catalogue_path, ["CD274"])
    monkeypatch.setattr(targets, "CANDIDATE_TARGETS_PATH", catalogue_path)

    result = targets.get_target("CD274")
    assert result["gene_symbol"] == "CD274"
    assert result["scientifically_approved"] is False
    with pytest.raises(HTTPException) as error:
        targets.get_target("MUC1")
    assert error.value.status_code == 404