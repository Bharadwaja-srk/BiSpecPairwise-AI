"""Lightweight, read-only metadata for the four configured datasets."""

from __future__ import annotations

import json
import copy
from pathlib import Path
from typing import Any

from app.services.target_store import FeatureStoreError, get_feature_stores_summary, normalize_indication

PROJECT_ROOT = Path(__file__).resolve().parents[3]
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

SAMPLE_METADATA_CONFIG: dict[str, dict[str, str]] = {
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


def _processing_stages(indication: str, metadata: dict[str, Any]) -> dict[str, str]:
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
        return stages

    if indication == "PDAC":
        if _int_or_none(metadata.get("hvgs_preserved")):
            stages["hvg_selection"] = "completed"
        # The current dataset inventory explicitly records both stages as pending.
        stages["pca"] = "pending"
        stages["clustering"] = "pending"
        return stages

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
        stages["clustering"] = "completed" if "bspai_clustered" in uns_keys else "unverified"
    return stages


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
            "docs/dataset_inventory.md" if normalized == "PDAC" and metadata_available
            else config["metadata_file"] if metadata_available else None
        ),
        "metadata_available": metadata_available,
        "metrics": _metrics(normalized, metadata) if metadata else {},
        "processing_stages": _processing_stages(normalized, metadata) if metadata else {},
        "feature_store": {
            "status": feature_store["status"],
            "available": feature_store["available"],
            "row_count": feature_store["row_count"],
            "complete_rows": feature_store["complete_rows"],
            "incomplete_rows": feature_store["incomplete_rows"],
            "missing_features": feature_store["missing_features"],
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
        identifier_column = config["identifier_column"]
        metadata_column = config["metadata_column"]
        missing_columns = [
            name for name in (identifier_column, metadata_column) if name not in obs.columns
        ]
        if missing_columns:
            raise FeatureStoreError(
                f"{normalized} sample metadata columns are missing: {', '.join(missing_columns)}.",
                "sample_metadata_schema_unavailable",
                503,
            )

        identifiers = obs[identifier_column]
        metadata_values = obs[metadata_column]
        grouped: dict[str, dict[str, Any]] = {}
        missing_identifier_rows = 0
        for identifier, value in zip(identifiers.tolist(), metadata_values.tolist()):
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
        missing_metadata_count = sum(
            1 for value in grouped.values() if value["missing_rows"] > 0
        )
        patient_count = (
            len({record["metadata"] for record in records if record["metadata"] is not None})
            if normalized == "HCC"
            else None
        )
        return {
            "indication": normalized,
            "record_label": config["record_label"],
            "identifier_label": config["identifier_label"],
            "metadata_label": config["metadata_label"],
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
