"""Structural, provenance and scientific-review assessment for labels."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import PurePosixPath
from typing import Mapping
from urllib.parse import urlparse

from pydantic import ValidationError

from .schema import (
    EndpointDefinition,
    LabelOrigin,
    LabelRecord,
    LabelStatus,
    ProvenanceStatus,
)


DATASET_INDICATIONS = {
    "GSE131907": "NSCLC",
    "GSE156625": "HCC",
    "GSE205013": "PDAC",
    "GSE164690": "HNSCC",
}


@dataclass(frozen=True)
class LabelValidation:
    record: LabelRecord | None
    structural_valid: bool
    provenance_valid: bool
    eligible_for_pairwise: bool
    scientific_review_required: bool
    issues: tuple[str, ...]


def _valid_iso_date(value: str | None) -> bool:
    if not value:
        return False
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        return False
    return parsed.isoformat() == value


def _traceable_source(value: str | None) -> bool:
    if not value:
        return False
    parsed = urlparse(value)
    if parsed.scheme in {"https", "http"} and parsed.netloc:
        return True
    path = PurePosixPath(value)
    return not path.is_absolute() and ".." not in path.parts and bool(path.parts)


def validate_label_payload(
    payload: object,
    *,
    endpoint_registry: Mapping[str, EndpointDefinition] | None = None,
    expected_dataset_id: str | None = None,
    expected_indication: str | None = None,
) -> LabelValidation:
    """Validate schema first, then provenance; never promotes a label status."""
    try:
        record = LabelRecord.model_validate(payload)
    except ValidationError as exc:
        return LabelValidation(
            record=None,
            structural_valid=False,
            provenance_valid=False,
            eligible_for_pairwise=False,
            scientific_review_required=True,
            issues=tuple(str(error.get("msg", "invalid label")) for error in exc.errors()),
        )
    return validate_label_provenance(
        record,
        endpoint_registry=endpoint_registry,
        expected_dataset_id=expected_dataset_id,
        expected_indication=expected_indication,
    )


def validate_label_provenance(
    record: LabelRecord,
    *,
    endpoint_registry: Mapping[str, EndpointDefinition] | None = None,
    expected_dataset_id: str | None = None,
    expected_indication: str | None = None,
) -> LabelValidation:
    """Check traceability and endpoint approval separately from Pydantic structure."""
    issues: list[str] = []
    required = {
        "evidence_type": record.evidence_type,
        "evidence_identifier": record.evidence_identifier,
        "endpoint_name": record.endpoint_name,
        "endpoint_definition": record.endpoint_definition,
        "evidence_date": record.evidence_date,
        "evidence_source": record.evidence_source,
    }
    issues.extend(f"missing required provenance: {name}" for name, value in required.items() if not value)

    if record.evidence_source and not _traceable_source(record.evidence_source):
        issues.append("evidence_source is not a traceable URL or safe relative path")
    if record.evidence_date and not _valid_iso_date(record.evidence_date):
        issues.append("evidence_date must be a full ISO date YYYY-MM-DD")

    if expected_dataset_id and record.dataset_id != expected_dataset_id:
        issues.append("dataset_id does not match the adapter/request context")
    if expected_indication and record.indication.casefold() != expected_indication.casefold():
        issues.append("indication does not match the adapter/request context")
    expected_for_dataset = DATASET_INDICATIONS.get(record.dataset_id)
    if expected_for_dataset and record.indication.upper() != expected_for_dataset:
        issues.append("dataset_id and indication are inconsistent")

    endpoint = (endpoint_registry or {}).get(record.endpoint_name or "")
    if not endpoint:
        if record.endpoint_name:
            issues.append("endpoint_name is unknown or has no registry entry")
    else:
        if endpoint.endpoint_definition.strip() != (record.endpoint_definition or "").strip():
            issues.append("endpoint_definition conflicts with the registered definition")
        if not endpoint.scientifically_approved:
            issues.append("endpoint is not scientifically approved")
        if record.endpoint_definition and endpoint.endpoint_definition.strip() != record.endpoint_definition.strip():
            issues.append("label endpoint definition does not exactly match the approved registry definition")

    if record.provenance_status != ProvenanceStatus.VERIFIED:
        issues.append("provenance_status is not VERIFIED")
    if record.conflicting_evidence or record.provenance_status == ProvenanceStatus.CONFLICTING:
        issues.append("conflicting evidence requires review")
    if record.scientific_review_status != "APPROVED" or not record.scientific_review_reference:
        issues.append("scientific owner review is not approved with a reference")
    if record.label_origin == LabelOrigin.EXPRESSION_DERIVED:
        issues.append("expression-derived labels cannot validate clinical outcomes")
    if record.label_status != LabelStatus.ACCEPTED:
        issues.append(f"label_status is {record.label_status.value}, not ACCEPTED")
    if record.label_value is None:
        issues.append("label_value is unavailable")

    valid = not issues
    return LabelValidation(
        record=record,
        structural_valid=True,
        provenance_valid=valid,
        eligible_for_pairwise=valid,
        scientific_review_required=not valid,
        issues=tuple(dict.fromkeys(issues)),
    )
