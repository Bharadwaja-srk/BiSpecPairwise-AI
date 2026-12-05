"""Synthetic unit fixtures only; these tests never enter scientific training data."""
from pydantic import ValidationError

from ml.labels import (
    EndpointDefinition,
    LabelOrigin,
    LabelRecord,
    LabelStatus,
    ProvenanceStatus,
    validate_label_payload,
)


ENDPOINT = EndpointDefinition(
    endpoint_name="approved_example",
    endpoint_definition="Synthetic endpoint definition for software validation.",
    scientifically_approved=True,
    approval_reference="synthetic-review-record",
)
REGISTRY = {ENDPOINT.endpoint_name: ENDPOINT}


def accepted_payload(**updates):
    value = {
        "schema_version": "1.0",
        "label_id": "SYNTH-1",
        "target_pair": "B__A",
        "indication": "NSCLC",
        "dataset_id": "GSE131907",
        "label_value": 1,
        "label_status": "ACCEPTED",
        "endpoint_name": ENDPOINT.endpoint_name,
        "endpoint_definition": ENDPOINT.endpoint_definition,
        "evidence_type": "synthetic trial record",
        "evidence_source": "https://example.org/synthetic-evidence",
        "evidence_identifier": "SYNTH-STUDY-1",
        "evidence_date": "2025-01-15",
        "provenance_status": "VERIFIED",
        "scientific_review_status": "APPROVED",
        "scientific_review_reference": "synthetic-review-record",
        "label_origin": "CLINICAL_EVIDENCE",
    }
    value.update(updates)
    return value


def test_valid_label_schema_and_pair_canonicalization():
    label = LabelRecord.model_validate(accepted_payload())
    assert label.target_pair == "A__B"
    assert label.label_status == LabelStatus.ACCEPTED
    assert LabelRecord.model_validate(label.model_dump(mode="json")) == label


def test_schema_is_strict_and_rejects_unknown_fields():
    with __import__("pytest").raises(ValidationError):
        LabelRecord.model_validate(accepted_payload(unexpected="value"))


def test_accepted_label_requires_a_value_but_pending_may_be_unlabelled():
    with __import__("pytest").raises(ValidationError, match="label_value"):
        LabelRecord.model_validate(accepted_payload(label_value=None))
    pending = LabelRecord.model_validate(accepted_payload(
        label_status="PENDING_REVIEW",
        label_value=None,
        scientific_review_status="PENDING_REVIEW",
        scientific_review_reference=None,
    ))
    assert pending.label_value is None


def test_schema_rejects_self_pair_and_bad_status():
    with __import__("pytest").raises(ValidationError, match="self-pair"):
        LabelRecord.model_validate(accepted_payload(target_pair="A__a"))
    with __import__("pytest").raises(ValidationError):
        LabelRecord.model_validate(accepted_payload(label_status="NEGATIVE"))


def test_populated_fields_do_not_bypass_endpoint_and_scientific_review_gate():
    result = validate_label_payload(
        accepted_payload(),
        endpoint_registry={},
        expected_dataset_id="GSE131907",
        expected_indication="NSCLC",
    )
    assert result.structural_valid
    assert not result.provenance_valid
    assert not result.eligible_for_pairwise
    assert any("unknown" in issue for issue in result.issues)
    assert any("scientific owner review" in issue for issue in result.issues) is False


def test_missing_provenance_unknown_endpoint_date_conflict_and_dataset_mismatch():
    missing = validate_label_payload(
        accepted_payload(evidence_source=None, evidence_identifier=None, endpoint_definition=None),
        endpoint_registry=REGISTRY,
    )
    assert missing.structural_valid
    assert not missing.eligible_for_pairwise
    assert any("missing required provenance" in issue for issue in missing.issues)

    unknown = validate_label_payload(accepted_payload(endpoint_name="unregistered"), endpoint_registry=REGISTRY)
    assert any("unknown" in issue for issue in unknown.issues)

    invalid_date = validate_label_payload(accepted_payload(evidence_date="2025-02"), endpoint_registry=REGISTRY)
    assert any("full ISO date" in issue for issue in invalid_date.issues)

    conflict = validate_label_payload(
        accepted_payload(conflicting_evidence=True, provenance_status=ProvenanceStatus.CONFLICTING),
        endpoint_registry=REGISTRY,
    )
    assert any("conflicting evidence" in issue for issue in conflict.issues)

    mismatch = validate_label_payload(
        accepted_payload(indication="PDAC"),
        endpoint_registry=REGISTRY,
    )
    assert any("inconsistent" in issue for issue in mismatch.issues)


def test_expression_derived_label_is_not_clinical_endpoint_evidence():
    result = validate_label_payload(
        accepted_payload(label_origin=LabelOrigin.EXPRESSION_DERIVED),
        endpoint_registry=REGISTRY,
    )
    assert any("expression-derived" in issue for issue in result.issues)
