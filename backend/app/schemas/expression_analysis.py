"""Typed contracts for descriptive, patient-level expression analysis."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


Indication = Literal["NSCLC", "PDAC", "HNSCC", "HCC"]


class ExpressionAnalysisRequest(BaseModel):
    indication: Indication
    target1: str = Field(min_length=1, max_length=50, pattern=r"^[A-Za-z0-9-]+$")
    target2: str = Field(min_length=1, max_length=50, pattern=r"^[A-Za-z0-9-]+$")

    @field_validator("target1", "target2")
    @classmethod
    def normalize_gene_symbol(cls, value: str) -> str:
        return value.strip().upper()

    @model_validator(mode="after")
    def reject_self_pair(self) -> "ExpressionAnalysisRequest":
        if self.target1 == self.target2:
            raise ValueError("target1 and target2 must identify different genes")
        return self


class TargetExpressionMeasurement(BaseModel):
    gene: str
    tumor_mean_log1p: float | None = None
    reference_mean_log1p: float | None = None
    tumor_minus_reference_log1p: float | None = None
    group_mean_log1p: float | None = None


class PatientExpressionRecord(BaseModel):
    biological_group_id: str
    source_sample_ids: list[str] = Field(default_factory=list)
    source_metadata: dict[str, str] = Field(default_factory=dict)
    group_cell_count: int | None = None
    excluded_cell_count: int = 0
    tumor_specimens: list[str] = Field(default_factory=list)
    reference_specimens: list[str] = Field(default_factory=list)
    tumor_geo_accessions: list[str] = Field(default_factory=list)
    reference_geo_accessions: list[str] = Field(default_factory=list)
    tumor_cell_count: int | None = None
    reference_cell_count: int | None = None
    target_expression: list[TargetExpressionMeasurement]
    coexpression_fraction: float | None = Field(default=None, ge=0.0, le=1.0)
    missing_measurements: list[str] = Field(default_factory=list)


class UnavailableAnalysis(BaseModel):
    analysis: Literal["expression", "coexpression", "tumor_reference"]
    reason: str


class ExpressionAnalysisResponse(BaseModel):
    status: Literal["available", "unavailable"]
    readiness_status: Literal["review_required", "blocked"]
    disclaimer: str = "Descriptive biological analysis — not a clinical prediction."
    indication: Indication
    dataset_accession: str
    target1: str
    target2: str
    population_context: str
    expression_unit: str
    coexpression_definition: str | None = None
    biological_group_unit: str
    biological_group_count: int
    group_record_label: str = "Patient group"
    record_count_label: str = "Source specimens"
    group_mean_label: str = "Tumor mean"
    group_expression_definition: str | None = None
    specimen_count: int
    source_specimen_count: int | None = None
    excluded_specimen_count: int | None = None
    available_analyses: list[Literal["expression", "coexpression", "tumor_reference"]]
    unavailable_analyses: list[UnavailableAnalysis]
    provenance: dict[str, str]
    patient_records: list[PatientExpressionRecord] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class DatasetGeneCoverageResponse(BaseModel):
    indication: Indication
    dataset_accession: str
    expression_artifact: str
    gene_identifier_format: str
    feature_count: int
    candidate_catalogue: str
    candidate_catalogue_status: Literal["pending_scientific_approval"]
    candidate_count: int
    available_count: int
    available_target_symbols: list[str]
    unavailable_target_symbols: list[str]
    ambiguous_target_symbols: dict[str, list[str]] = Field(default_factory=dict)
    coverage_scope: str
