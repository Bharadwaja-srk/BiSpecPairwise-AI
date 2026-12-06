"""Tests for persisted clustering validation, alignment, and readiness mapping."""

from __future__ import annotations

import gzip
import hashlib
import json
import os
import sys
from pathlib import Path

import pytest
from fastapi import HTTPException

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.api.routes.datasets import dataset_clustering  # noqa: E402
from app.services import clustering_results  # noqa: E402
from app.services.dataset_metadata import (  # noqa: E402
    _clustering_stage_details,
    _processing_stages,
)

ROOT = Path(__file__).resolve().parents[2]
HEADER = "cell_id,cluster,sample_id"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _assignment_hash(rows: list[tuple[str, str, str]]) -> str:
    digest = hashlib.sha256()
    for cell_id, cluster, sample_id in rows:
        digest.update(f"{cell_id}\t{cluster}\t{sample_id}\n".encode("utf-8"))
    return digest.hexdigest()


def _write_gzip_csv(path: Path, rows: list[tuple[str, str, str]], *, mtime: int = 0) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = HEADER + "\n" + "\n".join(",".join(row) for row in rows) + "\n"
    with path.open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=mtime, compresslevel=9) as handle:
            handle.write(text.encode("utf-8"))


def _cluster_summary(rows: list[tuple[str, str, str]]) -> tuple[dict[str, int], dict[str, int | float | None]]:
    sizes: dict[str, int] = {}
    for _, cluster, _ in rows:
        sizes[cluster] = sizes.get(cluster, 0) + 1
    ordered = sorted(sizes.values())
    return sizes, {
        "min": ordered[0],
        "median": float(ordered[len(ordered) // 2]),
        "max": ordered[-1],
        "clusters_lt_10_cells": sum(1 for value in ordered if value < 10),
        "singleton_clusters": sum(1 for value in ordered if value == 1),
    }


def _report_payload(
    root: Path,
    rows: list[tuple[str, str, str]],
    *,
    status: str = "validated_computational",
    metrics: dict[str, float] | None = None,
    reuse: bool = True,
) -> dict:
    input_relative = "data/processed/input.h5ad"
    input_path = root / input_relative
    labels_relative = clustering_results.labels_relative_path("HCC")
    labels_path = root / labels_relative
    sizes, size_summary = _cluster_summary(rows)
    default_metrics = {
        "determinism_ari": 1.0,
        "seed_stability_ari": 0.8,
        "alternate_backend_stability_ari": 0.75,
        "existing_label_subsample_stability_ari": 0.5,
        "silhouette_score": 0.2,
        "modularity": 0.8,
        "neighbor_label_agreement": 0.95,
        "cluster_sample_ami": 0.3,
        "n_clusters": len(sizes),
        "n_cells": len(rows),
    }
    if metrics:
        default_metrics.update(metrics)
    return {
        "schema_version": clustering_results.SCHEMA_VERSION,
        "generator": clustering_results.GENERATOR,
        "created_utc": "2026-12-06T00:00:00+00:00",
        "indication": "HCC",
        "dataset_accession": "GSE-TEST",
        "input_artifact": input_relative,
        "input_sha256": _sha256(input_path),
        "input_size_bytes": input_path.stat().st_size,
        "input_shape": [len(rows), 2],
        "canonical_checkpoint": input_relative,
        "canonical_checkpoint_sha256": _sha256(input_path),
        "representation": {"key": "X_pca", "n_components": 50, "variance_ratio_sum": 0.4},
        "population_note": "Synthetic test population.",
        "reuse": reuse,
        "existing_cluster_column": "leiden" if reuse else None,
        "existing_parameters": {"resolution": 0.5} if reuse else None,
        "graph": {"method": "scanpy.pp.neighbors", "n_neighbors": 15, "metric": "euclidean", "n_edges": 20},
        "algorithm": {
            "name": "leiden", "flavor": "igraph", "resolution": 0.5,
            "random_state": 0, "n_iterations": 2, "directed": False, "use_weights": True,
        },
        "parameters": {"n_neighbors": 15, "resolution": 0.5, "random_state": 0, "representation": "X_pca"},
        "software": {"python": "3.14", "scanpy": "1.11.5", "igraph": "1.0.0"},
        "observation_alignment": {
            "input_n_obs": len(rows),
            "output_n_obs": len(rows),
            "unique_input_obs_names": True,
            "obs_names_sha256": "a" * 64,
            "missing_labels": 0,
            "label_set_count": len(sizes),
            "all_cells_labeled": True,
            "sample_id_count": len({sample for _, _, sample in rows}),
        },
        "clusters": {"count": len(sizes), "sizes": sizes, "size_summary": size_summary},
        "validation": {
            "status": status,
            "checks": {"input_hash_valid": True, "graph_present": True, "output_hash_valid": True},
            "metrics": default_metrics,
            "thresholds": {
                "min_determinism_ari": 0.99,
                "min_stability_ari": 0.60,
                "silhouette_sample_size": 5000,
                "subsample_validation_size": 20000,
            },
            "failures": [],
            "note": "Computational validation only.",
        },
        "biological_interpretation": {
            "status": "not_independently_validated",
            "cell_type_labels_provided": False,
            "note": "No independent biological validation was performed.",
        },
        "output_artifact": labels_relative,
        "output_sha256": _sha256(labels_path),
        "assignment_sha256": _assignment_hash(rows),
        "output_size_bytes": labels_path.stat().st_size,
        "limitations": ["Clusters are exploratory computational groupings."],
    }


def _write_fixture(
    tmp_path: Path,
    rows: list[tuple[str, str, str]] | None = None,
    *,
    status: str = "validated_computational",
) -> dict:
    import anndata as ad
    import numpy as np

    rows = rows or [
        ("cell-a", "0", "sample-1"),
        ("cell-b", "0", "sample-1"),
        ("cell-c", "1", "sample-2"),
        ("cell-d", "1", "sample-2"),
    ]
    input_relative = "data/processed/input.h5ad"
    input_path = tmp_path / input_relative
    input_path.parent.mkdir(parents=True, exist_ok=True)
    adata = ad.AnnData(X=np.zeros((len(rows), 2), dtype=np.float32))
    adata.obs_names = [row[0] for row in rows]
    adata.obs["sample_id"] = [row[2] for row in rows]
    adata.write_h5ad(input_path)

    labels_path = tmp_path / clustering_results.labels_relative_path("HCC")
    _write_gzip_csv(labels_path, rows)
    report = _report_payload(tmp_path, rows, status=status)
    report_path = tmp_path / clustering_results.report_relative_path("HCC")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    clustering_results.clear_clustering_cache()
    return {"root": tmp_path, "rows": rows, "report": report, "report_path": report_path, "labels_path": labels_path}


def _rewrite_fixture(fixture: dict, rows: list[tuple[str, str, str]], **report_updates) -> None:
    labels_path = fixture["labels_path"]
    _write_gzip_csv(labels_path, rows)
    report = json.loads(fixture["report_path"].read_text(encoding="utf-8"))
    sizes, size_summary = _cluster_summary(rows)
    report["output_sha256"] = _sha256(labels_path)
    report["assignment_sha256"] = _assignment_hash(rows)
    report["output_size_bytes"] = labels_path.stat().st_size
    report["clusters"] = {"count": len(sizes), "sizes": sizes, "size_summary": size_summary}
    report["observation_alignment"]["input_n_obs"] = len(rows)
    report["observation_alignment"]["output_n_obs"] = len(rows)
    report["observation_alignment"]["label_set_count"] = len(sizes)
    report["observation_alignment"]["sample_id_count"] = len({row[2] for row in rows})
    for key, value in report_updates.items():
        if isinstance(value, dict) and isinstance(report.get(key), dict):
            for subkey, subvalue in value.items():
                if isinstance(subvalue, dict) and isinstance(report[key].get(subkey), dict):
                    report[key][subkey].update(subvalue)
                else:
                    report[key][subkey] = subvalue
        else:
            report[key] = value
    fixture["report_path"].write_text(json.dumps(report, indent=2), encoding="utf-8")
    clustering_results.clear_clustering_cache()


def test_validated_clustering_summary_rechecks_hashes_and_observation_alignment(tmp_path):
    fixture = _write_fixture(tmp_path)

    summary = clustering_results.get_clustering_summary("HCC", project_root=tmp_path)

    assert summary["status"] == "validated_computational"
    assert summary["available"] is True
    assert summary["report_present"] is True
    assert summary["cluster_count"] == 2
    assert summary["cell_count"] == 4
    assert summary["sample_count"] == 2
    assert summary["reused_existing_labels"] is True
    assert summary["hashes"]["input_sha256"] == fixture["report"]["input_sha256"]
    assert summary["hashes"]["output_sha256"] == fixture["report"]["output_sha256"]
    assert summary["hashes"]["assignment_sha256"] == fixture["report"]["assignment_sha256"]
    assert summary["artifacts"]["labels"] == "data/processed/experiments/clustering_v1/hcc_clusters_v1.csv.gz"
    assert summary["biological_interpretation"]["status"] == "not_independently_validated"
    assert summary["biological_interpretation"]["cell_type_labels_provided"] is False
    assert summary["validation_failures"] == []


def test_missing_clustering_report_is_unavailable(tmp_path):
    input_path = tmp_path / "data/processed/input.h5ad"
    input_path.parent.mkdir(parents=True)
    input_path.write_bytes(b"not even a real h5ad; no report exists")

    summary = clustering_results.get_clustering_summary("HCC", project_root=tmp_path)

    assert summary["status"] == "unavailable"
    assert summary["available"] is False
    assert summary["report_present"] is False
    assert "No clustering report" in summary["reason"]
    assert summary["biological_interpretation"]["status"] == "not_independently_validated"


def test_tampered_label_table_hash_is_unavailable(tmp_path):
    fixture = _write_fixture(tmp_path)
    with fixture["labels_path"].open("ab") as handle:
        handle.write(b"tampered")
    clustering_results.clear_clustering_cache()

    summary = clustering_results.get_clustering_summary("HCC", project_root=tmp_path)

    assert summary["status"] == "unavailable"
    assert "hash does not match" in summary["reason"]


def test_misaligned_cell_ids_are_unavailable_even_with_matching_hashes(tmp_path):
    fixture = _write_fixture(tmp_path)
    misaligned = [
        ("cell-b", "0", "sample-1"),
        ("cell-a", "0", "sample-1"),
        ("cell-c", "1", "sample-2"),
        ("cell-d", "1", "sample-2"),
    ]
    _rewrite_fixture(fixture, misaligned)

    summary = clustering_results.get_clustering_summary("HCC", project_root=tmp_path)

    assert summary["status"] == "unavailable"
    assert "not aligned one-to-one" in summary["reason"]


def test_assignment_hash_mismatch_is_unavailable(tmp_path):
    fixture = _write_fixture(tmp_path)
    _rewrite_fixture(fixture, fixture["rows"], assignment_sha256="0" * 64)

    summary = clustering_results.get_clustering_summary("HCC", project_root=tmp_path)

    assert summary["status"] == "unavailable"
    assert "assignment hash" in summary["reason"]


def test_non_positive_silhouette_is_a_caveat_not_a_computational_failure(tmp_path):
    fixture = _write_fixture(tmp_path)
    _rewrite_fixture(fixture, fixture["rows"], validation={"metrics": {"silhouette_score": -0.001}})

    summary = clustering_results.get_clustering_summary("HCC", project_root=tmp_path)

    assert summary["status"] == "validated_computational"
    assert any("silhouette" in item.lower() for item in summary["warnings"])


def test_failed_metric_downgrades_a_validated_claim_to_computed_unvalidated(tmp_path):
    fixture = _write_fixture(tmp_path)
    _rewrite_fixture(fixture, fixture["rows"], validation={
        "metrics": {
            "determinism_ari": 0.50,
            "seed_stability_ari": 0.80,
            "silhouette_score": 0.2,
            "modularity": 0.8,
        },
    })

    summary = clustering_results.get_clustering_summary("HCC", project_root=tmp_path)

    assert summary["status"] == "computed_unvalidated"
    assert summary["available"] is True
    assert any("determinism" in item.lower() for item in summary["validation_failures"])


def test_producer_unvalidated_status_is_never_upgraded(tmp_path):
    fixture = _write_fixture(tmp_path, status="computed_unvalidated")

    summary = clustering_results.get_clustering_summary("HCC", project_root=tmp_path)

    assert summary["status"] == "computed_unvalidated"
    assert summary["validation_failures"]
    assert summary["available"] is True


def test_processing_stage_uses_persisted_clustering_status(tmp_path):
    _write_fixture(tmp_path)
    summary = clustering_results.get_clustering_summary("HCC", project_root=tmp_path)

    stages = _processing_stages("HCC", {}, clustering_summary=summary)

    assert stages["clustering"] == "validated_computational"
    details = _clustering_stage_details("HCC", {}, summary, tmp_path)
    assert "Separate reproducible clustering artifact" in details["clustering"]
    assert "biological interpretation not independently validated" in details["clustering"]


def test_processing_stage_falls_back_when_no_report_is_present(tmp_path):
    stages = _processing_stages(
        "HCC",
        {"markers": {"bspai_clustered": True}, "output": {}, "validation": {}},
        clustering_summary={"report_present": False, "status": "unavailable"},
    )

    assert stages["clustering"] == "unverified"


def test_clustering_route_returns_unavailable_or_rejects_unknown_indication(tmp_path, monkeypatch):
    monkeypatch.setattr(clustering_results, "PROJECT_ROOT", tmp_path)

    body = dataset_clustering("HCC")
    assert body["status"] == "unavailable"

    with pytest.raises(HTTPException) as error:
        dataset_clustering("UNKNOWN")
    assert error.value.status_code == 422


def test_assignment_hash_ignores_gzip_header_metadata(tmp_path):
    rows = [
        ("cell-a", "0", "sample-1"),
        ("cell-b", "1", "sample-2"),
    ]
    first = tmp_path / "first.csv.gz"
    second = tmp_path / "second.csv.gz"
    _write_gzip_csv(first, rows, mtime=0)
    _write_gzip_csv(second, rows, mtime=123456)

    first_inspection = clustering_results._inspect_assignments(first, [row[0] for row in rows])
    second_inspection = clustering_results._inspect_assignments(second, [row[0] for row in rows])

    assert first_inspection["assignment_sha256"] == second_inspection["assignment_sha256"]
    assert _sha256(first) != _sha256(second)
    assert first_inspection["aligned"] is True


@pytest.mark.external_artifact
def test_all_four_persisted_clustering_reports_validate_computationally():
    for indication in ("NSCLC", "PDAC", "HNSCC", "HCC"):
        summary = clustering_results.get_clustering_summary(indication, project_root=ROOT)
        assert summary["status"] == "validated_computational", (indication, summary.get("reason"), summary.get("validation_failures"))
        assert summary["biological_interpretation"]["status"] == "not_independently_validated"
        assert summary["cluster_count"] and summary["cluster_count"] > 1
