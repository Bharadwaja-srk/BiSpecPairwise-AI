"""Verification tests for Task 10D.123 Pairwise Endpoint & Label Decision Package."""
from __future__ import annotations

import csv
import json
from pathlib import Path

from scripts.task_10d_123.build_decision_package_artifacts import (
    REPO_ROOT,
    build_decision_artifacts,
)

V2_PATH = REPO_ROOT / "docs/target_universe/curated_label_proposal_v2.json"
SUMMARY_JSON_PATH = REPO_ROOT / "docs/task_10d_123_decision_summary.json"
MATRIX_CSV_PATH = REPO_ROOT / "docs/task_10d_123_record_disposition_matrix.csv"
PACKAGE_MD_PATH = REPO_ROOT / "docs/task_10d_123_pairwise_endpoint_and_label_decision_package.md"


def test_curated_label_proposal_v2_remains_unapproved_and_null() -> None:
    v2 = json.loads(V2_PATH.read_text(encoding="utf-8"))
    assert v2["status"] == "PROPOSAL_ONLY_NO_ACCEPTED_LABELS"
    assert v2["scientific_endpoint_registry"] == "NONE_APPROVED"
    assert len(v2["candidate_records"]) == 30

    statuses = {}
    for item in v2["candidate_records"]:
        lr = item["label_record"]
        status = lr["label_status"]
        statuses[status] = statuses.get(status, 0) + 1
        assert lr["label_value"] is None
        assert lr["endpoint_name"] is None
        assert lr["endpoint_definition"] is None
        assert lr["scientific_review_status"] == "PENDING_REVIEW"
        assert lr["patient_group_id"] is None
    assert statuses == {"PENDING_REVIEW": 22, "REJECTED": 8}


def test_generated_decision_artifacts_reconcile_live_repository() -> None:
    live_summary, live_rows = build_decision_artifacts()
    saved_summary = json.loads(SUMMARY_JSON_PATH.read_text(encoding="utf-8"))

    assert saved_summary["governance_state"] == live_summary["governance_state"]
    assert saved_summary["v2_counts"] == live_summary["v2_counts"]
    assert saved_summary["independence_audit_v2"] == live_summary["independence_audit_v2"]

    counts = saved_summary["v2_counts"]
    assert counts["total_records"] == 30
    assert counts["v1_source_records"] == 28
    assert counts["status_counts"] == {"PENDING_REVIEW": 22, "REJECTED": 8}
    assert counts["by_indication"] == {
        "HCC": {"PENDING_REVIEW": 4, "REJECTED": 2},
        "HNSCC": {"PENDING_REVIEW": 4},
        "NSCLC": {"PENDING_REVIEW": 12, "REJECTED": 5},
        "PDAC": {"PENDING_REVIEW": 2, "REJECTED": 1},
    }
    assert counts["non_null_label_values"] == 0
    assert counts["records_with_endpoint_name"] == 0
    assert counts["provenance_valid_count"] == 0
    assert counts["pairwise_eligible_count"] == 0
    assert counts["records_with_evidence_type"] == 30
    assert counts["records_with_evidence_identifier"] == 28
    assert counts["records_with_exact_iso_date"] == 2
    assert counts["records_with_study_group_id"] == 24
    assert counts["records_with_patient_group_id"] == 0
    assert counts["feature_store_complete_pair_count"] == 18
    assert len(counts["repeated_indication_pair_groups"]) == 8

    assert saved_summary["governance_state"]["scientific_endpoint_registry"] == "NONE_APPROVED"
    assert saved_summary["governance_state"]["nsclc_endpoint_decision"] == "NO_DEFENSIBLE_PAIRWISE_ENDPOINT"
    assert saved_summary["governance_state"]["nsclc_pairwise_comparison_rows"] == 0
    assert saved_summary["governance_state"]["repository_readiness_verdict"] == "BLOCKED"
    assert saved_summary["governance_state"]["repository_training_authorized"] is False
    assert saved_summary["independence_audit_v2"]["ready_for_independent_evaluation"] is False

    for store in saved_summary["feature_stores"].values():
        assert store["training_ready"] is False

    with MATRIX_CSV_PATH.open("r", encoding="utf-8", newline="") as handle:
        saved_rows = list(csv.DictReader(handle))
    assert saved_rows == live_rows
    assert len(saved_rows) == 30

    rejected_indices = [r["v2_index"] for r in saved_rows if r["required_disposition_until_owner_decision"] == "REJECTED"]
    assert rejected_indices == ["11", "12", "13", "14", "16", "20", "22", "26"]
    for row in saved_rows:
        assert row["provenance_valid"] == "false"
        assert row["pairwise_eligible"] == "false"
        if row["required_disposition_until_owner_decision"] == "REJECTED":
            assert "not a negative clinical label" in row["exclusion_reason"]


def test_decision_package_markdown_has_required_sections_and_paths() -> None:
    text = PACKAGE_MD_PATH.read_text(encoding="utf-8")
    for heading in (
        "## 1. Candidate Prediction Units and Their Limitations",
        "## 2. Candidate Endpoints and Why None Is Currently Approved",
        "## 3. Label Definitions Requiring Scientific Owner Approval",
        "## 4. Evidence and Provenance Gaps Across All `30` v2 Candidates and Feature Stores",
        "## 5. Exact Decisions the Scientific Owner Must Make",
        "## 6. Exact Record Disposition: Pending vs Rejected (`0` Accepted Today)",
    ):
        assert heading in text
    assert "NONE_APPROVED" in text
    assert "NO-GO / BLOCKED" in text
