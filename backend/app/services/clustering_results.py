"""Validate persisted cell-level clustering results without loading expression matrices.

The four-dataset clustering experiment writes one report and one label table per
indication under ``data/processed/experiments/clustering_v1``. This service is the
only backend path allowed to turn those files into a UI status. It re-checks the
recorded hashes, the observation alignment, the label-table structure, and the
computational validation thresholds; it never interprets cluster IDs as cell types.
"""

from __future__ import annotations

import copy
import csv
import gzip
import hashlib
import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Any

from app.services.target_store import normalize_indication

PROJECT_ROOT = Path(__file__).resolve().parents[3]
CLUSTERING_DIR = "data/processed/experiments/clustering_v1"
SCHEMA_VERSION = "bspai_clustering_v1"
GENERATOR = "four_dataset_clustering_v1"
REPORT_SUFFIX = "_clustering_v1.json"
LABELS_SUFFIX = "_clusters_v1.csv.gz"
EXPECTED_HEADER = ["cell_id", "cluster", "sample_id"]
STATUS_UNAVAILABLE = "unavailable"
STATUS_COMPUTED = "computed_unvalidated"
STATUS_VALIDATED = "validated_computational"
BIOLOGICAL_STATUS = "not_independently_validated"
DEFAULT_MIN_DETERMINISM_ARI = 0.99
DEFAULT_MIN_STABILITY_ARI = 0.60
STATUS_LABELS = {
    STATUS_UNAVAILABLE: "Clustering unavailable",
    STATUS_COMPUTED: "Computed but not validated",
    STATUS_VALIDATED: "Validated computationally",
}
BIOLOGICAL_NOTE = (
    "Cluster IDs are arbitrary computational assignments. No independent marker, "
    "histology, or cell-type validation was performed."
)


def report_relative_path(indication: str) -> str:
    return f"{CLUSTERING_DIR}/{indication.lower()}{REPORT_SUFFIX}"


def labels_relative_path(indication: str) -> str:
    return f"{CLUSTERING_DIR}/{indication.lower()}{LABELS_SUFFIX}"


def report_path(indication: str, root: Path) -> Path:
    return root / report_relative_path(indication)


def labels_path(indication: str, root: Path) -> Path:
    return root / labels_relative_path(indication)


def _file_signature(path: Path) -> tuple[int, int] | None:
    try:
        stat = path.stat()
    except OSError:
        return None
    return (int(stat.st_size), int(stat.st_mtime_ns))


@lru_cache(maxsize=16)
def _sha256_cached(path: str, size: int, mtime_ns: int) -> str:
    del size, mtime_ns  # cache-key components only
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _sha256(path: Path) -> str:
    signature = _file_signature(path)
    if signature is None:
        raise OSError(f"File is unavailable: {path}")
    return _sha256_cached(str(path), *signature)


def _relative(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def _resolve_inside_root(root: Path, value: Any) -> Path | None:
    if not isinstance(value, str) or not value.strip():
        return None
    candidate = Path(value)
    if candidate.is_absolute():
        return None
    resolved = (root / candidate).resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError:
        return None
    return resolved


def _decode(value: Any) -> str:
    if isinstance(value, (bytes, bytearray)):
        return bytes(value).decode("utf-8")
    return str(value)


def _read_obs_names(path: Path) -> list[str]:
    """Read only the AnnData observation index from the HDF5 file."""
    try:
        import h5py
    except ImportError as exc:  # pragma: no cover - h5py is an AnnData dependency
        raise ValueError("h5py is not available to read observation names.") from exc

    try:
        with h5py.File(path, "r") as handle:
            obs = handle.get("obs")
            if not isinstance(obs, h5py.Group):
                raise ValueError("The input artifact has no AnnData obs group.")
            index_key = obs.attrs.get("_index", "_index")
            if isinstance(index_key, bytes):
                index_key = index_key.decode("utf-8")
            if index_key not in obs:
                raise ValueError("The input artifact has no observation-index dataset.")
            dataset = obs[index_key]
            if isinstance(dataset, h5py.Group):
                encoding = dataset.attrs.get("encoding-type")
                if isinstance(encoding, bytes):
                    encoding = encoding.decode("utf-8")
                if "categories" in dataset and "codes" in dataset:
                    codes = dataset["codes"][()]
                    categories = dataset["categories"][()]
                    values = [categories[int(code)] for code in codes]
                elif "values" in dataset:
                    values = dataset["values"][()]
                    if "mask" in dataset:
                        mask = dataset["mask"][()]
                        values = [
                            value if not bool(missing) else ""
                            for value, missing in zip(values, mask)
                        ]
                else:
                    raise ValueError(
                        f"The observation-index group uses an unsupported encoding ({encoding!r})."
                    )
            else:
                values = dataset[()]
    except (OSError, KeyError, ValueError) as exc:
        raise ValueError(f"Could not read observation names from the input artifact: {exc}") from exc
    return [_decode(value) for value in values]


def _inspect_assignments(path: Path, expected_cells: list[str]) -> dict[str, Any]:
    """Stream the label table, verify alignment, and build a content-only hash."""
    digest = hashlib.sha256()
    sizes: dict[str, int] = {}
    samples: set[str] = set()
    count = 0
    aligned = True
    try:
        with gzip.open(path, "rt", encoding="utf-8", newline="") as handle:
            reader = csv.reader(handle)
            header = next(reader, None)
            if header != EXPECTED_HEADER:
                raise ValueError(f"Unexpected label-table header: {header!r}.")
            for row in reader:
                if len(row) != 3:
                    raise ValueError("A label-table row does not have three columns.")
                cell_id, cluster, sample_id = row
                if not cell_id or not cluster or not sample_id:
                    raise ValueError("A label-table row contains a blank value.")
                if count >= len(expected_cells) or cell_id != expected_cells[count]:
                    aligned = False
                digest.update(f"{cell_id}\t{cluster}\t{sample_id}\n".encode("utf-8"))
                sizes[cluster] = sizes.get(cluster, 0) + 1
                samples.add(sample_id)
                count += 1
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        raise ValueError(f"Could not read the label table: {exc}") from exc

    if count != len(expected_cells):
        aligned = False
    ordered_sizes = {str(key): int(value) for key, value in sizes.items()}
    numeric_sizes = sorted(ordered_sizes.values())
    summary = {
        "min": numeric_sizes[0] if numeric_sizes else None,
        "median": float(numeric_sizes[len(numeric_sizes) // 2]) if numeric_sizes else None,
        "max": numeric_sizes[-1] if numeric_sizes else None,
        "clusters_lt_10_cells": sum(1 for value in numeric_sizes if value < 10),
        "singleton_clusters": sum(1 for value in numeric_sizes if value == 1),
    }
    return {
        "row_count": count,
        "cluster_count": len(ordered_sizes),
        "cluster_sizes": ordered_sizes,
        "cluster_size_summary": summary,
        "sample_count": len(samples),
        "assignment_sha256": digest.hexdigest(),
        "aligned": aligned and len(ordered_sizes) > 1,
    }


def _finite(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _sanitize_mapping(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        return {}
    result: dict[str, Any] = {}
    for key, item in value.items():
        if isinstance(item, dict):
            result[str(key)] = _sanitize_mapping(item)
        elif isinstance(item, list):
            result[str(key)] = [
                _sanitize_mapping(entry) if isinstance(entry, dict) else entry
                for entry in item
            ]
        elif isinstance(item, (str, int, float, bool)) or item is None:
            result[str(key)] = item
        else:
            result[str(key)] = str(item)
    return result


def _unavailable(indication: str, reason: str, root: Path, *, report_present: bool) -> dict[str, Any]:
    return {
        "indication": indication,
        "status": STATUS_UNAVAILABLE,
        "status_label": STATUS_LABELS[STATUS_UNAVAILABLE],
        "available": False,
        "report_present": report_present,
        "scope": "separate_experiment",
        "reason": reason,
        "biological_interpretation": {
            "status": BIOLOGICAL_STATUS,
            "cell_type_labels_provided": False,
            "note": BIOLOGICAL_NOTE,
        },
        "artifacts": {
            "report": report_relative_path(indication),
            "labels": labels_relative_path(indication),
            "input_artifact": None,
            "canonical_checkpoint": None,
        },
        "validation_failures": [reason],
        "limitations": ["No validated clustering result is available for this indication."],
    }


def _build_summary(
    indication: str,
    root: Path,
    report: dict[str, Any],
    report_file: Path,
    labels_file: Path,
    input_file: Path,
    canonical_file: Path | None,
    input_hash: str,
    canonical_hash: str | None,
    output_hash: str,
    inspected: dict[str, Any],
    report_hash: str,
) -> dict[str, Any]:
    validation = report.get("validation") if isinstance(report.get("validation"), dict) else {}
    checks = validation.get("checks") if isinstance(validation.get("checks"), dict) else {}
    metrics = validation.get("metrics") if isinstance(validation.get("metrics"), dict) else {}
    thresholds = validation.get("thresholds") if isinstance(validation.get("thresholds"), dict) else {}
    failures = [str(item) for item in validation.get("failures", [])] if isinstance(validation.get("failures"), list) else []
    warnings: list[str] = []

    determinism = _finite(metrics.get("determinism_ari"))
    stability = _finite(metrics.get("seed_stability_ari"))
    silhouette = _finite(metrics.get("silhouette_score"))
    modularity = _finite(metrics.get("modularity"))
    min_determinism = _finite(thresholds.get("min_determinism_ari")) or DEFAULT_MIN_DETERMINISM_ARI
    min_stability = _finite(thresholds.get("min_stability_ari")) or DEFAULT_MIN_STABILITY_ARI

    if determinism is None or determinism < min_determinism:
        failures.append(f"Same-seed determinism ARI is below {min_determinism}.")
    if stability is None or stability < min_stability:
        failures.append(f"Seed-stability ARI is below {min_stability}.")
    if silhouette is None:
        failures.append("Silhouette score could not be verified.")
    if modularity is None:
        failures.append("Graph modularity could not be verified.")
    if checks.get("graph_present") is not True:
        failures.append("The report does not record a verified neighbor graph.")
    if report.get("reuse") is True and _finite(metrics.get("alternate_backend_stability_ari")) is None:
        warnings.append("No alternate-backend stability ARI is recorded for the reused labels.")
    if silhouette is not None and silhouette <= 0:
        warnings.append(
            "The sampled silhouette score is non-positive; clusters overlap in the 50-component PCA space even though the graph partition is stable."
        )
    subsample_stability = _finite(metrics.get("existing_label_subsample_stability_ari"))
    if report.get("reuse") is True and subsample_stability is not None and subsample_stability < min_stability:
        warnings.append(
            f"Stored labels agree with a 20,000-cell induced-subgraph Leiden rerun at ARI {subsample_stability:.3f}; "
            "this is a subsampling-sensitivity diagnostic, not a validation pass."
        )

    biological = report.get("biological_interpretation") if isinstance(report.get("biological_interpretation"), dict) else {}
    if biological.get("status") != BIOLOGICAL_STATUS or biological.get("cell_type_labels_provided") is not False:
        warnings.append("The report did not explicitly mark biological interpretation as not independently validated; this backend forces that caveat.")

    reported_status = validation.get("status")
    if reported_status == STATUS_VALIDATED:
        status = STATUS_COMPUTED if failures else STATUS_VALIDATED
    else:
        status = STATUS_COMPUTED
        if not failures:
            failures.append("The producer recorded clustering as computed but not validated.")
    clusters = report.get("clusters") if isinstance(report.get("clusters"), dict) else {}
    alignment = report.get("observation_alignment") if isinstance(report.get("observation_alignment"), dict) else {}
    if clusters.get("count") != inspected["cluster_count"]:
        failures.append("The report cluster count does not match the persisted label table.")
        status = STATUS_COMPUTED
    if clusters.get("sizes") != inspected["cluster_sizes"]:
        failures.append("The report cluster sizes do not match the persisted label table.")
        status = STATUS_COMPUTED
    if alignment.get("input_n_obs") != inspected["row_count"]:
        failures.append("The report cell count does not match the persisted label table.")
        status = STATUS_COMPUTED
    if alignment.get("sample_id_count") is not None and alignment.get("sample_id_count") != inspected["sample_count"]:
        failures.append("The report sample count does not match the persisted label table.")
        status = STATUS_COMPUTED

    summary = {
        "indication": indication,
        "status": status,
        "status_label": STATUS_LABELS[status],
        "available": True,
        "report_present": True,
        "scope": "separate_experiment",
        "reason": None,
        "reused_existing_labels": report.get("reuse") is True,
        "existing_cluster_column": report.get("existing_cluster_column"),
        "cluster_count": inspected["cluster_count"],
        "cell_count": inspected["row_count"],
        "sample_count": inspected["sample_count"],
        "cluster_sizes": inspected["cluster_sizes"],
        "cluster_size_summary": inspected["cluster_size_summary"],
        "algorithm": _sanitize_mapping(report.get("algorithm")),
        "graph": _sanitize_mapping(report.get("graph")),
        "parameters": _sanitize_mapping(report.get("parameters")),
        "representation": _sanitize_mapping(report.get("representation")),
        "metrics": _sanitize_mapping(metrics),
        "thresholds": _sanitize_mapping(thresholds),
        "validation_failures": failures,
        "warnings": warnings,
        "biological_interpretation": {
            "status": BIOLOGICAL_STATUS,
            "cell_type_labels_provided": False,
            "note": biological.get("note") if isinstance(biological.get("note"), str) else BIOLOGICAL_NOTE,
        },
        "artifacts": {
            "report": _relative(report_file, root),
            "labels": _relative(labels_file, root),
            "input_artifact": _relative(input_file, root),
            "canonical_checkpoint": _relative(canonical_file, root) if canonical_file else None,
        },
        "hashes": {
            "input_sha256": input_hash,
            "canonical_checkpoint_sha256": canonical_hash,
            "output_sha256": output_hash,
            "assignment_sha256": inspected["assignment_sha256"],
            "report_sha256": report_hash,
        },
        "created_utc": report.get("created_utc"),
        "generator": report.get("generator"),
        "software": _sanitize_mapping(report.get("software")),
        "dataset_accession": report.get("dataset_accession"),
        "limitations": [
            str(item) for item in report.get("limitations", [])
        ] if isinstance(report.get("limitations"), list) else [],
        "metrics_note": validation.get("note"),
    }
    return summary


@lru_cache(maxsize=8)
def _summary_cached(
    indication: str,
    root_value: str,
    report_signature: tuple[int, int] | None,
    labels_signature: tuple[int, int] | None,
    input_value: str | None,
    input_signature: tuple[int, int] | None,
    canonical_value: str | None,
    canonical_signature: tuple[int, int] | None,
) -> dict[str, Any]:
    del report_signature, labels_signature, input_signature, canonical_signature
    root = Path(root_value)
    report_file = report_path(indication, root)
    labels_file = labels_path(indication, root)
    if not report_file.is_file():
        return _unavailable(indication, "No clustering report is available.", root, report_present=False)
    try:
        report = json.loads(report_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return _unavailable(indication, f"The clustering report is unreadable: {exc}", root, report_present=True)
    if not isinstance(report, dict):
        return _unavailable(indication, "The clustering report is not a JSON object.", root, report_present=True)
    if report.get("schema_version") != SCHEMA_VERSION or report.get("generator") != GENERATOR:
        return _unavailable(indication, "The clustering report has an unexpected schema or generator.", root, report_present=True)
    if report.get("indication") != indication:
        return _unavailable(indication, "The clustering report does not match the requested indication.", root, report_present=True)

    if input_value is None:
        return _unavailable(indication, "The clustering report does not identify a safe input artifact path.", root, report_present=True)
    input_file = Path(input_value)
    if canonical_value is not None:
        canonical_file = Path(canonical_value)
    elif isinstance(report.get("canonical_checkpoint"), str):
        canonical_file = _resolve_inside_root(root, report.get("canonical_checkpoint"))
    else:
        canonical_file = None
    if canonical_value is not None and canonical_file is None:
        return _unavailable(indication, "The clustering report identifies an unsafe canonical checkpoint path.", root, report_present=True)

    reported_output = report.get("output_artifact")
    if not isinstance(reported_output, str) or Path(reported_output).name != labels_file.name:
        return _unavailable(indication, "The clustering report does not identify the expected label table.", root, report_present=True)
    if not labels_file.is_file():
        return _unavailable(indication, "The clustering label table is missing.", root, report_present=True)
    if not input_file.is_file():
        return _unavailable(indication, "The clustering input artifact is missing.", root, report_present=True)
    if canonical_file is not None and not canonical_file.is_file():
        return _unavailable(indication, "The canonical clustering checkpoint is missing.", root, report_present=True)

    try:
        input_hash = _sha256(input_file)
        output_hash = _sha256(labels_file)
        report_hash = _sha256(report_file)
        canonical_hash = _sha256(canonical_file) if canonical_file else None
    except OSError as exc:
        return _unavailable(indication, f"A clustering artifact could not be hashed: {exc}", root, report_present=True)

    if report.get("input_sha256") != input_hash:
        return _unavailable(indication, "The clustering input hash does not match the report.", root, report_present=True)
    if report.get("output_sha256") != output_hash:
        return _unavailable(indication, "The clustering label-table hash does not match the report.", root, report_present=True)
    if report.get("canonical_checkpoint_sha256") != canonical_hash:
        return _unavailable(indication, "The canonical checkpoint hash does not match the report.", root, report_present=True)

    if report.get("assignment_sha256") is not None and not isinstance(report.get("assignment_sha256"), str):
        return _unavailable(indication, "The clustering assignment hash is malformed.", root, report_present=True)
    validation = report.get("validation")
    if not isinstance(validation, dict) or validation.get("status") not in {STATUS_VALIDATED, STATUS_COMPUTED}:
        return _unavailable(indication, "The clustering report does not record a recognized validation status.", root, report_present=True)

    try:
        expected_cells = _read_obs_names(input_file)
    except ValueError as exc:
        return _unavailable(indication, str(exc), root, report_present=True)
    try:
        inspected = _inspect_assignments(labels_file, expected_cells)
    except ValueError as exc:
        return _unavailable(indication, str(exc), root, report_present=True)
    if not inspected["aligned"]:
        return _unavailable(indication, "The label table is not aligned one-to-one with the clustering input observations.", root, report_present=True)
    if report.get("assignment_sha256") != inspected["assignment_sha256"]:
        return _unavailable(indication, "The label-table assignment hash does not match the report.", root, report_present=True)

    return _build_summary(
        indication,
        root,
        report,
        report_file,
        labels_file,
        input_file,
        canonical_file,
        input_hash,
        canonical_hash,
        output_hash,
        inspected,
        report_hash,
    )


def get_clustering_summary(indication: str, *, project_root: Path | None = None) -> dict[str, Any]:
    """Return the validated clustering summary for one indication.

    ``status`` is one of ``unavailable``, ``computed_unvalidated``, or
    ``validated_computational``. Biological interpretation is always reported as
    ``not_independently_validated``.
    """
    normalized = normalize_indication(indication)
    assert normalized is not None
    root = Path(project_root) if project_root is not None else PROJECT_ROOT
    report_file = report_path(normalized, root)
    labels_file = labels_path(normalized, root)
    report_signature = _file_signature(report_file)
    labels_signature = _file_signature(labels_file)
    if report_signature is None:
        return _unavailable(normalized, "No clustering report is available.", root, report_present=False)

    try:
        report = json.loads(report_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return _unavailable(normalized, f"The clustering report is unreadable: {exc}", root, report_present=True)
    if not isinstance(report, dict):
        return _unavailable(normalized, "The clustering report is not a JSON object.", root, report_present=True)

    input_file = _resolve_inside_root(root, report.get("input_artifact"))
    canonical_file = _resolve_inside_root(root, report.get("canonical_checkpoint"))
    input_signature = _file_signature(input_file) if input_file else None
    canonical_signature = _file_signature(canonical_file) if canonical_file else None

    try:
        summary = _summary_cached(
            normalized,
            str(root),
            report_signature,
            labels_signature,
            str(input_file) if input_file else None,
            input_signature,
            str(canonical_file) if canonical_file else None,
            canonical_signature,
        )
    except Exception as exc:  # noqa: BLE001 - never turn an unreadable artifact into a PASS
        return _unavailable(normalized, f"Clustering validation failed: {type(exc).__name__}: {exc}", root, report_present=True)
    return copy.deepcopy(summary)


def clear_clustering_cache() -> None:
    """Clear validation caches; used by tests and after artifact refreshes."""
    _summary_cached.cache_clear()
    _sha256_cached.cache_clear()
