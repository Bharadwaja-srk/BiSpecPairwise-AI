"""Synthetic comparison and leakage fixtures; not scientific training records."""
from ml.labels import (
    ComparisonDirection,
    EndpointDefinition,
    LabelOrigin,
    LabelRecord,
    LabelStatus,
    PairwiseComparisonRecord,
    ProvenanceStatus,
    audit_independence,
    validate_comparison_collection,
    validate_pairwise_comparison,
)


ENDPOINT = EndpointDefinition(
    endpoint_name="synthetic_endpoint",
    endpoint_definition="Synthetic endpoint definition for unit tests.",
    scientifically_approved=True,
    approval_reference="synthetic-only",
)
REGISTRY = {ENDPOINT.endpoint_name: ENDPOINT}


def label(label_id, pair, value, **updates):
    data = {
        "label_id": label_id,
        "target_pair": pair,
        "indication": "NSCLC",
        "dataset_id": "GSE131907",
        "label_value": value,
        "label_status": LabelStatus.ACCEPTED,
        "endpoint_name": ENDPOINT.endpoint_name,
        "endpoint_definition": ENDPOINT.endpoint_definition,
        "evidence_type": "synthetic trial record",
        "evidence_source": f"https://example.org/{label_id}",
        "evidence_identifier": f"SYNTH-{label_id}",
        "evidence_date": "2025-01-15",
        "provenance_status": ProvenanceStatus.VERIFIED,
        "scientific_review_status": "APPROVED",
        "scientific_review_reference": "synthetic-only",
        "label_origin": LabelOrigin.CLINICAL_EVIDENCE,
        "patient_group_id": f"PAT-{label_id}",
        "study_group_id": f"STUDY-{label_id}",
    }
    data.update(updates)
    return LabelRecord(**data)


def comparison(a, b, direction, **updates):
    data = {
        "comparison_id": f"CMP-{a}-{b}",
        "label_id_a": a,
        "label_id_b": b,
        "endpoint_name": ENDPOINT.endpoint_name,
        "endpoint_definition": ENDPOINT.endpoint_definition,
        "direction": direction,
        "label_status": LabelStatus.ACCEPTED,
    }
    data.update(updates)
    return PairwiseComparisonRecord(**data)


def test_accepted_comparison_requires_compatible_endpoint_and_correct_direction():
    a = label("A1", "EGFR__MET", 2)
    b = label("B1", "CD274__CTLA4", 1)
    good = validate_pairwise_comparison(
        a, b, comparison("A1", "B1", ComparisonDirection.A_GREATER_THAN_B),
        endpoint_registry=REGISTRY,
    )
    assert good.accepted

    wrong = validate_pairwise_comparison(
        a, b, comparison("A1", "B1", ComparisonDirection.A_LESS_THAN_B),
        endpoint_registry=REGISTRY,
    )
    assert not wrong.accepted
    assert any("conflicts" in issue for issue in wrong.issues)


def test_pairwise_record_json_round_trip_preserves_source_id_arrays():
    record = comparison("A1", "B1", ComparisonDirection.A_GREATER_THAN_B,
                        evidence_source_ids=("PMID:1", "NCT12345678"))
    assert PairwiseComparisonRecord.model_validate(record.model_dump(mode="json")) == record


def test_equal_values_are_uncertain_and_never_artificially_ordered():
    a = label("A1", "EGFR__MET", 1)
    b = label("B1", "CD274__CTLA4", 1)
    result = validate_pairwise_comparison(
        a, b, comparison("A1", "B1", ComparisonDirection.EQUAL),
        endpoint_registry=REGISTRY,
    )
    assert result.label_status == LabelStatus.UNCERTAIN
    assert not result.accepted


def test_incompatible_endpoint_indication_dataset_and_pending_labels_block_comparison():
    a = label("A1", "EGFR__MET", 2)
    b = label("B1", "CD274__CTLA4", 1, endpoint_name="other", endpoint_definition="different")
    result = validate_pairwise_comparison(
        a, b, comparison("A1", "B1", ComparisonDirection.A_GREATER_THAN_B),
        endpoint_registry=REGISTRY,
    )
    assert not result.accepted
    assert any("same endpoint" in issue for issue in result.issues)
    assert any("definitions" in issue for issue in result.issues)

    pending = label("P1", "EGFR__MET", None, label_status=LabelStatus.PENDING_REVIEW)
    result2 = validate_pairwise_comparison(
        pending, a, comparison("P1", "A1", ComparisonDirection.A_GREATER_THAN_B),
        endpoint_registry=REGISTRY,
    )
    assert not result2.accepted

    other = label("O1", "EGFR__MET", 3, dataset_id="GSE205013", indication="PDAC")
    result3 = validate_pairwise_comparison(
        a, other, comparison("A1", "O1", ComparisonDirection.A_LESS_THAN_B),
        endpoint_registry=REGISTRY,
    )
    assert any("different datasets" in issue for issue in result3.issues)
    assert any("different indications" in issue for issue in result3.issues)


def test_conflicting_evidence_blocks_comparison():
    a = label("A1", "EGFR__MET", 2, conflicting_evidence=True)
    b = label("B1", "CD274__CTLA4", 1)
    result = validate_pairwise_comparison(
        a, b, comparison("A1", "B1", ComparisonDirection.A_GREATER_THAN_B),
        endpoint_registry=REGISTRY,
    )
    assert not result.accepted
    assert any("conflicting evidence" in issue for issue in result.issues)


def test_duplicate_comparison_ids_and_reversed_pair_records_are_detected():
    first = comparison("A1", "B1", ComparisonDirection.A_GREATER_THAN_B)
    reverse = comparison("B1", "A1", ComparisonDirection.A_LESS_THAN_B)
    duplicate_id = comparison("A1", "B1", ComparisonDirection.A_GREATER_THAN_B)
    result = validate_comparison_collection([first, reverse, duplicate_id])
    assert result.duplicate_comparison_ids == (first.comparison_id,)
    assert result.duplicate_comparison_keys


def test_independence_audit_flags_duplicate_labels_pairs_groups_and_shared_sources():
    first = label(
        "A1", "EGFR__MET", 2,
        patient_group_id="PAT-SHARED",
        study_group_id="STUDY-SHARED",
        evidence_identifier="NCT-SHARED",
    )
    second = label(
        "A1", "EGFR__MET", 1,
        patient_group_id="PAT-SHARED",
        study_group_id="STUDY-SHARED",
        evidence_identifier="NCT-SHARED",
    )
    report = audit_independence([first, second])
    assert report.duplicate_label_ids == ("A1",)
    assert report.duplicate_pair_observations
    assert any("patient group" in warning for warning in report.warnings)
    assert any("study group" in warning for warning in report.warnings)
    assert any("evidence source" in warning for warning in report.warnings)
    assert not report.ready_for_independent_evaluation


def test_missing_patient_and_study_group_warn_and_train_test_overlap_detects_leakage():
    first = label("A1", "EGFR__MET", 2, patient_group_id=None, study_group_id="STUDY-X")
    second = label("B1", "CD274__CTLA4", 1, patient_group_id=None, study_group_id="STUDY-X")
    report = audit_independence(
        [first, second],
        split_assignments={"A1": "train", "B1": "test"},
    )
    assert any("no patient_group_id" in warning for warning in report.warnings)
    assert any("study group" in warning for warning in report.warnings)
    assert any("study_group=STUDY-X overlaps" in issue for issue in report.issues)


def test_feature_derived_label_inputs_are_reported_as_leakage():
    record = label(
        "A1", "EGFR__MET", 1,
        label_origin=LabelOrigin.EXPRESSION_DERIVED,
        label_feature_inputs=("target_activity_1",),
    )
    report = audit_independence([record], predictor_feature_names=("target_activity_1",))
    assert any("derived from expression" in issue for issue in report.issues)
    assert any("predictor feature" in issue for issue in report.issues)
