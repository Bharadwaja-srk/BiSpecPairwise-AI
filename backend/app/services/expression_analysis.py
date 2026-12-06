"""Read-only descriptive expression analyses from project artifacts.

Persisted patient-level summaries are used where validated artifacts exist.
PDAC and HNSCC calculations read only selected genes from backed AnnData and
never rewrite an input matrix or invoke ML code.
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import io
import json
import math
import tarfile
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterable

from app.schemas.expression_analysis import (
    ExpressionAnalysisResponse,
    PatientExpressionRecord,
    TargetExpressionMeasurement,
    DatasetGeneCoverageResponse,
    UnavailableAnalysis,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATASET_ACCESSIONS = {
    "NSCLC": "GSE131907",
    "PDAC": "GSE205013",
    "HNSCC": "GSE164690",
    "HCC": "GSE156625",
}
EXPRESSION_UNIT = "mean per-cell natural-log1p expression after library-size normalization to 10,000"
PDAC_EXPRESSION_ARTIFACT = "data/processed/experiments/pdac_200k.h5ad"
PDAC_SOURCE_ARCHIVE = "data/raw/GSE205013_RAW.tar"
HNSCC_CANONICAL_ARTIFACT = "data/processed/hnscc.h5ad"
HNSCC_RAW_ARTIFACT = "data/processed/hnscc_leiden.h5ad"
HNSCC_QC_ARTIFACT = "data/processed/qc_hnscc.json"
HNSCC_JOIN_ARTIFACT = "data/processed/qc_hnscc_leiden.json"
HCC_RAW_COUNT_ARTIFACT = "data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad"
HCC_RAW_RECONSTRUCTION_REPORT = "data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_reconstruction_report.json"
HCC_CANONICAL_PREPROCESSING_ARTIFACT = "data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad"
CANDIDATE_TARGET_CATALOGUE = "docs/target_universe/target_universe_draft_v3.csv"


class ExpressionAnalysisError(Exception):
    def __init__(self, status_code: int, code: str, message: str):
        super().__init__(message)
        self.status_code = status_code
        self.code = code


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


@lru_cache(maxsize=16)
def _sha256_for_file_state(path_string: str, size_bytes: int, modified_ns: int) -> str:
    """Hash a versioned matrix once per observed file state, invalidating replacements."""
    del size_bytes, modified_ns  # included in the cache key
    return _sha256(Path(path_string))


def _verified_file_sha256(path: Path) -> str:
    stat = path.stat()
    return _sha256_for_file_state(str(path.resolve()), stat.st_size, stat.st_mtime_ns)


def _read_json(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ExpressionAnalysisError(503, "analysis_artifact_unavailable", f"Could not read versioned artifact: {path.name}") from exc


def _read_csv(path: Path) -> list[dict[str, str]]:
    try:
        with path.open("r", newline="", encoding="utf-8-sig") as handle:
            return list(csv.DictReader(handle))
    except OSError as exc:
        raise ExpressionAnalysisError(503, "analysis_artifact_unavailable", f"Could not read versioned artifact: {path.name}") from exc


def _number(value: Any) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _pair_key(target1: str, target2: str) -> tuple[str, str]:
    return tuple(sorted((target1.strip().upper(), target2.strip().upper())))


def _manifest_path(root: Path, relative_path: str) -> Path:
    """Resolve manifest paths written on Windows on POSIX containers too."""
    return root / Path(relative_path.replace("\\", "/"))


def _unavailable_response(indication: str, target1: str, target2: str, reason: str) -> ExpressionAnalysisResponse:
    blockers = [UnavailableAnalysis(analysis=name, reason=reason) for name in ("expression", "coexpression", "tumor_reference")]
    return ExpressionAnalysisResponse(
        status="unavailable", readiness_status="blocked", indication=indication,
        dataset_accession=DATASET_ACCESSIONS[indication], target1=target1, target2=target2,
        population_context="No source-validated analytical population is available for this indication.",
        expression_unit=EXPRESSION_UNIT, biological_group_unit="patient or source patient group",
        biological_group_count=0, specimen_count=0, source_specimen_count=None,
        excluded_specimen_count=None, available_analyses=[],
        unavailable_analyses=blockers, provenance={}, patient_records=[], limitations=[reason],
    )


def _load_nsclc(root: Path, target1: str, target2: str) -> ExpressionAnalysisResponse:
    feature_path = root / "data/features/nsclc_v2/nsclc_feature_store_v2.json"
    manifest_path = root / "data/processed/nsclc_v2/processing_manifest.json"
    crosswalk_path = root / "data/processed/nsclc_v2/specimen_patient_crosswalk.csv"
    store = _read_json(feature_path)
    manifest = _read_json(manifest_path)
    crosswalk = _read_csv(crosswalk_path)
    expected_crosswalk_hash = manifest.get("source", {}).get("crosswalk_sha256")
    if not expected_crosswalk_hash or _sha256(crosswalk_path) != expected_crosswalk_hash:
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "NSCLC specimen crosswalk failed its recorded SHA-256 check.")
    if store.get("expression_matrix_sha256") != manifest.get("source", {}).get("output_sha256"):
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "NSCLC feature store and processing manifest disagree on the expression matrix hash.")
    sample_ids = [str(row.get("sample_id", "")).strip() for row in crosswalk]
    if not sample_ids or any(not value for value in sample_ids) or len(sample_ids) != len(set(sample_ids)):
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "NSCLC specimen crosswalk contains missing or duplicate specimen identifiers.")
    matrix_relative = manifest.get("source", {}).get("output_path")
    if not matrix_relative or not _manifest_path(root, str(matrix_relative)).is_file():
        raise ExpressionAnalysisError(503, "analysis_artifact_unavailable", "The NSCLC versioned expression matrix referenced by the manifest is unavailable.")
    matrix_path = _manifest_path(root, str(matrix_relative))
    expected_matrix_hash = str(manifest.get("source", {}).get("output_sha256", "")).strip().lower()
    if len(expected_matrix_hash) != 64:
        raise ExpressionAnalysisError(
            503,
            "analysis_provenance_mismatch",
            "The NSCLC processing manifest does not contain a valid matrix SHA-256.",
        )
    try:
        actual_matrix_hash = _verified_file_sha256(matrix_path)
    except OSError as exc:
        raise ExpressionAnalysisError(
            503,
            "analysis_artifact_unavailable",
            "The NSCLC versioned expression matrix could not be read for its integrity check.",
        ) from exc
    if actual_matrix_hash != expected_matrix_hash:
        raise ExpressionAnalysisError(
            503,
            "analysis_provenance_mismatch",
            "The NSCLC versioned expression matrix failed its recorded SHA-256 check.",
        )

    crosswalk_by_sample = {row["sample_id"]: row for row in crosswalk}
    pair = _pair_key(target1, target2)
    row = next((item for item in store.get("rows", []) if _pair_key(item.get("target1", ""), item.get("target2", "")) == pair), None)
    if row is None:
        raise ExpressionAnalysisError(404, "pair_measurements_unavailable", "This target pair is not present in the versioned NSCLC patient feature artifact; no on-demand matrix calculation was performed.")

    stored_genes = (str(row["target1"]).upper(), str(row["target2"]).upper())
    records: list[PatientExpressionRecord] = []
    for patient in row.get("patient_features", []):
        patient_id = str(patient.get("patient_id", ""))
        tumor_sample = str(patient.get("tumor_specimen", ""))
        sample_meta = crosswalk_by_sample.get(tumor_sample)
        if not patient_id or not sample_meta or sample_meta.get("patient_id") != patient_id or sample_meta.get("tissue_origin") != "tLung":
            raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "An NSCLC patient feature does not match its tumor specimen in the verified crosswalk.")
        values = patient.get("features", {})
        target_values = [
            _number(values.get("target_activity_1")),
            _number(values.get("target_activity_2")),
        ]
        missing = [gene for gene, value in zip(stored_genes, target_values) if value is None]
        double_positive = _number(values.get("double_positive"))
        if double_positive is None:
            missing.append("coexpression_fraction")
        tumor_geo = str(patient.get("tumor_geo_accession", ""))
        reference_specimens: list[str] = []
        reference_geo: list[str] = []
        if patient.get("normal_matched"):
            normal = crosswalk_by_sample.get(str(patient.get("normal_specimen", "")))
            if not normal or normal.get("patient_id") != patient_id or normal.get("tissue_origin") != "nLung":
                raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "An NSCLC matched-normal record does not match its specimen crosswalk.")
            reference_specimens = [str(patient["normal_specimen"])]
            reference_geo = [str(patient.get("normal_geo_accession", normal.get("geo_accession", "")))]
        records.append(PatientExpressionRecord(
            biological_group_id=patient_id, tumor_specimens=[tumor_sample], reference_specimens=reference_specimens,
            tumor_geo_accessions=[tumor_geo] if tumor_geo else [], reference_geo_accessions=reference_geo,
            tumor_cell_count=int(patient.get("tumor_cells", 0)), reference_cell_count=int(patient.get("normal_cells", 0)) if patient.get("normal_matched") else None,
            target_expression=[TargetExpressionMeasurement(gene=gene, tumor_mean_log1p=value) for gene, value in zip(stored_genes, target_values)],
            coexpression_fraction=double_positive, missing_measurements=missing,
        ))
    if not records:
        raise ExpressionAnalysisError(503, "analysis_artifact_incomplete", "The NSCLC pair artifact contains no patient-level measurements.")

    feature_hash = _sha256(feature_path)
    provenance = {
        "feature_artifact": "data/features/nsclc_v2/nsclc_feature_store_v2.json",
        "feature_artifact_sha256": feature_hash,
        "expression_matrix": str(matrix_relative).replace("\\", "/"),
        "expression_matrix_sha256_recorded": str(manifest["source"]["output_sha256"]),
        "specimen_patient_crosswalk": "data/processed/nsclc_v2/specimen_patient_crosswalk.csv",
        "crosswalk_sha256_verified": expected_crosswalk_hash,
        "normalization": str(store.get("expression_scale", "")),
        "feature_store_version": str(store.get("version", "")),
    }
    return ExpressionAnalysisResponse(
        status="available", readiness_status="review_required", indication="NSCLC", dataset_accession="GSE131907",
        target1=stored_genes[0], target2=stored_genes[1],
        population_context="All cells from Sample_Origin=tLung per patient; mixed tumor microenvironment, not malignant-cell-specific. No cell-type subset is asserted.",
        expression_unit=EXPRESSION_UNIT,
        coexpression_definition="Fraction of tLung-origin cells in the patient's tumor specimen with both log1p-normalized target values > 0 (detection threshold 0).",
        biological_group_unit="source patient_id; matched specimens remain within patient",
        biological_group_count=len(records), specimen_count=len({s for r in records for s in r.tumor_specimens + r.reference_specimens}),
        source_specimen_count=len(crosswalk),
        excluded_specimen_count=len(crosswalk) - len({s for r in records for s in r.tumor_specimens + r.reference_specimens}),
        available_analyses=["expression", "coexpression"],
        unavailable_analyses=[UnavailableAnalysis(analysis="tumor_reference", reason="The persisted patient feature artifact retains a combined safety proxy, not the two gene-specific matched-normal means needed to reconstruct separate transcript contrasts. The proxy is not exposed or interpreted as safety.")],
        provenance=provenance, patient_records=records,
        limitations=["NSCLC remains REVIEW_REQUIRED: the broad tLung mask is source-labeled but cell identities were not independently marker-validated.", "Expression and co-expression describe captured RNA only; they do not establish protein abundance, antibody engagement, efficacy, synergy, or safety.", "The feature artifact supports only its persisted target pairs; no on-demand expression computation is performed."],
    )


def _validate_hcc_raw_count_artifact(root: Path, adata: Any) -> tuple[str, dict[str, Any]]:
    """Verify the all-gene HCC raw-count reconstruction before reading values."""
    path = root / HCC_RAW_COUNT_ARTIFACT
    if not path.is_file():
        raise ExpressionAnalysisError(503, "analysis_artifact_unavailable", f"The HCC all-gene raw-count artifact is unavailable at {HCC_RAW_COUNT_ARTIFACT}.")
    report = _read_json(root / HCC_RAW_RECONSTRUCTION_REPORT)
    output = report.get("output") or {}
    recorded_path = str(output.get("path") or "").replace("\\", "/").strip()
    if report.get("status") != "success" or recorded_path != HCC_RAW_COUNT_ARTIFACT:
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "The HCC raw-count reconstruction report does not describe the configured all-gene artifact.")
    expected_hash = str(output.get("sha256") or "").strip().lower()
    if len(expected_hash) != 64:
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "The HCC raw-count reconstruction report does not contain a valid SHA-256.")
    recorded_shape = output.get("shape_cells_by_genes")
    try:
        shape = tuple(int(value) for value in recorded_shape) if recorded_shape is not None else ()
    except (TypeError, ValueError):
        shape = ()
    if shape != tuple(int(value) for value in adata.shape):
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "The HCC raw-count artifact shape does not match its reconstruction report.")
    try:
        actual_hash = _verified_file_sha256(path)
    except OSError as exc:
        raise ExpressionAnalysisError(503, "analysis_artifact_unavailable", "The HCC raw-count artifact could not be read for its integrity check.") from exc
    if actual_hash != expected_hash:
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "The HCC raw-count artifact failed its recorded SHA-256 check.")
    return actual_hash, report


def _hcc_observation_arrays(adata: Any) -> tuple[Any, Any, Any, list[str], dict[str, tuple[str, str]]]:
    """Read only verified HCC patient, specimen and tissue labels from obs."""
    import numpy as np

    required = ("patientno", "patient_tumorsection", "NormalvsTumor")
    missing = [name for name in required if name not in adata.obs]
    if missing:
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", f"HCC raw-count metadata is missing required observation columns: {', '.join(missing)}.")
    obs = adata.obs[list(required)]
    if obs.isna().any().any():
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HCC patient, specimen or tissue labels contain missing values.")
    patient = obs["patientno"].astype(str).str.strip().to_numpy()
    specimen = obs["patient_tumorsection"].astype(str).str.strip().to_numpy()
    tissue = obs["NormalvsTumor"].astype(str).str.strip().to_numpy()
    if (patient == "").any() or (specimen == "").any() or (tissue == "").any():
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HCC patient, specimen or tissue labels contain blank values.")
    if not set(tissue).issubset({"T", "N"}):
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HCC NormalvsTumor labels contain unsupported values.")

    specimen_meta: dict[str, tuple[str, str]] = {}
    for specimen_id, patient_id, tissue_label in zip(specimen, patient, tissue):
        previous = specimen_meta.get(specimen_id)
        current = (patient_id, tissue_label)
        if previous is not None and previous != current:
            raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", f"HCC specimen {specimen_id} maps to conflicting patient or tissue labels.")
        specimen_meta[specimen_id] = current

    patients = sorted({value for value in patient.tolist() if value != "HN1"})
    if not patients:
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HCC raw-count metadata contains no patient groups after excluding HN1.")
    for patient_id in patients:
        has_tumor = bool(np.any((patient == patient_id) & (tissue == "T")))
        has_reference = bool(np.any((patient == patient_id) & (tissue == "N")))
        if not has_tumor or not has_reference:
            raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", f"HCC patient group {patient_id} lacks a tumor or matched adjacent-normal specimen.")
    if "HN1" in set(patient.tolist()) and np.any((patient == "HN1") & (tissue != "N")):
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HCC HN1 is an unpaired healthy donor and must not carry tumor labels.")
    return patient, specimen, tissue, patients, specimen_meta


def _resolve_hcc_expression_gene_indices(
    adata: Any, target_symbols: tuple[str, str],
) -> tuple[list[int], dict[str, str]]:
    """Resolve exact HCC gene symbols without aliases or cross-gene fallback."""
    import numpy as np

    if "gene_symbol" not in adata.var:
        raise ExpressionAnalysisError(503, "analysis_artifact_invalid", "The HCC raw-count artifact lacks the required var.gene_symbol annotations.")
    raw_symbols = adata.var["gene_symbol"]
    if raw_symbols.isna().any():
        raise ExpressionAnalysisError(503, "analysis_artifact_invalid", "The HCC raw-count artifact contains missing gene symbols.")
    symbols = raw_symbols.astype(str).str.strip().str.upper().to_numpy()
    if (symbols == "").any():
        raise ExpressionAnalysisError(503, "analysis_artifact_invalid", "The HCC raw-count artifact contains blank gene symbols.")

    indices: list[int] = []
    gene_mapping: dict[str, str] = {}
    missing: list[str] = []
    ambiguous: dict[str, list[str]] = {}
    for symbol in target_symbols:
        matches = np.flatnonzero(symbols == symbol)
        if matches.size == 0:
            missing.append(symbol)
        elif matches.size > 1:
            ambiguous[symbol] = [str(adata.var_names[index]) for index in matches]
        else:
            indices.append(int(matches[0]))
            gene_mapping[symbol] = str(adata.var_names[matches[0]])
    if missing:
        noun = "symbol" if len(missing) == 1 else "symbols"
        raise ExpressionAnalysisError(
            422,
            "gene_not_available",
            f"The HCC all-gene raw-count artifact does not contain the exact gene {noun} {', '.join(missing)}. No synonym or other gene was substituted.",
        )
    if ambiguous:
        details = "; ".join(f"{symbol}={','.join(ids)}" for symbol, ids in ambiguous.items())
        raise ExpressionAnalysisError(422, "gene_ambiguous", f"The HCC raw-count artifact maps an ambiguous gene symbol to multiple features: {details}. No feature was selected.")
    return indices, gene_mapping


def _load_hcc(root: Path, target1: str, target2: str) -> ExpressionAnalysisResponse:
    """Calculate HCC expression and same-cell RNA co-detection from raw counts."""
    import numpy as np
    import anndata as ad

    target_symbols = (target1, target2)
    path = root / HCC_RAW_COUNT_ARTIFACT
    if not path.is_file():
        raise ExpressionAnalysisError(503, "analysis_artifact_unavailable", f"The HCC expression artifact is unavailable at {HCC_RAW_COUNT_ARTIFACT}.")
    try:
        adata = ad.read_h5ad(path, backed="r")
    except (OSError, ValueError) as exc:
        raise ExpressionAnalysisError(503, "analysis_artifact_unavailable", "Could not open the HCC all-gene raw-count artifact in read-only mode.") from exc
    try:
        artifact_hash, _report = _validate_hcc_raw_count_artifact(root, adata)
        patient, specimen, tissue, patients, specimen_meta = _hcc_observation_arrays(adata)
        gene_indices, gene_mapping = _resolve_hcc_expression_gene_indices(adata, target_symbols)

        patient_index = {patient_id: index for index, patient_id in enumerate(patients)}
        patient_codes = np.asarray([patient_index.get(value, -1) for value in patient], dtype=np.int64)
        usable = patient_codes >= 0
        tumor_mask = tissue == "T"
        normal_mask = tissue == "N"
        value_sums = np.zeros((len(patients), len(target_symbols), 2), dtype=np.float64)
        cell_counts = np.zeros((len(patients), 2), dtype=np.int64)
        coexpression_counts = np.zeros(len(patients), dtype=np.int64)

        # Backed sparse column selections can require substantial temporary
        # reads. Bound each materialized selection to 4,096 cells, as for the
        # existing PDAC/HNSCC on-demand path.
        chunk_size = 4096
        for start in range(0, int(adata.n_obs), chunk_size):
            stop = min(start + chunk_size, int(adata.n_obs))
            raw_block = adata.X[start:stop]
            if hasattr(raw_block, "to_memory"):
                raw_block = raw_block.to_memory()
            totals = np.asarray(raw_block.sum(axis=1), dtype=np.float64).reshape(-1)
            selected = _dense_gene_matrix(raw_block[:, gene_indices])
            if not np.isfinite(selected).all() or (selected < 0).any():
                raise ExpressionAnalysisError(503, "analysis_artifact_invalid", "HCC selected gene values contain non-finite or negative entries.")
            if not np.isclose(selected, np.rint(selected), atol=1e-6).all():
                raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HCC selected expression values are not integer-like raw counts; normalization was stopped.")
            chunk_usable = usable[start:stop]
            invalid_totals = chunk_usable & (~np.isfinite(totals) | (totals <= 0))
            if invalid_totals.any():
                raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HCC usable cells contain non-positive or non-finite library sizes.")
            valid = chunk_usable & np.isfinite(totals) & (totals > 0)
            normalized = np.zeros_like(selected, dtype=np.float64)
            normalized[valid] = np.log1p(selected[valid] * (10000.0 / totals[valid, None]))
            tumor = tumor_mask[start:stop] & valid
            normal = normal_mask[start:stop] & valid
            chunk_codes = patient_codes[start:stop]
            np.add.at(value_sums[:, :, 0], chunk_codes[tumor], normalized[tumor])
            np.add.at(value_sums[:, :, 1], chunk_codes[normal], normalized[normal])
            cell_counts[:, 0] += np.bincount(chunk_codes[tumor], minlength=len(patients))
            cell_counts[:, 1] += np.bincount(chunk_codes[normal], minlength=len(patients))
            both_detected = (selected[:, 0] > 0) & (selected[:, 1] > 0) & tumor
            coexpression_counts += np.bincount(chunk_codes[both_detected], minlength=len(patients))

        records: list[PatientExpressionRecord] = []
        used_specimens: set[str] = set()
        for index, patient_id in enumerate(patients):
            tumor_cells = int(cell_counts[index, 0])
            reference_cells = int(cell_counts[index, 1])
            if tumor_cells <= 0 or reference_cells <= 0:
                raise ExpressionAnalysisError(503, "analysis_artifact_incomplete", f"HCC patient group {patient_id} has no usable tumor or adjacent-normal cells.")
            tumor_means = value_sums[index, :, 0] / tumor_cells
            reference_means = value_sums[index, :, 1] / reference_cells
            tumor_specimens = sorted(
                specimen_id for specimen_id, (group, tissue_label) in specimen_meta.items()
                if group == patient_id and tissue_label == "T"
            )
            reference_specimens = sorted(
                specimen_id for specimen_id, (group, tissue_label) in specimen_meta.items()
                if group == patient_id and tissue_label == "N"
            )
            if not tumor_specimens or not reference_specimens:
                raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", f"HCC patient group {patient_id} lacks verified specimen identifiers for tumor or reference cells.")
            used_specimens.update(tumor_specimens)
            used_specimens.update(reference_specimens)
            records.append(PatientExpressionRecord(
                biological_group_id=patient_id,
                tumor_specimens=tumor_specimens,
                reference_specimens=reference_specimens,
                tumor_cell_count=tumor_cells,
                reference_cell_count=reference_cells,
                target_expression=[
                    TargetExpressionMeasurement(
                        gene=symbol,
                        tumor_mean_log1p=float(tumor_means[gene_index]),
                        reference_mean_log1p=float(reference_means[gene_index]),
                        tumor_minus_reference_log1p=float(tumor_means[gene_index] - reference_means[gene_index]),
                    )
                    for gene_index, symbol in enumerate(target_symbols)
                ],
                coexpression_fraction=float(coexpression_counts[index] / tumor_cells),
                missing_measurements=[],
            ))

        source_specimens = set(str(value) for value in specimen)
        excluded_specimens = source_specimens - used_specimens
        provenance = {
            "expression_artifact": HCC_RAW_COUNT_ARTIFACT,
            "expression_artifact_sha256_verified": artifact_hash,
            "reconstruction_report": HCC_RAW_RECONSTRUCTION_REPORT,
            "expression_matrix": "X (sparse CSR integer UMI counts; verified integer-like at request time)",
            "gene_identifier_format": "var.gene_symbol exact case-insensitive match; no alias or other gene substituted",
            "gene_mapping": "; ".join(f"{symbol}={gene_mapping[symbol]}" for symbol in target_symbols),
            "normalization": "on-demand per-cell library-size scaling to 10,000 followed by natural log1p; library totals derived from bounded raw-count chunks; artifact not rewritten",
            "sample_metadata": "obs.patientno, obs.patient_tumorsection, obs.NormalvsTumor",
            "measurement_levels": "cell-level RNA detection; specimen-level and patient-group arithmetic means of per-cell normalized values",
            "excluded_source_specimens": ", ".join(sorted(excluded_specimens)) or "none",
            "canonical_preprocessing_artifact_not_used": HCC_CANONICAL_PREPROCESSING_ARTIFACT,
            "canonical_preprocessing_reason": "The 2,000-HVG scaled checkpoint retains only a subset of draft target symbols and no raw UMI counts; exact-symbol on-demand measurement and co-detection require the all-gene raw-count reconstruction.",
            "feature_store_used": "false",
        }
        return ExpressionAnalysisResponse(
            status="available",
            readiness_status="review_required",
            indication="HCC",
            dataset_accession="GSE156625",
            target1=target_symbols[0],
            target2=target_symbols[1],
            population_context="All cells in source-labeled NormalvsTumor=T tumor specimens and matched NormalvsTumor=N adjacent-normal specimens from the all-gene raw-count reconstruction; no cell-lineage selection. HN1 healthy donor is excluded from tumor/reference summaries.",
            expression_unit=EXPRESSION_UNIT,
            coexpression_definition="Within each source patient's tumor specimens, fraction of usable cells with both target raw UMI counts > 0 (detection threshold 0). This is cell-level RNA co-detection, not protein co-expression.",
            biological_group_unit="source patientno; multiple specimens/sections remain grouped within source patient; not asserted as independent patients",
            biological_group_count=len(records),
            specimen_count=len(used_specimens),
            source_specimen_count=len(source_specimens),
            excluded_specimen_count=len(excluded_specimens),
            available_analyses=["expression", "coexpression", "tumor_reference"],
            unavailable_analyses=[],
            provenance=provenance,
            patient_records=records,
            group_expression_definition="Per-patient arithmetic mean of per-cell natural-log1p expression after library-size normalization to 10,000, computed separately across all cells in that patient's tumor specimens and matched adjacent-normal specimens; no cell-type selection or imputation.",
            limitations=[
                "HCC remains REVIEW_REQUIRED. Source patient and specimen labels are retained; they are not an independent-patient or malignant-cell validation.",
                "Tumor and adjacent-normal values are specimen-level arithmetic means of cell-level RNA measurements, not clinical safety, efficacy, therapeutic-window, target-approval, or pairwise-ranking evidence.",
                "RNA co-detection is same-cell transcript detection only; it is not protein co-expression, physical interaction, antibody engagement, efficacy, or safety.",
                "The canonical 2,000-HVG preprocessing checkpoint is not used for these measurements because its scaled matrix retains only a subset of draft target symbols and no raw counts; the all-gene raw UMI reconstruction is used without substituting genes.",
                "Draft candidate symbols and pairs remain PROPOSED CANDIDATES — NOT APPROVED. Symbol availability does not establish nonzero expression in every specimen or biological relevance.",
                f"HN1 is a separate healthy donor and is excluded; {len(used_specimens)} of {len(source_specimens)} source specimens are used and {len(excluded_specimens)} is excluded.",
            ],
        )
    except ExpressionAnalysisError:
        raise
    except (ImportError, OSError, ValueError, KeyError, TypeError) as exc:
        raise ExpressionAnalysisError(503, "analysis_artifact_invalid", "Could not safely calculate the requested HCC descriptive expression summary.") from exc
    finally:
        adata.file.close()


@lru_cache(maxsize=4)
def _pdac_symbol_map_cached(
    archive_path: str, size_bytes: int, modified_ns: int,
) -> dict[str, tuple[str, ...]]:
    """Read concordant GEO feature tables; map symbols without altering data."""
    del size_bytes, modified_ns  # included in the cache key
    mapping_path = Path(archive_path)
    try:
        with tarfile.open(mapping_path, mode="r:*") as archive:
            members = [
                member for member in archive.getmembers()
                if Path(member.name).name.lower().endswith("_features.tsv.gz")
            ]
            if len(members) != 27:
                raise ValueError(f"expected 27 PDAC feature tables, found {len(members)}")
            reference: dict[str, tuple[str, ...]] | None = None
            for member in members:
                source = archive.extractfile(member)
                if source is None:
                    raise ValueError(f"could not read feature table {member.name}")
                by_symbol: dict[str, set[str]] = {}
                seen_ids: set[str] = set()
                with gzip.GzipFile(fileobj=source) as compressed:
                    with io.TextIOWrapper(compressed, encoding="utf-8", newline="") as text:
                        for row_number, fields in enumerate(csv.reader(text, delimiter="\t"), 1):
                            if len(fields) < 2 or not fields[0].strip() or not fields[1].strip():
                                raise ValueError(f"invalid feature row {row_number} in {member.name}")
                            gene_id, symbol = fields[0].strip(), fields[1].strip().upper()
                            if gene_id in seen_ids:
                                raise ValueError(f"duplicate gene ID {gene_id} in {member.name}")
                            seen_ids.add(gene_id)
                            feature_type = fields[2].strip() if len(fields) > 2 else "Gene Expression"
                            if feature_type == "Gene Expression":
                                by_symbol.setdefault(symbol, set()).add(gene_id)
                current = {symbol: tuple(sorted(ids)) for symbol, ids in by_symbol.items()}
                if reference is None:
                    reference = current
                elif current != reference:
                    raise ValueError("PDAC GEO feature tables disagree on gene-symbol mapping")
            if not reference:
                raise ValueError("PDAC source feature tables contain no gene-expression features")
            return reference
    except (OSError, tarfile.TarError, EOFError, UnicodeError, gzip.BadGzipFile) as exc:
        raise ExpressionAnalysisError(
            503, "gene_mapping_unavailable", "PDAC gene-symbol mapping could not be read from the verified GEO feature tables."
        ) from exc
    except ValueError as exc:
        raise ExpressionAnalysisError(503, "gene_mapping_unverified", str(exc)) from exc


def _pdac_symbol_map(root: Path) -> dict[str, tuple[str, ...]]:
    path = root / PDAC_SOURCE_ARCHIVE
    if not path.is_file():
        raise ExpressionAnalysisError(503, "gene_mapping_unavailable", "The PDAC GEO feature archive required to map Ensembl IDs to symbols is unavailable.")
    stat = path.stat()
    return _pdac_symbol_map_cached(str(path.resolve()), stat.st_size, stat.st_mtime_ns)


def _candidate_symbols(root: Path) -> list[str]:
    path = root / CANDIDATE_TARGET_CATALOGUE
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames or "gene_symbol" not in reader.fieldnames:
                raise ValueError("The draft candidate catalogue has no gene_symbol column.")
            result: list[str] = []
            seen: set[str] = set()
            for row in reader:
                symbol = str(row.get("gene_symbol") or "").strip().upper()
                if symbol and symbol not in seen:
                    result.append(symbol)
                    seen.add(symbol)
    except OSError as exc:
        raise ExpressionAnalysisError(503, "candidate_registry_unavailable", "The draft target catalogue is unavailable.") from exc
    if not result:
        raise ExpressionAnalysisError(503, "candidate_registry_invalid", "The draft target catalogue contains no gene symbols.")
    return result


def _validate_pdac_artifact(root: Path, adata: Any) -> dict[str, Any]:
    report_path = root / "data/pdac_200k_report.json"
    report = _read_json(report_path)
    expected_shape = (200000, 2000)
    expected_output = root / PDAC_EXPRESSION_ARTIFACT
    output_checkpoint = str(report.get("output_checkpoint") or "").replace("\\", "/")
    if (
        output_checkpoint != PDAC_EXPRESSION_ARTIFACT
        or report.get("selected_cell_count") != expected_shape[0]
        or report.get("hvgs_preserved") != expected_shape[1]
        or report.get("n_samples_selected") != 27
        or tuple(adata.shape) != expected_shape
        or not expected_output.is_file()
        or not {"bspai_normalized", "bspai_hvg", "log1p"}.issubset(set(adata.uns.keys()))
    ):
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "The PDAC canonical checkpoint does not match its recorded normalized 200k/HVG metadata.")
    return report


def _validate_hnscc_artifacts(root: Path, raw_adata: Any) -> dict[str, Any]:
    qc = _read_json(root / HNSCC_QC_ARTIFACT)
    join = _read_json(root / HNSCC_JOIN_ARTIFACT)
    processed_path = root / HNSCC_CANONICAL_ARTIFACT
    if (
        qc.get("dataset") != "hnscc"
        or qc.get("n_obs") != 143441
        or qc.get("n_vars") != 2000
        or tuple(raw_adata.shape) != (143441, 33545)
        or join.get("generator", "").startswith("leiden-map/") is False
        or join.get("mapping", {}).get("mapped_cells") != 143441
        or join.get("mapping", {}).get("sample_mismatches") != 0
        or not processed_path.is_file()
        or "sample" not in raw_adata.obs
    ):
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "The HNSCC raw-count analysis artifact does not match its recorded cell/sample join and processing metadata.")
    try:
        import anndata as ad

        processed = ad.read_h5ad(processed_path, backed="r")
        try:
            if (
                processed.n_obs != raw_adata.n_obs
                or not processed.obs_names.equals(raw_adata.obs_names)
                or not processed.obs["sample"].astype(str).equals(raw_adata.obs["sample"].astype(str))
            ):
                raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HNSCC canonical and raw-count files do not have an identical cell/sample alignment.")
        finally:
            processed.file.close()
    except ExpressionAnalysisError:
        raise
    except (ImportError, OSError, ValueError, KeyError) as exc:
        raise ExpressionAnalysisError(503, "analysis_artifact_unavailable", "Could not verify the HNSCC canonical-to-raw cell/sample alignment.") from exc
    return join


def _resolve_expression_gene_indices(
    indication: str, root: Path, var_names: Iterable[Any], target_symbols: tuple[str, str],
) -> tuple[list[int], dict[str, str]]:
    names = [str(value).strip() for value in var_names]
    indices_by_name: dict[str, list[int]] = {}
    for index, name in enumerate(names):
        indices_by_name.setdefault(name.upper(), []).append(index)
    gene_mapping: dict[str, str] = {}
    result: list[int] = []
    if indication == "PDAC":
        symbol_map = _pdac_symbol_map(root)
        for symbol in target_symbols:
            ids = symbol_map.get(symbol, ())
            if len(ids) != 1:
                why = "ambiguous" if len(ids) > 1 else "not present in the verified GEO feature tables"
                raise ExpressionAnalysisError(422, "target_gene_unavailable", f"{symbol} is {why} for the PDAC expression matrix.")
            matches = indices_by_name.get(ids[0].upper(), [])
            if len(matches) != 1:
                raise ExpressionAnalysisError(422, "target_gene_unavailable", f"{symbol} maps to {ids[0]}, which is not retained in the active 2,000-HVG PDAC checkpoint.")
            gene_mapping[symbol] = ids[0]
            result.append(matches[0])
    else:
        for symbol in target_symbols:
            matches = indices_by_name.get(symbol, [])
            if len(matches) != 1:
                why = "ambiguous" if len(matches) > 1 else "not present in the HNSCC raw-count expression artifact"
                raise ExpressionAnalysisError(422, "target_gene_unavailable", f"{symbol} is {why} in the HNSCC expression artifact.")
            gene_mapping[symbol] = symbol
            result.append(matches[0])
    return result, gene_mapping


def get_dataset_gene_coverage(indication: str, *, project_root: Path | None = None) -> DatasetGeneCoverageResponse:
    """Report draft-candidate symbol presence in the indication's expression matrix."""
    normalized = indication.strip().upper()
    if normalized not in {"PDAC", "HNSCC", "HCC"}:
        raise ExpressionAnalysisError(422, "gene_coverage_not_configured", "Dataset-specific expression gene coverage is currently configured for PDAC, HNSCC and HCC.")
    root = project_root or PROJECT_ROOT
    symbols = _candidate_symbols(root)
    try:
        import anndata as ad

        if normalized == "PDAC":
            relative = PDAC_EXPRESSION_ARTIFACT
        elif normalized == "HCC":
            relative = HCC_RAW_COUNT_ARTIFACT
        else:
            relative = HNSCC_RAW_ARTIFACT
        path = root / relative
        if not path.is_file():
            raise ExpressionAnalysisError(503, "analysis_artifact_unavailable", f"The {normalized} expression artifact is unavailable at {relative}.")
        adata = ad.read_h5ad(path, backed="r")
        try:
            if normalized == "PDAC":
                _validate_pdac_artifact(root, adata)
                symbol_map = _pdac_symbol_map(root)
                retained_ids = {str(value).upper() for value in adata.var_names}
                available: list[str] = []
                unavailable: list[str] = []
                ambiguous: dict[str, list[str]] = {}
                for symbol in symbols:
                    ids = symbol_map.get(symbol, ())
                    if len(ids) > 1:
                        ambiguous[symbol] = list(ids)
                    elif len(ids) == 1 and ids[0].upper() in retained_ids:
                        available.append(symbol)
                    else:
                        unavailable.append(symbol)
                format_label = "Ensembl gene IDs mapped by concordant GEO GSE205013 feature tables"
            elif normalized == "HCC":
                _validate_hcc_raw_count_artifact(root, adata)
                if "gene_symbol" not in adata.var:
                    raise ExpressionAnalysisError(503, "analysis_artifact_invalid", "The HCC raw-count artifact lacks the required var.gene_symbol annotations.")
                counts_by_symbol: dict[str, int] = {}
                ids_by_symbol: dict[str, list[str]] = {}
                for gene_id, symbol in zip(adata.var_names, adata.var["gene_symbol"].astype(str)):
                    key = symbol.strip().upper()
                    counts_by_symbol[key] = counts_by_symbol.get(key, 0) + 1
                    ids_by_symbol.setdefault(key, []).append(str(gene_id))
                available = [symbol for symbol in symbols if counts_by_symbol.get(symbol) == 1]
                ambiguous = {symbol: ids_by_symbol[symbol] for symbol in symbols if counts_by_symbol.get(symbol, 0) > 1}
                unavailable = [symbol for symbol in symbols if symbol not in available and symbol not in ambiguous]
                format_label = "var.gene_symbol exact case-insensitive match; no alias substitution"
            else:
                _validate_hnscc_artifacts(root, adata)
                counts_by_name: dict[str, int] = {}
                for name in adata.var_names:
                    key = str(name).strip().upper()
                    counts_by_name[key] = counts_by_name.get(key, 0) + 1
                available = [symbol for symbol in symbols if counts_by_name.get(symbol) == 1]
                ambiguous = {symbol: [symbol] for symbol in symbols if counts_by_name.get(symbol, 0) > 1}
                unavailable = [symbol for symbol in symbols if symbol not in available and symbol not in ambiguous]
                format_label = "Official-style gene symbols stored directly in var_names; exact match only"
            return DatasetGeneCoverageResponse(
                indication=normalized,
                dataset_accession=DATASET_ACCESSIONS[normalized],
                expression_artifact=relative,
                gene_identifier_format=format_label,
                feature_count=int(adata.n_vars),
                candidate_catalogue=CANDIDATE_TARGET_CATALOGUE,
                candidate_catalogue_status="pending_scientific_approval",
                candidate_count=len(symbols),
                available_count=len(available),
                available_target_symbols=available,
                unavailable_target_symbols=unavailable,
                ambiguous_target_symbols=ambiguous,
                coverage_scope="Gene identifier presence only; this does not establish nonzero expression, cell identity, protein abundance, efficacy, or scientific approval of draft candidates.",
            )
        finally:
            adata.file.close()
    except ExpressionAnalysisError:
        raise
    except (ImportError, OSError, ValueError, KeyError, tarfile.TarError) as exc:
        raise ExpressionAnalysisError(503, "gene_coverage_unavailable", f"Could not validate {normalized} gene coverage against the configured expression artifacts.") from exc


def _dense_gene_matrix(matrix: Any) -> Any:
    """Materialize only a bounded row chunk of the selected two genes."""
    if hasattr(matrix, "to_memory"):
        matrix = matrix.to_memory()
    if hasattr(matrix, "toarray"):
        matrix = matrix.toarray()
    import numpy as np

    values = np.asarray(matrix, dtype=np.float64)
    if values.ndim != 2 or values.shape[1] != 2:
        raise ExpressionAnalysisError(503, "analysis_artifact_invalid", "The selected target-expression slice has an unexpected shape.")
    return values


def _load_on_demand_expression(
    indication: str, root: Path, target1: str, target2: str,
) -> ExpressionAnalysisResponse:
    import numpy as np
    import anndata as ad

    target_symbols = (target1, target2)
    relative = PDAC_EXPRESSION_ARTIFACT if indication == "PDAC" else HNSCC_RAW_ARTIFACT
    path = root / relative
    if not path.is_file():
        raise ExpressionAnalysisError(503, "analysis_artifact_unavailable", f"The {indication} expression artifact is unavailable at {relative}.")
    try:
        adata = ad.read_h5ad(path, backed="r")
    except (OSError, ValueError) as exc:
        raise ExpressionAnalysisError(503, "analysis_artifact_unavailable", f"Could not open the {indication} expression artifact in read-only mode.") from exc
    try:
        if indication == "PDAC":
            report = _validate_pdac_artifact(root, adata)
            group_column = "sample_id"
            batch_column = "sample"
            if group_column not in adata.obs or batch_column not in adata.obs:
                raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "PDAC sample_id or processing-batch metadata is missing from the canonical checkpoint.")
            expected_samples = set((report.get("sample_counts") or {}).keys())
            if adata.obs[group_column].isna().any() or adata.obs[batch_column].isna().any():
                raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "PDAC sample or processing-batch metadata contains missing values.")
            group_values = adata.obs[group_column].astype(str)
            if (group_values.str.strip() == "").any() or set(group_values.unique()) != expected_samples:
                raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "PDAC sample IDs do not match the experiment report's sample crosswalk.")
            batch_values = adata.obs[batch_column].astype(str)
            metadata_label = "processing_batch"
            unit = "GEO sample_id / study sample; not asserted as an independent patient"
            record_label = "GEO sample"
            count_label = "Source samples"
            mean_label = "Sample mean"
            expression_unit = EXPRESSION_UNIT
            population_context = "All cells in each sample_id group of the 200,000-cell, 2,000-HVG PDAC checkpoint. Per-sample tissue/site/treatment and validated cell-type masks are not attached, so this is not a tumor-cell-specific estimate."
            unavailable_reference = "GSE205013 local records do not provide a verified healthy/adjacent normal-pancreas reference or a tumor/reference mask. Liver-metastasis and processing-batch labels are not substituted as normal tissue."
            normalization = "Existing canonical X values; source pipeline records per-cell normalize_total(target_sum=10000) followed by log1p before HVG selection."
        else:
            join = _validate_hnscc_artifacts(root, adata)
            group_column = "sample"
            batch_column = None
            if adata.obs[group_column].isna().any():
                raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HNSCC GEO library IDs contain missing values.")
            group_values = adata.obs[group_column].astype(str)
            if (group_values.str.strip() == "").any():
                raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HNSCC GEO library IDs contain missing values.")
            if not adata.var_names.is_unique:
                raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HNSCC raw-count var_names are not unique gene symbols.")
            batch_values = None
            metadata_label = None
            unit = "GEO library/sample; multiple libraries may derive from one case and are not independent-patient counts"
            record_label = "GEO library"
            count_label = "Source libraries"
            mean_label = "Library mean"
            expression_unit = "mean per-cell log1p expression after on-demand library-size normalization to 10,000 from raw UMI counts"
            population_context = "All cells grouped by the source `sample` library ID from the full-gene HNSCC count artifact. Library/fraction labels are not attached to these observations, and the cohort includes PBL and tumor-derived fractions; these summaries are not tumor-specific."
            unavailable_reference = "The HNSCC cohort has no verified normal head-and-neck tissue mask/reference in the local matrix. Peripheral-blood libraries are not substituted as normal head-and-neck tissue."
            normalization = "Read-only selected-gene transform: raw count / per-cell sum across all genes * 10000, then log1p; row sums were derived from bounded raw-count chunks, and no artifact was rewritten."
            if join.get("mapping", {}).get("n_samples") != int(group_values.nunique()):
                raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HNSCC source library IDs disagree with the verified cell-to-sample join report.")

        gene_indices, gene_mapping = _resolve_expression_gene_indices(indication, root, adata.var_names, target_symbols)
        groups = group_values.to_numpy(dtype=str)
        unique_groups, group_codes = np.unique(groups, return_inverse=True)
        group_value_sums = np.zeros((len(unique_groups), 2), dtype=np.float64)
        group_cell_counts = np.zeros(len(unique_groups), dtype=np.int64)
        group_coexpression_counts = np.zeros(len(unique_groups), dtype=np.int64)
        metadata_by_group: dict[str, dict[str, str]] = {}
        if batch_values is not None and metadata_label:
            batches = batch_values.to_numpy(dtype=str)
            for code, group in enumerate(unique_groups):
                values = sorted(set(batches[group_codes == code]))
                if len(values) != 1:
                    raise ExpressionAnalysisError(409, "sample_metadata_conflict", f"PDAC {group} maps to multiple processing batch labels.")
                metadata_by_group[str(group)] = {metadata_label: values[0]}

        # Backed sparse column selections can require substantial temporary
        # reads. Bound each materialized selection to 4,096 cells.
        chunk_size = 4096
        for start in range(0, int(adata.n_obs), chunk_size):
            stop = min(start + chunk_size, int(adata.n_obs))
            if indication == "HNSCC":
                raw_block = adata.X[start:stop]
                if hasattr(raw_block, "to_memory"):
                    raw_block = raw_block.to_memory()
                chunk_totals = np.asarray(raw_block.sum(axis=1), dtype=np.float64).reshape(-1)
                selected = _dense_gene_matrix(raw_block[:, gene_indices])
            else:
                selected = _dense_gene_matrix(adata.X[start:stop, gene_indices])
            if not np.isfinite(selected).all() or (selected < 0).any():
                raise ExpressionAnalysisError(503, "analysis_artifact_invalid", f"{indication} selected gene values contain non-finite or negative entries.")
            if indication == "HNSCC":
                if not np.isclose(selected, np.rint(selected), atol=1e-6).all():
                    raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HNSCC selected expression values are not integer-like raw counts; normalization was stopped.")
                raw_counts = selected
                valid = np.isfinite(chunk_totals) & (chunk_totals > 0)
                selected = np.zeros_like(raw_counts)
                selected[valid] = np.log1p(raw_counts[valid] * (10000.0 / chunk_totals[valid, None]))
                coexpressing = (raw_counts[:, 0] > 0) & (raw_counts[:, 1] > 0)
            else:
                valid = np.ones(stop - start, dtype=bool)
                coexpressing = (selected[:, 0] > 0) & (selected[:, 1] > 0)
            chunk_group_codes = group_codes[start:stop]
            valid_codes = chunk_group_codes[valid]
            np.add.at(group_value_sums, valid_codes, selected[valid])
            group_cell_counts += np.bincount(valid_codes, minlength=len(unique_groups))
            group_coexpression_counts += np.bincount(
                valid_codes[coexpressing[valid]], minlength=len(unique_groups),
            )

        records: list[PatientExpressionRecord] = []
        for code, group in enumerate(unique_groups):
            usable = int(group_cell_counts[code])
            if usable == 0:
                continue
            group_means = group_value_sums[code] / usable
            coexpression_fraction = float(group_coexpression_counts[code] / usable)
            records.append(PatientExpressionRecord(
                biological_group_id=str(group),
                source_sample_ids=[str(group)],
                source_metadata=metadata_by_group.get(str(group), {}),
                group_cell_count=usable,
                excluded_cell_count=int(np.count_nonzero(group_codes == code)) - usable,
                target_expression=[
                    TargetExpressionMeasurement(gene=symbol, group_mean_log1p=float(group_means[index]))
                    for index, symbol in enumerate(target_symbols)
                ],
                coexpression_fraction=coexpression_fraction,
            ))
        if not records:
            raise ExpressionAnalysisError(503, "analysis_artifact_incomplete", f"No usable {indication} source sample groups remained after expression validation.")
        archive_stat = (root / PDAC_SOURCE_ARCHIVE).stat() if indication == "PDAC" else None
        provenance = {
            "expression_artifact": relative,
            "expression_matrix": "X",
            "expression_artifact_file_size_bytes": str(path.stat().st_size),
            "normalization": normalization,
            "gene_mapping": "; ".join(f"{symbol}={gene_mapping[symbol]}" for symbol in target_symbols),
            "dataset_metadata": "data/pdac_200k_report.json" if indication == "PDAC" else f"{HNSCC_QC_ARTIFACT}; {HNSCC_JOIN_ARTIFACT}",
            "feature_store_used": "false",
        }
        if archive_stat is not None:
            provenance["gene_mapping_source"] = f"{PDAC_SOURCE_ARCHIVE} ({archive_stat.st_size} bytes; 27 concordant feature tables)"
        if indication == "HNSCC":
            provenance["canonical_sample_metadata_artifact"] = HNSCC_CANONICAL_ARTIFACT
            provenance["canonical_to_raw_cell_sample_alignment"] = "verified against obs_names and sample IDs at request time"
        return ExpressionAnalysisResponse(
            status="available",
            readiness_status="review_required",
            indication=indication,
            dataset_accession=DATASET_ACCESSIONS[indication],
            target1=target_symbols[0],
            target2=target_symbols[1],
            population_context=population_context,
            expression_unit=expression_unit,
            coexpression_definition="Within each source sample/library, fraction of usable cells with both target transcript counts/normalized values > 0; this is RNA co-detection, not protein co-expression or a therapeutic response.",
            biological_group_unit=unit,
            biological_group_count=len(records),
            group_record_label=record_label,
            record_count_label=count_label,
            group_mean_label=mean_label,
            group_expression_definition="Arithmetic mean of per-cell stored/log1p-normalized expression within each source sample/library; groups are not asserted to be independent patients.",
            specimen_count=len(records),
            source_specimen_count=None,
            excluded_specimen_count=None,
            available_analyses=["expression", "coexpression"],
            unavailable_analyses=[UnavailableAnalysis(analysis="tumor_reference", reason=unavailable_reference)],
            provenance=provenance,
            patient_records=records,
            limitations=[
                f"{indication} remains under scientific review. These are descriptive source-sample/library summaries and do not establish patient independence, malignant-cell identity, protein abundance, efficacy, or safety.",
                "The candidate target catalogue is a draft pending scientific approval; symbol availability is not target approval or evidence of nonzero expression in every group.",
                unavailable_reference,
            ],
        )
    except ExpressionAnalysisError:
        raise
    except (ImportError, OSError, ValueError, KeyError, TypeError) as exc:
        raise ExpressionAnalysisError(503, "analysis_artifact_invalid", f"Could not safely calculate the requested {indication} descriptive expression summary.") from exc
    finally:
        adata.file.close()


@lru_cache(maxsize=1)
def _blocked_dataset_reasons() -> dict[str, str]:
    return {
        "PDAC": "PDAC is BLOCKED for expression analysis: the local source lacks a reviewed sample/tissue/treatment manifest and validated biological cell annotations. Gene presence in source feature metadata does not establish measured expression; no patient-level measurement is exposed.",
        "HNSCC": "HNSCC is BLOCKED for expression analysis: the active legacy feature input has an unresolved expression-scale mismatch and unvalidated Leiden populations. Peripheral-blood libraries are not tumor or normal head-and-neck tissue; no patient-level measurement is exposed.",
    }


def get_expression_analysis(indication: str, target1: str, target2: str, *, project_root: Path | None = None) -> ExpressionAnalysisResponse:
    """Return provenance-checked descriptive values for a supported target pair."""
    indication = indication.strip().upper()
    target1, target2 = target1.strip().upper(), target2.strip().upper()
    if indication not in DATASET_ACCESSIONS:
        raise ExpressionAnalysisError(422, "invalid_indication", "Indication must be one of NSCLC, PDAC, HNSCC, or HCC.")
    if not target1 or not target2 or target1 == target2:
        raise ExpressionAnalysisError(422, "invalid_target_pair", "Target symbols must be non-empty and identify different genes.")
    root = project_root or PROJECT_ROOT
    if indication == "NSCLC":
        return _load_nsclc(root, target1, target2)
    if indication == "HCC":
        return _load_hcc(root, target1, target2)
    if indication in {"PDAC", "HNSCC"}:
        return _load_on_demand_expression(indication, root, target1, target2)
    return _unavailable_response(indication, target1, target2, _blocked_dataset_reasons()[indication])
