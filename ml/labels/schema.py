"""Versioned, strict clinical-label and comparison records.

These models describe evidence records. They do not decide whether a clinical
endpoint is scientifically valid or create training labels.
"""
from __future__ import annotations

import math
import re
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class LabelStatus(str, Enum):
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    UNCERTAIN = "UNCERTAIN"
    PENDING_REVIEW = "PENDING_REVIEW"


class ProvenanceStatus(str, Enum):
    VERIFIED = "VERIFIED"
    PARTIAL = "PARTIAL"
    UNVERIFIED = "UNVERIFIED"
    CONFLICTING = "CONFLICTING"


class EvidenceQuality(str, Enum):
    HIGH = "HIGH"
    MODERATE = "MODERATE"
    LOW = "LOW"
    NOT_ASSESSED = "NOT_ASSESSED"


class LabelOrigin(str, Enum):
    CLINICAL_EVIDENCE = "CLINICAL_EVIDENCE"
    EXPRESSION_DERIVED = "EXPRESSION_DERIVED"
    UNKNOWN = "UNKNOWN"


class ComparisonDirection(str, Enum):
    A_GREATER_THAN_B = "A_GREATER_THAN_B"
    A_LESS_THAN_B = "A_LESS_THAN_B"
    EQUAL = "EQUAL"


def canonical_target_pair(value: str) -> str:
    if not isinstance(value, str):
        raise ValueError("target_pair must be a string in SYMBOL__SYMBOL form")
    parts = [part.strip().upper() for part in value.split("__")]
    if len(parts) != 2 or not all(parts):
        raise ValueError("target_pair must contain exactly two non-empty symbols separated by __")
    if parts[0] == parts[1]:
        raise ValueError("target_pair cannot be a self-pair")
    if any(not re.fullmatch(r"[A-Z0-9.-]+", part) for part in parts):
        raise ValueError("target_pair contains an invalid target symbol")
    return "__".join(sorted(parts))


class LabelRecord(BaseModel):
    """Strict evidence-backed candidate label record; ACCEPTED still needs review."""

    model_config = ConfigDict(extra="forbid", strict=True)

    schema_version: Literal["1.0"] = "1.0"
    label_id: str = Field(min_length=1)
    target_pair: str
    indication: str = Field(min_length=1)
    dataset_id: str = Field(min_length=1)
    label_value: str | int | float | bool | None = None
    label_status: LabelStatus
    endpoint_name: str | None = None
    endpoint_definition: str | None = None
    evidence_type: str | None = None
    evidence_source: str | None = None
    evidence_identifier: str | None = None
    evidence_date: str | None = None
    provenance_status: ProvenanceStatus = ProvenanceStatus.UNVERIFIED
    evidence_quality: EvidenceQuality | None = None
    patient_group_id: str | None = None
    study_group_id: str | None = None
    exclusion_reason: str | None = None
    conflicting_evidence: bool = False
    conflict_notes: tuple[str, ...] = ()
    scientific_review_status: Literal["PENDING_REVIEW", "APPROVED", "REJECTED"] = "PENDING_REVIEW"
    scientific_review_reference: str | None = None
    label_origin: LabelOrigin = LabelOrigin.UNKNOWN
    label_feature_inputs: tuple[str, ...] = ()
    source_metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("label_status", "provenance_status", "evidence_quality", "label_origin", mode="before")
    @classmethod
    def parse_enum_values(cls, value, info):
        """Accept exact serialized enum values while retaining strict model types."""
        enum_by_field = {
            "label_status": LabelStatus,
            "provenance_status": ProvenanceStatus,
            "evidence_quality": EvidenceQuality,
            "label_origin": LabelOrigin,
        }
        if value is None and info.field_name == "evidence_quality":
            return None
        enum_type = enum_by_field[info.field_name]
        if isinstance(value, enum_type):
            return value
        if isinstance(value, str):
            try:
                return enum_type(value)
            except ValueError:
                return value
        return value

    @field_validator("conflict_notes", "label_feature_inputs", mode="before")
    @classmethod
    def parse_string_sequences(cls, value):
        """Accept JSON arrays for tuple fields without coercing their contents."""
        if isinstance(value, tuple):
            return value
        if isinstance(value, list) and all(isinstance(item, str) for item in value):
            return tuple(value)
        return value

    @field_validator(
        "label_id", "indication", "dataset_id", "endpoint_name",
        "endpoint_definition", "evidence_type", "evidence_source",
        "evidence_identifier", "evidence_date", "patient_group_id",
        "study_group_id", "exclusion_reason", "scientific_review_reference",
        mode="before",
    )
    @classmethod
    def strip_optional_strings(cls, value):
        if value is None:
            return None
        if not isinstance(value, str):
            raise ValueError("value must be a string or null")
        value = value.strip()
        return value or None

    @field_validator("target_pair")
    @classmethod
    def normalize_pair(cls, value: str) -> str:
        return canonical_target_pair(value)

    @field_validator("label_value")
    @classmethod
    def finite_numeric_label(cls, value):
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError("numeric label_value must be finite")
        return value

    @model_validator(mode="after")
    def accepted_label_has_value(self):
        if self.label_status == LabelStatus.ACCEPTED and self.label_value is None:
            raise ValueError("ACCEPTED label requires an explicit label_value")
        if self.label_status == LabelStatus.REJECTED and not self.exclusion_reason:
            raise ValueError("REJECTED label requires an exclusion_reason")
        return self


class EndpointDefinition(BaseModel):
    """Registry entry approved outside this package by a scientific owner."""

    model_config = ConfigDict(extra="forbid", strict=True)

    endpoint_name: str = Field(min_length=1)
    endpoint_definition: str = Field(min_length=1)
    scientifically_approved: bool = False
    approval_reference: str | None = None

    @model_validator(mode="after")
    def approved_endpoint_has_reference(self):
        if self.scientifically_approved and not (self.approval_reference or "").strip():
            raise ValueError("approved endpoint requires an approval_reference")
        return self


class PairwiseComparisonRecord(BaseModel):
    """Recorded comparison request; validation never invents its direction."""

    model_config = ConfigDict(extra="forbid", strict=True)

    schema_version: Literal["1.0"] = "1.0"
    comparison_id: str = Field(min_length=1)
    label_id_a: str = Field(min_length=1)
    label_id_b: str = Field(min_length=1)
    endpoint_name: str | None = None
    endpoint_definition: str | None = None
    direction: ComparisonDirection | None = None
    label_status: LabelStatus = LabelStatus.PENDING_REVIEW
    evidence_source_ids: tuple[str, ...] = ()
    exclusion_reason: str | None = None

    @field_validator("direction", "label_status", mode="before")
    @classmethod
    def parse_enum_values(cls, value, info):
        enum_by_field = {
            "direction": ComparisonDirection,
            "label_status": LabelStatus,
        }
        if value is None and info.field_name == "direction":
            return None
        enum_type = enum_by_field[info.field_name]
        if isinstance(value, enum_type):
            return value
        if isinstance(value, str):
            try:
                return enum_type(value)
            except ValueError:
                return value
        return value

    @field_validator("evidence_source_ids", mode="before")
    @classmethod
    def parse_source_id_sequence(cls, value):
        """Accept serialized string arrays while retaining strict element types."""
        if isinstance(value, tuple):
            return value
        if isinstance(value, list) and all(isinstance(item, str) for item in value):
            return tuple(value)
        return value

    @model_validator(mode="after")
    def distinct_labels(self):
        if self.label_id_a == self.label_id_b:
            raise ValueError("a pairwise comparison requires two distinct label IDs")
        return self
