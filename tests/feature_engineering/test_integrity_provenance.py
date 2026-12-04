"""Focused tests for missing safety references and pathway provenance."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest

from feature_engineering.biological_features.pathway import (
    load_gmt,
    pathway_features,
    pathway_resource_provenance,
)
from feature_engineering.biological_features.safety import calculate_safety_score
from feature_engineering.feature_builder import build_features
from feature_engineering.provenance import (
    population_annotation_status,
    resolve_normal_masks,
    validate_normal_reference_configuration,
)


def test_missing_safety_reference_remains_unavailable_and_nan():
    result = calculate_safety_score(1.0, float("nan"), 2.0, float("nan"))
    assert result.status == "unavailable"
    assert math.isnan(result.value)

    built = build_features("A", "B", np.array([1.0, 2.0]), np.array([2.0, 1.0]))
    assert built["safety_status"] == "unavailable"
    assert math.isnan(built["features"]["safety_score"])


def test_safety_reference_requires_explicit_disjoint_tissue_selectors():
    config = validate_normal_reference_configuration(
        "NormalvsTumor:N", "NormalvsTumor:T", "adjacent_tissue", "GSE156625 metadata"
    )
    tumor, normal, resolved = resolve_normal_masks(
        {"NormalvsTumor": np.array(["T", "N", "T", "other"])}, config
    )
    assert tumor.tolist() == [True, False, True, False]
    assert normal.tolist() == [False, True, False, False]
    assert resolved["status"] == "calculated"
    assert resolved["tumor_cells"] == 2
    assert resolved["normal_cells"] == 1

    with pytest.raises(ValueError, match="PBL/peripheral blood"):
        validate_normal_reference_configuration(
            "sample:PBL", "sample:Tumor", "adjacent_tissue", "sample annotations"
        )
    with pytest.raises(ValueError, match="requires --normal-obs"):
        validate_normal_reference_configuration(
            "NormalvsTumor:N", None, "adjacent_tissue", "metadata"
        )
    with pytest.raises(ValueError, match="matched no cells"):
        resolve_normal_masks(
            {"NormalvsTumor": np.array(["T", "T"])},
            validate_normal_reference_configuration(
                "NormalvsTumor:N", "NormalvsTumor:T", "matched_tissue", "metadata"
            ),
        )


def test_invalid_safety_means_remain_invalid_not_unavailable_or_zero():
    assert calculate_safety_score(1, "bad", 2, 1).status == "invalid"
    assert calculate_safety_score(float("inf"), 0, 2, 1).status == "invalid"
    assert calculate_safety_score(1e308, -1e308, 1e308, -1e308).status == "invalid"


def test_cluster_ids_and_unverified_hnscc_populations_require_review():
    assert population_annotation_status("HCC", "louvain", "mapping.csv")["status"] == "review_required"
    hnscc = population_annotation_status("HNSCC", "sample")
    assert hnscc["status"] == "review_required"
    assert "no verified" in hnscc["reason"]


def test_pathway_source_absence_is_distinct_from_zero_overlap(tmp_path):
    absent = pathway_resource_provenance(None, None)
    assert absent["status"] == "unavailable"
    assert "fallback placeholders" in absent["reason"]

    resource = tmp_path / "known.gmt"
    resource.write_text("PATHWAY_A\tdescription\tGENE_A\tGENE_B\n", encoding="utf-8")
    provenance = pathway_resource_provenance(
        str(resource), {"PATHWAY_A": {"GENE_A", "GENE_B"}}
    )
    assert provenance["status"] == "loaded"
    assert provenance["pathway_count"] == 1
    assert len(provenance["sha256"]) == 64
    assert pathway_features("GENE_A", "GENE_B", {"PATHWAY_A": {"GENE_A", "GENE_B"}})["pathway_shared_count"] == 1.0
    assert pathway_features("GENE_A", "GENE_C", {"PATHWAY_A": {"GENE_A", "GENE_B"}})["pathway_shared_count"] == 0.0


def test_current_pathway_resource_is_kegg_gmt_and_no_go_resource_is_configured():
    project_root = Path(__file__).resolve().parents[2]
    kegg_path = project_root / "data" / "pathways" / "kegg_hsa_universe.gmt"
    kegg = load_gmt(str(kegg_path))
    metadata = pathway_resource_provenance(str(kegg_path), kegg)
    assert metadata["status"] == "loaded"
    assert metadata["resource_id"] == "kegg_hsa_universe.gmt"
    assert metadata["pathway_count"] > 0
    assert not list(kegg_path.parent.glob("*go*.gmt"))

    with pytest.raises(FileNotFoundError):
        pathway_resource_provenance(str(kegg_path.parent / "go_human.gmt"), {})

