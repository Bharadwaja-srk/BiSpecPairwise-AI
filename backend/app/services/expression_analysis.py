"""Read-only descriptive expression analyses from versioned project artifacts.

This service deliberately consumes persisted patient-level candidate summaries.
It never opens or rewrites a source AnnData matrix and never invokes ML code.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Any

from app.schemas.expression_analysis import (
    ExpressionAnalysisResponse,
    PatientExpressionRecord,
    TargetExpressionMeasurement,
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


def _load_hcc(root: Path, target1: str, target2: str) -> ExpressionAnalysisResponse:
    base = root / "data/processed/hcc_v2"
    manifest_path = base / "artifact_manifest.json"
    config_path = base / "preprocessing_config.json"
    values_path = base / "patient_safety_values.csv"
    crosswalk_path = base / "sample_patient_crosswalk.csv"
    manifest = _read_json(manifest_path)
    config = _read_json(config_path)
    values_hash = manifest.get("outputs", {}).get("patient_safety_values.csv", {}).get("sha256")
    crosswalk_hash = manifest.get("outputs", {}).get("sample_patient_crosswalk.csv", {}).get("sha256")
    if not values_hash or _sha256(values_path) != values_hash:
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HCC patient expression artifact failed its recorded SHA-256 check.")
    if not crosswalk_hash or _sha256(crosswalk_path) != crosswalk_hash:
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HCC specimen crosswalk failed its recorded SHA-256 check.")
    config_hash = manifest.get("outputs", {}).get("preprocessing_config.json", {}).get("sha256")
    if not config_hash or _sha256(config_path) != config_hash:
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HCC preprocessing configuration failed its recorded SHA-256 check.")

    pair = _pair_key(target1, target2)
    value_rows = [row for row in _read_csv(values_path) if _pair_key(row.get("target1", ""), row.get("target2", "")) == pair]
    if not value_rows:
        raise ExpressionAnalysisError(404, "pair_measurements_unavailable", "This target pair is not present in the versioned HCC patient expression artifact; no on-demand matrix calculation was performed.")
    crosswalk = _read_csv(crosswalk_path)
    specimen_ids = [str(specimen.get("patient_tumorsection", "")).strip() for specimen in crosswalk]
    library_ids = [str(specimen.get("patient_id", "")).strip() for specimen in crosswalk]
    expected_specimens = int(manifest.get("counts", {}).get("specimens", len(crosswalk)))
    if (len(crosswalk) != expected_specimens or any(not value for value in specimen_ids + library_ids)
            or len(specimen_ids) != len(set(specimen_ids)) or len(library_ids) != len(set(library_ids))):
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HCC crosswalk contains missing or duplicate specimen/library identifiers, or does not match the manifest specimen count.")
    groups: dict[str, dict[str, list[dict[str, str]]]] = {}
    for specimen in crosswalk:
        patient = str(specimen.get("patientno", "")).strip()
        tissue = str(specimen.get("NormalvsTumor", "")).strip()
        if not patient or tissue not in {"T", "N"}:
            raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HCC crosswalk has missing patient IDs or unsupported tissue labels.")
        if patient and patient != "HN1" and tissue in {"T", "N"}:
            groups.setdefault(patient, {"T": [], "N": []})[tissue].append(specimen)
    manifest_groups = {str(patient) for patient in config.get("patient_groups", [])}
    paired_groups = {patient for patient, tissues in groups.items() if tissues["T"] and tissues["N"]}
    if manifest_groups != paired_groups:
        raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HCC source patient groups do not match the paired tumor/adjacent-normal groups recorded in preprocessing metadata.")
    patient_rows: dict[str, dict[str, str]] = {}
    for row in value_rows:
        patient = str(row.get("patientno", "")).strip()
        if patient == "HN1" or patient in patient_rows or patient not in groups or not groups[patient]["T"] or not groups[patient]["N"]:
            raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HCC measurements contain a duplicate, healthy-donor, or unpaired patient group.")
        patient_rows[patient] = row

    stored_genes = (str(value_rows[0]["target1"]).upper(), str(value_rows[0]["target2"]).upper())
    records: list[PatientExpressionRecord] = []
    for patient in sorted(patient_rows):
        row = patient_rows[patient]
        row_genes = (str(row.get("target1", "")).upper(), str(row.get("target2", "")).upper())
        if set(row_genes) != set(stored_genes):
            raise ExpressionAnalysisError(503, "analysis_provenance_mismatch", "HCC patient rows disagree on target gene identity.")
        row_values = {
            row_genes[0]: (_number(row.get("expr_tumor_1")), _number(row.get("expr_adjacent_1"))),
            row_genes[1]: (_number(row.get("expr_tumor_2")), _number(row.get("expr_adjacent_2"))),
        }
        tumor_means = [row_values[gene][0] for gene in stored_genes]
        reference_means = [row_values[gene][1] for gene in stored_genes]
        missing = [gene for gene, tumor, ref in zip(stored_genes, tumor_means, reference_means) if tumor is None or ref is None]
        expression = [
            TargetExpressionMeasurement(gene=gene, tumor_mean_log1p=tumor, reference_mean_log1p=ref,
                                         tumor_minus_reference_log1p=(tumor - ref) if tumor is not None and ref is not None else None)
            for gene, tumor, ref in zip(stored_genes, tumor_means, reference_means)
        ]
        records.append(PatientExpressionRecord(
            biological_group_id=patient,
            tumor_specimens=sorted(str(s["patient_tumorsection"]) for s in groups[patient]["T"]),
            reference_specimens=sorted(str(s["patient_tumorsection"]) for s in groups[patient]["N"]),
            tumor_cell_count=int(row["tumor_cells"]), reference_cell_count=int(row["adjacent_normal_cells"]),
            target_expression=expression, missing_measurements=missing,
        ))
    sample_count = len({str(specimen["patient_tumorsection"]) for patient in groups.values() for tissue in ("T", "N") for specimen in patient[tissue]})
    source_sample_count = int(manifest.get("counts", {}).get("specimens", len(crosswalk)))
    provenance = {
        "patient_expression_artifact": "data/processed/hcc_v2/patient_safety_values.csv",
        "patient_expression_artifact_sha256_verified": values_hash,
        "specimen_patient_crosswalk": "data/processed/hcc_v2/sample_patient_crosswalk.csv",
        "crosswalk_sha256_verified": crosswalk_hash,
        "artifact_manifest": "data/processed/hcc_v2/artifact_manifest.json",
        "preprocessing_config_sha256_verified": config_hash,
        "normalization": f"{config.get('normalization', {}).get('method', 'unknown')}; target_sum={config.get('normalization', {}).get('target_sum', 'unknown')}; transform={config.get('normalization', {}).get('transform', 'unknown')}",
        "patient_group_field": "patientno; numeric patient_id is a library-level identifier",
    }
    return ExpressionAnalysisResponse(
        status="available", readiness_status="review_required", indication="HCC", dataset_accession="GSE156625",
        target1=stored_genes[0], target2=stored_genes[1],
        population_context="All cells in source-labeled NormalvsTumor=T or matched N specimens; no cell-lineage selection. HN1 healthy donor is excluded from reference contrasts.",
        expression_unit=EXPRESSION_UNIT, biological_group_unit="source patientno; specimens/sections are grouped within source patient",
        biological_group_count=len(records), specimen_count=sample_count,
        source_specimen_count=source_sample_count,
        excluded_specimen_count=source_sample_count - sample_count,
        available_analyses=["expression", "tumor_reference"],
        unavailable_analyses=[UnavailableAnalysis(analysis="coexpression", reason="The verified patient expression artifact stores per-target tissue means, not same-cell joint detection. The separate pair feature table selects source Louvain clusters and remains under review; it is not substituted here.")],
        provenance=provenance, patient_records=records,
        limitations=["HCC remains REVIEW_REQUIRED. Cell-population/lineage feature candidates have not passed biological review; this view uses the source tissue masks and all cells only.", "Tumor-minus-adjacent-normal values are matched transcript contrasts, not a safety, toxicity, efficacy, or therapeutic-window estimate.", "The ten sparse selected-population pair exclusions remain in the feature artifact and are not imputed; this all-cell tissue expression summary is a distinct estimand.", "HN1 is excluded; it is a separate healthy donor, not matched adjacent normal."],
    )


@lru_cache(maxsize=1)
def _blocked_dataset_reasons() -> dict[str, str]:
    return {
        "PDAC": "PDAC is BLOCKED for expression analysis: patient-level target measurements require verified cell-population annotations and a versioned patient expression artifact. Sample tissue and treatment metadata alone cannot supply these measurements. Gene presence in source feature metadata does not establish measured expression; no patient-level measurement is exposed.",
        "HNSCC": "HNSCC is BLOCKED for expression analysis: the active legacy feature input has an unresolved expression-scale mismatch and unvalidated Leiden populations. Peripheral-blood libraries are not tumor or normal head-and-neck tissue; no patient-level measurement is exposed.",
    }


def get_expression_analysis(indication: str, target1: str, target2: str, *, project_root: Path | None = None) -> ExpressionAnalysisResponse:
    """Return persisted descriptive values for a supported stored target pair."""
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
    return _unavailable_response(indication, target1, target2, _blocked_dataset_reasons()[indication])
