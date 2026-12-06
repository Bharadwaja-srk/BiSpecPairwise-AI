"""Read-only metadata and evidence-validated processing status for datasets."""

from __future__ import annotations

import copy
import hashlib
import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Any

from app.services.clustering_results import get_clustering_summary
from app.services.target_store import FeatureStoreError, get_feature_stores_summary, normalize_indication

PROJECT_ROOT = Path(__file__).resolve().parents[3]
PDAC_PCA_REPORT = "data/processed/experiments/pdac_200k_pca_report.json"
PDAC_PCA_OUTPUT = "data/processed/experiments/pdac_200k_pca_test.h5ad"
PDAC_PCA_EXPERIMENT = "PDAC_200K_PCA"
PDAC_PCA_TIMESTAMP_DATE = "2026-12-01"
PDAC_PCA_INPUT_REMOTE_PATH = "/content/drive/MyDrive/pdac_200k.h5ad"
PDAC_PCA_OUTPUT_REMOTE_PATH = "/content/drive/MyDrive/BSPAI/output/pdac_200k_pca_test.h5ad"
PDAC_PCA_INPUT_SHAPE = [200000, 2000]
PDAC_PCA_OUTPUT_SHAPE = [200000, 50]
PDAC_PCA_VALIDATION_FIELDS = (
    "pca_shape",
    "pca_finite",
    "variance_finite",
    "variance_sum_valid",
    "hvg_count",
    "biological_samples",
    "readback_success",
)
PDAC_READINESS = {
    "status": "incomplete",
    "source_matrix": {
        "archive": "data/raw/GSE205013_RAW.tar",
        "archive_available": (PROJECT_ROOT / "data/raw/GSE205013_RAW.tar").is_file(),
        "complete_sample_triplets": 27,
        "gene_rows_per_sample": 36601,
        "unique_gene_ids": 36601,
        "feature_tables_identical_across_samples": True,
        "counts_scanned_for_nonzero_target_expression": False,
        "note": "The local source contains filtered 10x count matrices; this readiness summary inspected feature metadata, not target-row count values.",
    },
    "target_genes": {
        "target_universe": "docs/target_universe/target_universe_draft_v3.csv",
        "required_target_count": 64,
        "source_feature_symbol_coverage": 64,
        "source_feature_coverage_status": "symbol_and_gene_id_present; nonzero counts not checked",
        "current_2000_hvg_checkpoint_retained": 22,
        "current_2000_hvg_checkpoint_not_retained": 42,
        "pdac_clinical_target_count": 5,
        "pdac_clinical_targets_in_current_hvg": 1,
        "pdac_clinical_targets_not_in_current_hvg": 4,
        "clinical_target_genes": ["CD274", "CTLA4", "ERBB2", "ERBB3", "PDCD1"],
    },
    "pathway_resource": {
        "resource": "data/pathways/kegg_hsa_universe.gmt",
        "pathway_count": 114,
        "full_target_universe_coverage": 53,
        "full_target_universe_count": 64,
        "pdac_clinical_target_coverage": 5,
        "pdac_clinical_target_count": 5,
        "go_resource_configured": False,
        "values_generated": False,
    },
    "embedding_resource": {
        "resource": "data/embeddings/gene2vec_dim_200_iter_9.txt",
        "full_target_universe_coverage": 62,
        "full_target_universe_count": 64,
        "missing_symbols": ["NECTIN4", "VSIR"],
        "pdac_clinical_target_coverage": 5,
        "pdac_clinical_target_count": 5,
        "values_generated": False,
    },
    "feature_readiness": {
        "target_activity_1": {"status": "unavailable", "missing_inputs": ["validated sample manifest", "verified cell-population annotations"]},
        "target_activity_2": {"status": "unavailable", "missing_inputs": ["validated sample manifest", "verified cell-population annotations"]},
        "single_ratio_max": {"status": "unavailable", "missing_inputs": ["validated sample manifest", "verified cell-population annotations"]},
        "single_ratio_min": {"status": "unavailable", "missing_inputs": ["validated sample manifest", "verified cell-population annotations"]},
        "double_positive": {"status": "unavailable", "missing_inputs": ["validated sample manifest", "verified cell-population annotations"]},
        "safety_score": {"status": "unavailable", "missing_inputs": ["normal-pancreas reference"]},
        "pathway_similarity": {"status": "inputs_available_not_calculated", "missing_inputs": [], "resource_coverage": "5/5 PDAC clinical targets; 53/64 full universe"},
        "pathway_shared_count": {"status": "inputs_available_not_calculated", "missing_inputs": [], "resource_coverage": "5/5 PDAC clinical targets; 53/64 full universe"},
        "gene_embedding_similarity": {"status": "inputs_available_not_calculated", "missing_inputs": [], "resource_coverage": "5/5 PDAC clinical targets; 62/64 full universe"},
        "gene_embedding_distance": {"status": "inputs_available_not_calculated", "missing_inputs": [], "resource_coverage": "5/5 PDAC clinical targets; 62/64 full universe"},
        "pearson_correlation": {"status": "unavailable", "missing_inputs": ["validated sample manifest", "verified cell-population annotations"]},
    },
    "sample_metadata": {
        "status": "missing_local_manifest",
        "sample_ids_present": 27,
        "sample_ids_classified_locally": 0,
        "required_fields": ["sample_id", "geo_accession", "patient_id", "tissue_origin", "treatment_status", "metadata_source"],
        "reason": "Local checkpoints preserve sample IDs but do not map each sample to primary/liver-metastasis and pre/post-treatment categories.",
        "recommended_policy": "primary_pre_treatment",
        "policy_enforced": False,
    },
    "cell_annotations": {
        "status": "review_required",
        "reason": "Local PDAC checkpoint contains sample and QC fields, not verified cell-type annotations; sample IDs are not cell types.",
    },
    "normal_reference": {
        "status": "unavailable",
        "reason": "No locally verified normal-pancreas reference is available; liver-metastatic tumors are not normal pancreas.",
        "safety_score_status": "unavailable",
    },
    "feature_store": {
        "status": "unavailable",
        "code": "feature_store_unavailable",
        "message": "No genuine PDAC feature store exists; ranking remains blocked.",
    },
    "next_dependencies": [
        "Create and review a complete per-GSM sample metadata manifest from the GEO records before selecting samples.",
        "Run the opt-in versioned target-preserving preprocessing pipeline on the local full-gene 10x count archive.",
        "Verify cell-type annotations and a normal-pancreas reference before calculating population-dependent features or safety_score.",
        "Generate and validate a PDAC feature store only in a later approved task.",
    ],
}

DATASETS: dict[str, dict[str, str]] = {
    "NSCLC": {
        "dataset_id": "GSE131907",
        "name": "Non-small cell lung cancer",
        "description": "Single-cell dataset for non-small cell lung cancer.",
        "dataset_file": "data/processed/nsclc.h5ad",
        "metadata_file": "data/processed/qc_nsclc.json",
    },
    "PDAC": {
        "dataset_id": "GSE205013",
        "name": "Pancreatic ductal adenocarcinoma",
        "description": "Pancreatic ductal adenocarcinoma single-cell dataset.",
        "dataset_file": "data/processed/experiments/pdac_200k.h5ad",
        "metadata_file": "data/pdac_200k_report.json",
    },
    "HNSCC": {
        "dataset_id": "GSE164690",
        "name": "Head and neck squamous cell carcinoma",
        "description": "Single-cell dataset for head and neck squamous cell carcinoma.",
        "dataset_file": "data/processed/hnscc.h5ad",
        "metadata_file": "data/processed/qc_hnscc.json",
    },
    "HCC": {
        "dataset_id": "GSE156625",
        "name": "Hepatocellular carcinoma",
        "description": "Canonical processed single-cell dataset for hepatocellular carcinoma.",
        "dataset_file": "data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad",
        "metadata_file": "data/processed/experiments/hcc_canonical/qc_hcc_canonical.json",
    },
}

SAMPLE_METADATA_CONFIG: dict[str, dict[str, Any]] = {
    "NSCLC": {
        "dataset_file": "data/processed/nsclc.h5ad",
        "identifier_column": "Sample",
        "identifier_label": "Sample ID",
        "metadata_column": "Sample_Origin",
        "metadata_label": "Sample origin",
        "record_label": "sample",
    },
    "HCC": {
        "dataset_file": "data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad",
        "identifier_column": "patient_tumorsection",
        "identifier_label": "Specimen ID",
        # `patient_id` is a library-level identifier (58 values); the source
        # patient labels are preserved in `patientno` (15 values including
        # the HN1 normal-control group).
        "metadata_column": "patientno",
        "metadata_label": "Patient/group label",
        "record_label": "specimen",
    },
    "PDAC": {
        "dataset_file": "data/processed/experiments/pdac_200k.h5ad",
        "identifier_column": "sample_id",
        "identifier_label": "GEO sample ID / study sample",
        "metadata_column": "sample",
        "metadata_label": "Processing batch (`sample` field)",
        "record_label": "sample",
        "record_note": (
            "27 source sample identifiers are present in the active 200,000-cell checkpoint. "
            "The `sample` field identifies three processing batches, not patient, tissue, or treatment. "
            "The sample IDs are not treated as verified independent patients."
        ),
    },
    "HNSCC": {
        "dataset_file": "data/processed/hnscc.h5ad",
        "identifier_column": "sample",
        "identifier_label": "GEO library/sample ID",
        "metadata_column": None,
        "metadata_label": "Tissue/fraction annotation is not stored in this AnnData artifact",
        "record_label": "library",
        "record_note": (
            "51 GEO library/sample IDs are present in the canonical processed artifact. "
            "The local observation table does not attach tissue/fraction metadata; the source cohort includes "
            "PBL and tumor-derived fractions, so these library IDs are not tumor/normal labels or independent-patient counts."
        ),
    },
}


def _read_json(relative_path: str) -> dict[str, Any] | None:
    path = PROJECT_ROOT / relative_path
    if not path.is_file():
        return None
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return value if isinstance(value, dict) else None


def _int_or_none(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    try:
        result = int(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return result if result >= 0 else None


def _metrics(indication: str, metadata: dict[str, Any]) -> dict[str, int | str]:
    """Extract only explicitly recorded dimensions and formats."""
    result: dict[str, int | str] = {}
    if indication == "PDAC":
        values = {
            "cell_count": metadata.get("selected_cell_count"),
            "gene_count": metadata.get("hvgs_preserved"),
            "sample_count": metadata.get("n_samples_selected"),
        }
        for name, value in values.items():
            number = _int_or_none(value)
            if number is not None:
                result[name] = number
        for source, destination in (("x_format", "matrix_format"), ("x_dtype", "matrix_dtype")):
            value = metadata.get(source)
            if isinstance(value, str) and value:
                result[destination] = value
        return result

    if indication in ("NSCLC", "HNSCC"):
        output = metadata.get("output") if isinstance(metadata.get("output"), dict) else metadata
        for source, destination in (("n_obs", "cell_count"), ("n_vars", "gene_count"),
                                   ("n_samples", "sample_count"), ("n_clusters", "cluster_count")):
            number = _int_or_none(output.get(source) if source is not metadata else metadata.get(source))
            if number is None:
                number = _int_or_none(metadata.get(source))
            if number is not None:
                result[destination] = number
        return result

    counts = metadata.get("counts") if isinstance(metadata.get("counts"), dict) else {}
    for name, value in (
        ("cell_count", counts.get("retained_cells_for_pca") or counts.get("cells_after_filtering")),
        ("gene_count", counts.get("hvg_count")),
        ("pca_components", counts.get("pca_components")),
    ):
        number = _int_or_none(value)
        if number is not None:
            result[name] = number
    return result


def _file_signature(path: Path) -> tuple[int, int, int] | None:
    try:
        stat = path.stat()
    except OSError:
        return None
    return stat.st_mtime_ns, stat.st_ctime_ns, stat.st_size


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _h5ad_has_expected_pca(path: Path, expected_variance_ratio_sum: float) -> tuple[bool, str]:
    try:
        import h5py
        import numpy as np

        with h5py.File(path, "r") as handle:
            embedding = handle.get("obsm/X_pca")
            if not isinstance(embedding, h5py.Dataset):
                return False, "PCA artifact has no obsm/X_pca dataset."
            if tuple(int(value) for value in embedding.shape) != tuple(PDAC_PCA_OUTPUT_SHAPE):
                return False, "PCA embedding dimensions do not match (200000, 50)."
            if not np.issubdtype(embedding.dtype, np.floating):
                return False, "PCA embedding is not stored as floating-point values."
            for row_start in range(0, embedding.shape[0], 8192):
                row_end = min(row_start + 8192, embedding.shape[0])
                if not np.isfinite(embedding[row_start:row_end, :]).all():
                    return False, "PCA embedding contains non-finite values."
            pca = handle.get("uns/pca")
            if pca is None or "variance_ratio" not in pca or "variance" not in pca:
                return False, "PCA artifact is missing recorded variance metadata."
            if tuple(int(value) for value in pca["variance_ratio"].shape) != (50,):
                return False, "PCA variance-ratio metadata does not contain 50 components."
            if tuple(int(value) for value in pca["variance"].shape) != (50,):
                return False, "PCA variance metadata does not contain 50 components."
            variance_ratio = pca["variance_ratio"][:]
            variance = pca["variance"][:]
            if not np.isfinite(variance_ratio).all() or not np.isfinite(variance).all():
                return False, "PCA variance metadata contains non-finite values."
            actual_variance_ratio_sum = float(np.sum(variance_ratio))
            if not math.isclose(actual_variance_ratio_sum, expected_variance_ratio_sum, rel_tol=1e-9, abs_tol=1e-12):
                return False, "PCA artifact variance-ratio sum does not match the execution report."
    except (OSError, ImportError, KeyError, TypeError, ValueError) as exc:
        return False, f"PCA artifact could not be structurally validated ({type(exc).__name__})."
    return True, "PCA embedding and variance metadata validated."


@lru_cache(maxsize=32)
def _validate_pdac_pca_artifacts_cached(
    report_name: str,
    input_name: str,
    output_name: str,
    report_signature: tuple[int, int, int] | None,
    input_signature: tuple[int, int, int] | None,
    output_signature: tuple[int, int, int] | None,
) -> tuple[bool, str]:
    report_path, input_path, output_path = map(Path, (report_name, input_name, output_name))
    if report_signature is None:
        return False, "PCA execution report is missing."
    if input_signature is None:
        return False, "Active PDAC checkpoint is missing."
    if output_signature is None:
        return False, "Versioned PCA output artifact is missing."

    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False, "PCA execution report is unreadable."
    if not isinstance(report, dict):
        return False, "PCA execution report has an invalid structure."
    if report.get("status") != "success" or report.get("experiment") != PDAC_PCA_EXPERIMENT:
        return False, "PCA report does not identify a successful PDAC_200K_PCA execution."
    if str(report.get("timestamp_utc", ""))[:10] != PDAC_PCA_TIMESTAMP_DATE:
        return False, "PCA report is not the validated December 1 execution record."
    if report.get("input_path") != PDAC_PCA_INPUT_REMOTE_PATH:
        return False, "PCA report input path is not associated with the active PDAC checkpoint."
    if report.get("output_path") != PDAC_PCA_OUTPUT_REMOTE_PATH:
        return False, "PCA report output path is not associated with the versioned PDAC test artifact."
    if report.get("input_dimensions") != PDAC_PCA_INPUT_SHAPE:
        return False, "PCA report input dimensions do not match the active PDAC checkpoint."
    if report.get("output_dimensions") != PDAC_PCA_OUTPUT_SHAPE:
        return False, "PCA report output dimensions do not match the expected embedding."
    if report.get("biological_samples") != 27 or report.get("hvg_count") != 2000:
        return False, "PCA report sample or HVG counts do not match the active PDAC dataset."
    pca_parameters = report.get("pca")
    if not isinstance(pca_parameters, dict) or pca_parameters.get("n_components") != 50:
        return False, "PCA report does not specify 50 components."
    variance_sum = pca_parameters.get("variance_ratio_sum")
    if isinstance(variance_sum, bool) or not isinstance(variance_sum, (float, int)) or not math.isfinite(variance_sum) or not 0 < variance_sum <= 1:
        return False, "PCA report variance-ratio sum is invalid."
    validation = report.get("validation")
    if not isinstance(validation, dict) or any(validation.get(field) is not True for field in PDAC_PCA_VALIDATION_FIELDS):
        return False, "One or more required PCA execution validations did not pass."

    for path, expected_signature, hash_field in (
        (input_path, input_signature, "input_sha256"),
        (output_path, output_signature, "output_sha256"),
    ):
        expected_hash = report.get(hash_field)
        if not isinstance(expected_hash, str) or len(expected_hash) != 64 or any(char not in "0123456789abcdefABCDEF" for char in expected_hash):
            return False, f"PCA report has an invalid {hash_field} value."
        try:
            actual_hash = _sha256(path)
        except OSError:
            return False, f"Could not hash {path.name}."
        if _file_signature(path) != expected_signature:
            return False, f"{path.name} changed during PCA artifact validation."
        if actual_hash.lower() != expected_hash.lower():
            return False, f"{hash_field} does not match the corresponding local artifact."

    shape_valid, reason = _h5ad_has_expected_pca(output_path, float(variance_sum))
    if not shape_valid:
        return False, reason
    if (
        _file_signature(report_path) != report_signature
        or _file_signature(input_path) != input_signature
        or _file_signature(output_path) != output_signature
    ):
        return False, "A PCA report or dataset artifact changed during validation."
    return True, reason


def _validate_pdac_pca_artifacts(project_root: Path, active_checkpoint: str) -> tuple[bool, str]:
    """Verify the recorded PCA run is tied to the active PDAC checkpoint and output."""
    report_path = project_root / PDAC_PCA_REPORT
    input_path = project_root / active_checkpoint
    output_path = project_root / PDAC_PCA_OUTPUT
    return _validate_pdac_pca_artifacts_cached(
        str(report_path),
        str(input_path),
        str(output_path),
        _file_signature(report_path),
        _file_signature(input_path),
        _file_signature(output_path),
    )


def _processing_stages(
    indication: str,
    metadata: dict[str, Any],
    *,
    project_root: Path | None = None,
    active_checkpoint: str | None = None,
    clustering_summary: dict[str, Any] | None = None,
) -> dict[str, str]:
    """Map recorded pipeline markers to UI-safe status labels."""
    stage_markers = {
        "quality_control": "bspai_qc",
        "filtering": "bspai_filtered",
        "normalization": "bspai_normalized",
        "hvg_selection": "bspai_hvg",
        "pca": "bspai_pca",
        "clustering": "bspai_clustered",
    }
    markers = metadata.get("markers") if isinstance(metadata.get("markers"), dict) else {}
    stages: dict[str, str] = {}
    if markers:
        for stage, marker in stage_markers.items():
            value = markers.get(marker)
            stages[stage] = "completed" if value is True else "pending" if value is False else "unverified"

    if indication == "PDAC":
        if _int_or_none(metadata.get("hvgs_preserved")):
            stages["hvg_selection"] = "completed"
        root = project_root or PROJECT_ROOT
        checkpoint = active_checkpoint or DATASETS["PDAC"]["dataset_file"]
        pca_valid, _ = _validate_pdac_pca_artifacts(root, checkpoint)
        stages["pca"] = "completed" if pca_valid else "pending"
        # No separately verified PDAC clustering artifact is currently recorded.
        stages["clustering"] = "pending"
        return _apply_clustering_summary(stages, clustering_summary)

    if indication == "HCC":
        # A marker alone is not enough to claim that the active canonical
        # checkpoint has a validated clustering result.
        stages["clustering"] = _hcc_clustering_status(metadata)
        return _apply_clustering_summary(stages, clustering_summary)

    if markers:
        return _apply_clustering_summary(stages, clustering_summary)

    # The canonical HCC QC report records these outputs explicitly.
    uns_keys = set(metadata.get("uns_keys", [])) if isinstance(metadata.get("uns_keys"), list) else set()
    counts = metadata.get("counts") if isinstance(metadata.get("counts"), dict) else {}
    qc = metadata.get("qc")
    if indication == "HCC":
        stages["quality_control"] = "completed" if isinstance(qc, dict) else "unverified"
        stages["filtering"] = "completed" if "cells_removed" in counts else "unverified"
        stages["normalization"] = "completed" if "bspai_normalized" in uns_keys else "unverified"
        stages["hvg_selection"] = "completed" if _int_or_none(counts.get("hvg_count")) else "unverified"
        stages["pca"] = "completed" if _int_or_none(counts.get("pca_components")) else "unverified"
        stages["clustering"] = _hcc_clustering_status(metadata)
    return _apply_clustering_summary(stages, clustering_summary)


def _apply_clustering_summary(
    stages: dict[str, str], summary: dict[str, Any] | None,
) -> dict[str, str]:
    """Let a present persisted clustering report define the clustering stage."""
    if not isinstance(summary, dict) or summary.get("report_present") is not True:
        return stages
    status = summary.get("status")
    if status in {"validated_computational", "computed_unvalidated", "unavailable"}:
        stages["clustering"] = status
    return stages


def _metric_text(metrics: dict[str, Any], name: str) -> str:
    value = metrics.get(name)
    return f"{value:.3f}" if isinstance(value, (int, float)) else "unavailable"


def _clustering_stage_detail(summary: dict[str, Any]) -> str:
    status = summary.get("status")
    if status == "unavailable":
        return f"Clustering unavailable: {summary.get('reason') or 'no validated clustering artifact is available.'}"
    metrics = summary.get("metrics") if isinstance(summary.get("metrics"), dict) else {}
    count = summary.get("cluster_count")
    cells = summary.get("cell_count")
    source = (
        "reusing stored canonical labels and graph"
        if summary.get("reused_existing_labels") is True
        else "new graph and labels computed from the stored PCA representation"
    )
    detail = (
        f"Separate reproducible clustering artifact: {count} clusters over {cells} cells, {source}. "
        f"Same-seed determinism ARI {_metric_text(metrics, 'determinism_ari')}; "
        f"seed-stability ARI {_metric_text(metrics, 'seed_stability_ari')}; "
        f"modularity {_metric_text(metrics, 'modularity')}; "
        f"silhouette {_metric_text(metrics, 'silhouette_score')}."
    )
    if status == "validated_computational":
        detail += " Validated computationally only; biological interpretation not independently validated."
    else:
        failures = summary.get("validation_failures") if isinstance(summary.get("validation_failures"), list) else []
        detail += " Computed but not validated"
        if failures:
            detail += ": " + "; ".join(str(item) for item in failures)
        detail += ". Biological interpretation not independently validated."
    return detail


def _clustering_stage_details(
    indication: str, metadata: dict[str, Any], summary: dict[str, Any], project_root: Path,
) -> dict[str, str]:
    details: dict[str, str] = {}
    if indication == "HCC" and metadata:
        details.update(_hcc_processing_stage_details(metadata, project_root))
    if summary.get("report_present") is True:
        detail = _clustering_stage_detail(summary)
        existing = details.get("clustering")
        details["clustering"] = f"{existing} {detail}" if existing else detail
    return details


def _valid_sha256(value: Any) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(char in "0123456789abcdefABCDEF" for char in value)
    )


def _hcc_clustering_status(metadata: dict[str, Any]) -> str:
    """Require graph, assignments, provenance and validation for canonical HCC clustering."""
    clustering = metadata.get("clustering")
    output = metadata.get("output")
    validation = metadata.get("validation")
    markers = metadata.get("markers")
    if not all(isinstance(value, dict) for value in (clustering, output, validation, markers)):
        return "unverified"

    cluster_column = clustering.get("cluster_column")
    obs_columns = output.get("obs_columns")
    uns_keys = output.get("uns_keys")
    obsp_keys = output.get("obsp_keys")
    cluster_validation = clustering.get("validation")
    if not isinstance(cluster_validation, dict):
        return "unverified"

    has_graph = (
        isinstance(uns_keys, list)
        and "neighbors" in uns_keys
        and isinstance(obsp_keys, list)
        and {"connectivities", "distances"}.issubset(set(obsp_keys))
    )
    has_assignments = (
        cluster_column in {"louvain", "leiden"}
        and isinstance(obs_columns, list)
        and cluster_column in obs_columns
    )
    provenance_valid = (
        clustering.get("status") == "success"
        and clustering.get("algorithm") == cluster_column
        and isinstance(clustering.get("parameters"), dict)
        and _valid_sha256(clustering.get("input_sha256"))
        and _valid_sha256(clustering.get("output_sha256"))
    )
    checks_valid = all(
        cluster_validation.get(field) is True
        for field in ("neighbor_graph_valid", "cluster_assignments_valid", "readback_success")
    )
    top_level_checks_valid = all(
        validation.get(field) is True
        for field in ("clustering_artifact_hash_valid", "clustering_input_hash_valid")
    )
    return (
        "completed"
        if markers.get("bspai_clustered") is True
        and has_graph
        and has_assignments
        and provenance_valid
        and checks_valid
        and top_level_checks_valid
        else "unverified"
    )


def _hcc_source_clustering_evidence(project_root: Path) -> dict[str, Any]:
    """Report legacy author clustering separately from the active canonical checkpoint."""
    qc_path = project_root / "data/processed/qc_hcc.json"
    artifact = "data/processed/hcc.h5ad"
    try:
        qc = json.loads(qc_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        qc = None
    output = qc.get("output") if isinstance(qc, dict) else None
    validity = qc.get("validity") if isinstance(qc, dict) else None
    pipeline = qc.get("pipeline_disposition") if isinstance(qc, dict) else None
    pipeline_note = pipeline.get("normalize_HVG_PCA_cluster") if isinstance(pipeline, dict) else None
    artifact_present = _dataset_file_status(project_root / artifact) == "present"
    recorded_count = validity.get("author_louvain_clusters") if isinstance(validity, dict) else None
    evidence_valid = (
        isinstance(qc, dict)
        and qc.get("accession") == "GSE156625"
        and qc.get("generator") == "hcc-prep/1.0"
        and isinstance(output, dict)
        and output.get("file") == artifact
        and artifact_present
        and isinstance(recorded_count, int)
        and recorded_count > 0
        and isinstance(pipeline_note, str)
        and "author artifacts retained" in pipeline_note
    )
    return {
        "status": "source_recorded" if evidence_valid else "unverified",
        "artifact": artifact,
        "source": qc.get("source") if isinstance(qc, dict) else None,
        "generator": qc.get("generator") if isinstance(qc, dict) else None,
        "algorithm": "author-provided Louvain" if evidence_valid else None,
        "cluster_count": recorded_count if evidence_valid else None,
        "reused_in_canonical_artifact": False if evidence_valid else None,
        "note": (
            "This is a separate legacy source-derived artifact; its labels were not transferred "
            "to the active canonical HCC checkpoint."
            if evidence_valid
            else "A source clustering record and readable legacy artifact could not both be verified."
        ),
    }


def _hcc_processing_stage_details(metadata: dict[str, Any], project_root: Path) -> dict[str, str]:
    output = metadata.get("output") if isinstance(metadata.get("output"), dict) else {}
    validation = metadata.get("validation") if isinstance(metadata.get("validation"), dict) else {}
    markers = metadata.get("markers") if isinstance(metadata.get("markers"), dict) else {}
    source_evidence = _hcc_source_clustering_evidence(project_root)
    obs_columns = set(output.get("obs_columns", [])) if isinstance(output.get("obs_columns"), list) else set()
    uns_keys = set(output.get("uns_keys", [])) if isinstance(output.get("uns_keys"), list) else set()
    obsp_keys = set(output.get("obsp_keys", [])) if isinstance(output.get("obsp_keys"), list) else set()
    missing = []
    if not {"louvain", "leiden"}.intersection(obs_columns):
        missing.append("no Leiden/Louvain assignment column is recorded")
    if "neighbors" not in uns_keys or not {"connectivities", "distances"}.issubset(obsp_keys):
        missing.append("no validated neighbor graph is recorded")
    if markers.get("bspai_clustered") is not True:
        missing.append("no canonical clustering completion marker is recorded")
    if validation.get("no_clustering_or_neighbors") is True:
        missing.append("the canonical QC manifest explicitly records no clustering or neighbors")
    if validation.get("author_pca_umap_louvain_not_reused") is True:
        missing.append("author-provided Louvain results were intentionally not reused in the canonical artifact")
    if _hcc_clustering_status(metadata) == "completed":
        detail = "The canonical HCC clustering artifact passed the required graph, assignment, provenance, hash, and readback checks."
    else:
        detail = "The canonical HCC clustering stage remains Unverified: " + "; ".join(missing or [
            "a complete validated clustering manifest with input/output hashes, parameters, graph checks, assignment checks, and readback evidence is missing"
        ]) + "."
    if source_evidence["status"] == "source_recorded":
        detail += (
            f" A separate {source_evidence['artifact']} records "
            f"{source_evidence['cluster_count']} author-provided Louvain clusters, but those are not part "
            "of the canonical artifact and do not complete its clustering stage."
        )
    return {"clustering": detail}


def _hcc_pairwise_evaluation_evidence(project_root: Path) -> dict[str, Any]:
    """Expose the HCC feature-package training block without implying evaluation."""
    relative_path = "data/processed/hcc_v2/artifact_manifest.json"
    try:
        manifest = json.loads((project_root / relative_path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {
            "status": "unverified",
            "evaluation_available": False,
            "reason": "No validated HCC-specific pairwise evaluation record is available.",
        }

    readiness = manifest.get("readiness") if isinstance(manifest, dict) else None
    counts = manifest.get("counts") if isinstance(manifest, dict) else None
    inputs = manifest.get("inputs") if isinstance(manifest, dict) else None
    training_readiness = readiness.get("training") if isinstance(readiness, dict) else None
    training_reason = readiness.get("training_reason") if isinstance(readiness, dict) else None
    feature_readiness = readiness.get("feature") if isinstance(readiness, dict) else None
    manifest_note = manifest.get("note") if isinstance(manifest, dict) else None
    input_paths = {
        str(path).replace("\\", "/") for path in inputs
    } if isinstance(inputs, dict) else set()
    is_hcc_v2_record = (
        manifest.get("generator") == "hcc_v2_pipeline/1.0"
        and "data/processed/hcc_logcounts.h5ad" in input_paths
        and "data/precomputed_features_hcc.json" in input_paths
        and isinstance(counts, dict)
        and counts.get("cells") == 73589
        and counts.get("patient_groups") == 14
        and counts.get("specimens") == 58
        and counts.get("pairs") == 9
        and feature_readiness == "REVIEW_REQUIRED"
        and training_readiness == "BLOCKED"
        and isinstance(training_reason, str)
        and "eligible HCC target-pair groups both have stage_rank 2" in training_reason
        and "zero unequal-rank comparisons" in training_reason
        and isinstance(manifest_note, str)
        and "no clinical labels, pairwise training table, or model was generated" in manifest_note.lower()
    ) if isinstance(manifest, dict) else False
    reason = (
        f"The HCC feature-package manifest records {counts['pairs']} feature-pair rows and training BLOCKED: {training_reason}. "
        "It records no clinical labels, pairwise training table, or model; therefore no indication-specific evaluation is verified."
        if is_hcc_v2_record
        else "No validated HCC-specific pairwise evaluation record is available."
    )
    return {
        "status": "unverified",
        "evaluation_available": False,
        "artifact": relative_path if is_hcc_v2_record else None,
        "training_readiness": training_readiness if is_hcc_v2_record else None,
        "training_reason": training_reason if is_hcc_v2_record else None,
        "feature_pair_row_count": counts.get("pairs") if is_hcc_v2_record and isinstance(counts, dict) else None,
        "reason": reason,
    }


def _dataset_file_status(path: Path) -> str:
    """Check the checkpoint without loading a matrix into the metadata endpoint."""
    try:
        with path.open("rb") as stream:
            header = stream.read(128)
    except FileNotFoundError:
        return "missing"
    except OSError:
        return "unreadable"
    if header.startswith(b"version https://git-lfs.github.com/spec/v1"):
        return "lfs_pointer"
    return "present"


def _pdac_preprocessing_readiness(metadata: dict[str, Any]) -> dict[str, Any]:
    readiness = copy.deepcopy(PDAC_READINESS)
    readiness["source_matrix"]["archive_available"] = (
        PROJECT_ROOT / readiness["source_matrix"]["archive"]
    ).is_file()
    readiness["source_matrix"]["active_hvg_checkpoint"] = "data/processed/experiments/pdac_200k.h5ad"
    checkpoint = PROJECT_ROOT / readiness["source_matrix"]["active_hvg_checkpoint"]
    readiness["source_matrix"]["active_hvg_checkpoint_available"] = _dataset_file_status(checkpoint) == "present"
    classification = metadata.get("geo_sample_classification", {})
    samples = classification.get("samples") if isinstance(classification, dict) else None
    checkpoint_samples = metadata.get("sample_counts")
    if (
        isinstance(samples, dict)
        and isinstance(checkpoint_samples, dict)
        and samples.keys() == checkpoint_samples.keys()
        and len(samples) == readiness["sample_metadata"]["sample_ids_present"]
        and all(
            isinstance(record, dict)
            and record.get("tissue") in ("Primary PDAC", "PDAC liver met")
            and record.get("treatment") in ("Untreated", "Treated")
            for record in samples.values()
        )
    ):
        readiness["sample_metadata"].update(
            status="completed",
            sample_ids_classified_locally=len(samples),
            reason="All checkpoint sample IDs match GEO GSE205013 tissue and treatment records. The current checkpoint still includes all samples.",
        )
        readiness["next_dependencies"][0] = (
            "Validate patient identifiers and apply the sample selection policy during full-gene preprocessing."
        )
    return readiness


def get_dataset_metadata(indication: str) -> dict[str, Any]:
    """Return verified metadata and independent feature-store readiness."""
    normalized = normalize_indication(indication)
    assert normalized is not None
    config = DATASETS[normalized]
    dataset_path = PROJECT_ROOT / config["dataset_file"]
    metadata = _read_json(config["metadata_file"])
    dataset_file_status = _dataset_file_status(dataset_path)
    dataset_available = dataset_file_status == "present"
    metadata_available = metadata is not None
    status = "unavailable" if not dataset_available else "available" if metadata_available else "incomplete"

    stores = get_feature_stores_summary()["stores"]
    feature_store = stores[normalized]
    clustering = get_clustering_summary(normalized, project_root=PROJECT_ROOT)
    processing_stages = (
        _processing_stages(
            normalized,
            metadata,
            project_root=PROJECT_ROOT,
            active_checkpoint=config["dataset_file"],
            clustering_summary=clustering,
        ) if metadata else {}
    )
    return {
        "indication": normalized,
        "dataset_id": config["dataset_id"],
        "name": config["name"],
        "description": config["description"],
        "status": status,
        "dataset_file": config["dataset_file"],
        "dataset_available": dataset_available,
        "dataset_file_status": dataset_file_status,
        "metadata_source": config["metadata_file"] if metadata_available else None,
        "processing_status_source": (
            f"{config['metadata_file']}; {PDAC_PCA_REPORT}; {PDAC_PCA_OUTPUT}"
            if normalized == "PDAC" and metadata_available
            else config["metadata_file"] if metadata_available else None
        ),
        "metadata_available": metadata_available,
        "metrics": _metrics(normalized, metadata) if metadata else {},
        "processing_stages": processing_stages,
        "processing_stage_details": (
            _clustering_stage_details(normalized, metadata, clustering, PROJECT_ROOT)
            if metadata else {}
        ),
        "clustering": clustering,
        **({"clustering_source_evidence": _hcc_source_clustering_evidence(PROJECT_ROOT)} if normalized == "HCC" else {}),
        **({"pairwise_evaluation": _hcc_pairwise_evaluation_evidence(PROJECT_ROOT)} if normalized == "HCC" else {}),
        "feature_store": {
            "status": feature_store["status"],
            "available": feature_store["available"],
            "technical_completeness_status": feature_store.get("technical_completeness_status", "unavailable"),
            "scientific_validation_status": feature_store.get("scientific_validation_status", "unverified"),
            "row_count": feature_store["row_count"],
            "complete_rows": feature_store["complete_rows"],
            "incomplete_rows": feature_store["incomplete_rows"],
            "missing_features": feature_store["missing_features"],
            "provenance": feature_store.get("provenance"),
            "provenance_status": feature_store.get("provenance_status"),
            "population_annotation_status": feature_store.get("population_annotation_status"),
            "review_reasons": (
                feature_store.get("provenance", {}).get("review_reasons", [])
                if isinstance(feature_store.get("provenance"), dict) else []
            ),
            "error": feature_store.get("error"),
        },
        **({"preprocessing_readiness": _pdac_preprocessing_readiness(metadata or {})} if normalized == "PDAC" else {}),
    }


def get_dataset_samples(indication: str) -> dict[str, Any]:
    """Read distinct verified sample/specimen metadata from backed AnnData obs only."""
    normalized = normalize_indication(indication)
    assert normalized is not None
    config = SAMPLE_METADATA_CONFIG.get(normalized)
    if config is None:
        raise FeatureStoreError(
            f"Sample metadata is not configured for {normalized}.",
            "sample_metadata_unavailable",
            404,
        )

    path = PROJECT_ROOT / config["dataset_file"]
    file_status = _dataset_file_status(path)
    if file_status != "present":
        message = (
            f"Download the Git LFS checkpoint for {normalized} before opening sample metadata."
            if file_status == "lfs_pointer"
            else f"Dataset file for {normalized} sample metadata is unavailable."
        )
        raise FeatureStoreError(
            message,
            "sample_metadata_unavailable",
            503,
        )

    adata = None
    try:
        import anndata as ad

        adata = ad.read_h5ad(path, backed="r")
        obs = adata.obs
        identifier_column = str(config["identifier_column"])
        metadata_column = config.get("metadata_column")
        missing_columns = [
            name for name in (identifier_column, metadata_column) if name and name not in obs.columns
        ]
        if missing_columns:
            raise FeatureStoreError(
                f"{normalized} sample metadata columns are missing: {', '.join(missing_columns)}.",
                "sample_metadata_schema_unavailable",
                503,
            )

        identifiers = obs[identifier_column]
        identifier_values = identifiers.tolist()
        metadata_values = (
            obs[metadata_column].tolist()
            if metadata_column
            else [None] * len(identifier_values)
        )
        grouped: dict[str, dict[str, Any]] = {}
        missing_identifier_rows = 0
        for identifier, value in zip(identifier_values, metadata_values):
            if identifier is None or _is_missing_scalar(identifier):
                missing_identifier_rows += 1
                continue
            key = str(identifier)
            item = grouped.setdefault(key, {"values": set(), "missing_rows": 0})
            if value is None or _is_missing_scalar(value):
                item["missing_rows"] += 1
            else:
                item["values"].add(str(value))

        conflicts = [key for key, value in grouped.items() if len(value["values"]) > 1]
        if conflicts:
            raise FeatureStoreError(
                f"{normalized} has conflicting {config['metadata_label'].lower()} values for one or more identifiers.",
                "sample_metadata_conflict",
                409,
            )

        records = [
            {
                "identifier": identifier,
                "metadata": next(iter(values["values"])) if values["values"] else None,
            }
            for identifier, values in sorted(grouped.items())
        ]
        missing_metadata_count = (
            sum(1 for value in grouped.values() if value["missing_rows"] > 0)
            if metadata_column
            else 0
        )
        metadata_value_count = len({
            value for item in grouped.values() for value in item["values"]
        }) if metadata_column else None
        patient_count = (
            len({record["metadata"] for record in records if record["metadata"] is not None})
            if normalized == "HCC"
            else None
        )
        return {
            "indication": normalized,
            "source_artifact": config["dataset_file"],
            "record_label": config["record_label"],
            "identifier_label": config["identifier_label"],
            "metadata_label": config["metadata_label"],
            "metadata_available": bool(metadata_column),
            "metadata_value_count": metadata_value_count,
            "record_note": config.get("record_note"),
            "records": records,
            "record_count": len(records),
            "unique_patient_count": patient_count,
            "missing_identifier_rows": missing_identifier_rows,
            "missing_metadata_count": missing_metadata_count,
            "status": "complete" if not missing_identifier_rows and not missing_metadata_count else "incomplete",
        }
    except FeatureStoreError:
        raise
    except (ImportError, OSError, ValueError, KeyError) as exc:
        raise FeatureStoreError(
            f"Could not read {normalized} sample metadata from its AnnData observation table.",
            "sample_metadata_unavailable",
            503,
        ) from exc
    finally:
        if adata is not None:
            file_handle = getattr(adata, "file", None)
            close = getattr(file_handle, "close", None)
            if callable(close):
                close()


def _is_missing_scalar(value: Any) -> bool:
    """Recognize scalar pandas/numpy missing values without importing matrix libraries."""
    try:
        result = value != value
        return bool(result)
    except (TypeError, ValueError):
        return type(value).__name__ in {"NAType", "NaTType"}
