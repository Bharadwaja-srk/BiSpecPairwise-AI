"""Read-only verification and summary generator for Task 10D.123.

Reconciles docs/target_universe/curated_label_proposal_v2.json (30 remediated
records), docs/target_universe/curated_label_proposal_v1.json (28 baseline
records), Task 10D.119 checks, NSCLC v2.3 endpoint assessment, and all feature
stores without approving endpoints, assigning labels, modifying source files,
or authorizing model training.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ml.data.feature_contract import load_feature_store, sha256_file  # noqa: E402
from ml.labels.independence import audit_independence  # noqa: E402
from ml.labels.provenance import validate_label_payload  # noqa: E402
from ml.labels.schema import LabelRecord  # noqa: E402
from ml.training.readiness import evaluate_repository_readiness  # noqa: E402


V2_PROPOSAL_PATH = REPO_ROOT / "docs/target_universe/curated_label_proposal_v2.json"
V1_PROPOSAL_PATH = REPO_ROOT / "docs/target_universe/curated_label_proposal_v1.json"
NSCLC_ENDPOINT_PATH = REPO_ROOT / "data/training/nsclc_v2_3/endpoint_assessment.json"
NSCLC_COMPARISONS_PATH = REPO_ROOT / "data/training/nsclc_v2_3/pairwise_comparisons.csv"
CHECKS_119_PATH = REPO_ROOT / "docs/task_10d_119_metadata_remediation_checks.json"

FEATURE_STORE_CONFIG = {
    "NSCLC": (
        REPO_ROOT / "data/features/nsclc_v2/nsclc_feature_store_v2.json",
        "NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — HUMAN REVIEW PENDING (Task 10D.84)",
    ),
    "HCC": (
        REPO_ROOT / "data/processed/hcc_v2/feature_store.json",
        "PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING (Task 10D.76 / 10D.103)",
    ),
    "HNSCC": (
        REPO_ROOT / "data/precomputed_features_hnscc.json",
        "PARTIALLY BIOLOGICALLY SUPPORTED — BROAD-LINEAGE ONLY — HUMAN REVIEW PENDING (Task 10D.87 / 10D.109)",
    ),
    "PDAC": (
        REPO_ROOT / "data/precomputed_features_pdac.json",
        "OUT OF SCOPE FOR BIOLOGICAL VALIDATION (Task 10D.66)",
    ),
}

UNIVERSE_EXCLUSION_TOKENS = ("outside 63-universe", "outside universe", "outside the stated universe")


def _classify_v2_disposition_tier(
    label_record: dict[str, Any],
    evidence_review: dict[str, Any],
) -> tuple[str, str]:
    status = str(label_record.get("label_status") or "")
    indication = str(label_record.get("indication") or "").upper()
    outcome_flag = str(evidence_review.get("reports_actual_outcome") or "").strip().lower()

    if status == "REJECTED":
        return "Tier R (REJECTED — exclude, never coerce to negative)", "REJECTED"
    if indication == "PDAC":
        return "Tier D (PENDING_REVIEW — out of current biological scope)", "PENDING_REVIEW"
    if outcome_flag.startswith("yes") or outcome_flag.startswith("partial"):
        return "Tier A (PENDING_REVIEW — outcome-bearing; endpoint & ISO/primary provenance needed)", "PENDING_REVIEW"
    return "Tier B (PENDING_REVIEW — maturity/disposition/registry only; no harmonized efficacy outcome)", "PENDING_REVIEW"


def _summarize_feature_stores() -> dict[str, Any]:
    out: dict[str, Any] = {}
    for indication, (path, bio_status) in FEATURE_STORE_CONFIG.items():
        if not path.is_file():
            out[indication] = {
                "path": path.relative_to(REPO_ROOT).as_posix(),
                "exists": False,
                "complete_pairs": 0,
                "incomplete_pairs": 0,
                "complete_pair_ids": [],
                "training_ready": False,
                "biological_validation_status": bio_status,
            }
            continue
        snap = load_feature_store(
            path,
            indication=indication,
            biological_validation_status=bio_status,
        )
        out[indication] = {
            "path": path.relative_to(REPO_ROOT).as_posix(),
            "sha256": snap.sha256,
            "exists": True,
            "version": snap.version,
            "complete_pairs": len(snap.complete_pairs),
            "incomplete_pairs": len(snap.incomplete_pairs),
            "complete_pair_ids": sorted(snap.complete_pairs),
            "incomplete_pair_ids": sorted(snap.incomplete_pairs),
            "training_ready": snap.training_ready,
            "biological_validation_status": bio_status,
            "provenance_issues": list(snap.provenance_issues),
        }
    return out


def build_decision_artifacts(
    *,
    v2_path: Path = V2_PROPOSAL_PATH,
    v1_path: Path = V1_PROPOSAL_PATH,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    v2 = json.loads(v2_path.read_text(encoding="utf-8"))
    v1 = json.loads(v1_path.read_text(encoding="utf-8")) if v1_path.is_file() else {}
    endpoint_assess = json.loads(NSCLC_ENDPOINT_PATH.read_text(encoding="utf-8")) if NSCLC_ENDPOINT_PATH.is_file() else {}

    comp_rows = 0
    if NSCLC_COMPARISONS_PATH.is_file():
        with NSCLC_COMPARISONS_PATH.open("r", encoding="utf-8", newline="") as handle:
            comp_rows = sum(1 for _ in csv.DictReader(handle))

    store_summaries = _summarize_feature_stores()
    complete_pairs_by_ind = {
        ind: set(info["complete_pair_ids"]) for ind, info in store_summaries.items()
    }

    records_raw = v2.get("candidate_records") or []
    validated_models: list[LabelRecord] = []
    matrix_rows: list[dict[str, Any]] = []

    tier_counts: Counter[str] = Counter()
    status_counts: Counter[str] = Counter()
    indication_status_counts: dict[str, Counter[str]] = {}
    pair_multiplicity: Counter[tuple[str, str]] = Counter()

    for idx, item in enumerate(records_raw, start=1):
        lr = item["label_record"]
        er = item.get("evidence_review") or {}
        sm = lr.get("source_metadata") or {}

        val = validate_label_payload(lr, endpoint_registry={})
        if val.record is not None:
            validated_models.append(val.record)

        ind = str(lr["indication"])
        pair = str(lr["target_pair"])
        status = str(lr["label_status"])
        status_counts[status] += 1
        indication_status_counts.setdefault(ind, Counter())[status] += 1
        pair_multiplicity[(ind, pair)] += 1

        tier_label, required_disposition = _classify_v2_disposition_tier(lr, er)
        tier_counts[tier_label] += 1

        missing_fields: list[str] = []
        for field_name in ("endpoint_name", "endpoint_definition", "evidence_date", "evidence_identifier", "study_group_id", "patient_group_id"):
            if not lr.get(field_name):
                missing_fields.append(field_name)
        if lr.get("provenance_status") != "VERIFIED":
            missing_fields.append("provenance_status!=VERIFIED")
        if lr.get("scientific_review_status") != "APPROVED":
            missing_fields.append("scientific_review_status!=APPROVED")
        if lr.get("label_value") is None:
            missing_fields.append("label_value=null")

        feature_attached_complete = pair in complete_pairs_by_ind.get(ind, set())
        store_info = store_summaries.get(ind, {})
        feature_gap = "none (11 finite; biological/review blocked)" if feature_attached_complete else (
            "no PDAC feature store" if not store_info.get("exists")
            else ("pair missing or incomplete safety_score in HNSCC" if ind == "HNSCC" else "pair absent from indication feature store")
        )

        matrix_rows.append(
            {
                "v2_index": f"{idx:02d}",
                "label_id": lr["label_id"],
                "indication": ind,
                "dataset_id": lr["dataset_id"],
                "target_pair": pair,
                "program": str(sm.get("program") or ""),
                "current_label_status": status,
                "required_disposition_until_owner_decision": required_disposition,
                "disposition_tier": tier_label,
                "label_value": "null" if lr.get("label_value") is None else str(lr.get("label_value")),
                "endpoint_name": lr.get("endpoint_name") or "null",
                "evidence_type": lr.get("evidence_type") or "null",
                "evidence_identifier": lr.get("evidence_identifier") or "null",
                "evidence_date": lr.get("evidence_date") or "null",
                "study_group_id": lr.get("study_group_id") or "null",
                "patient_group_id": lr.get("patient_group_id") or "null",
                "reports_actual_outcome": str(er.get("reports_actual_outcome") or ""),
                "source_endpoint_context": str(er.get("source_endpoint") or ""),
                "provenance_valid": str(val.provenance_valid).lower(),
                "pairwise_eligible": str(val.eligible_for_pairwise).lower(),
                "feature_store_complete_pair": str(feature_attached_complete).lower(),
                "feature_gap": feature_gap,
                "missing_provenance_and_governance_gaps": "; ".join(missing_fields),
                "exclusion_reason": str(lr.get("exclusion_reason") or ""),
                "owner_action_required": str(er.get("reason") or er.get("limitations") or ""),
            }
        )

    ind_report = audit_independence(validated_models)
    repo_readiness = evaluate_repository_readiness(REPO_ROOT)

    repeated_pairs = [
        {"indication": ind, "target_pair": pair, "record_count": count}
        for (ind, pair), count in sorted(pair_multiplicity.items())
        if count > 1
    ]

    summary = {
        "task_id": "Task 10D.123",
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "governance_state": {
            "proposal_v2_path": v2_path.relative_to(REPO_ROOT).as_posix(),
            "proposal_v2_sha256": sha256_file(v2_path),
            "proposal_v1_path": v1_path.relative_to(REPO_ROOT).as_posix() if v1_path.is_file() else None,
            "proposal_v1_sha256": sha256_file(v1_path) if v1_path.is_file() else None,
            "proposal_status": v2.get("status"),
            "scientific_endpoint_registry": v2.get("scientific_endpoint_registry"),
            "nsclc_endpoint_decision": endpoint_assess.get("decision"),
            "nsclc_pairwise_comparison_rows": comp_rows,
            "repository_readiness_verdict": repo_readiness.get("verdict"),
            "repository_training_authorized": repo_readiness.get("training_authorized"),
            "note_readiness_script_path_check": "evaluate_repository_readiness currently inspects curated_label_proposal_v1.json (0/28 accepted) while curated_label_proposal_v2.json supersedes v1 with 0/30 accepted.",
        },
        "v2_counts": {
            "total_records": len(matrix_rows),
            "v1_source_records": len(v1.get("candidate_records") or []),
            "status_counts": dict(sorted(status_counts.items())),
            "tier_counts": dict(sorted(tier_counts.items())),
            "by_indication": {
                ind: {k: int(v) for k, v in sorted(c.items())}
                for ind, c in sorted(indication_status_counts.items())
            },
            "non_null_label_values": sum(1 for item in records_raw if item["label_record"].get("label_value") is not None),
            "records_with_endpoint_name": sum(1 for item in records_raw if item["label_record"].get("endpoint_name")),
            "records_with_evidence_type": sum(1 for item in records_raw if item["label_record"].get("evidence_type")),
            "records_with_evidence_identifier": sum(1 for item in records_raw if item["label_record"].get("evidence_identifier")),
            "records_with_exact_iso_date": sum(1 for item in records_raw if item["label_record"].get("evidence_date")),
            "records_with_study_group_id": sum(1 for item in records_raw if item["label_record"].get("study_group_id")),
            "records_with_patient_group_id": sum(1 for item in records_raw if item["label_record"].get("patient_group_id")),
            "provenance_valid_count": sum(1 for row in matrix_rows if row["provenance_valid"] == "true"),
            "pairwise_eligible_count": sum(1 for row in matrix_rows if row["pairwise_eligible"] == "true"),
            "feature_store_complete_pair_count": sum(1 for row in matrix_rows if row["feature_store_complete_pair"] == "true"),
            "repeated_indication_pair_groups": repeated_pairs,
        },
        "independence_audit_v2": {
            "ready_for_independent_evaluation": ind_report.ready_for_independent_evaluation,
            "duplicate_label_ids": list(ind_report.duplicate_label_ids),
            "duplicate_pair_observations": [list(x) for x in ind_report.duplicate_pair_observations],
            "train_test_overlaps": list(ind_report.train_test_overlaps),
            "issues": list(ind_report.issues),
            "warnings": list(ind_report.warnings),
        },
        "feature_stores": store_summaries,
    }
    return summary, matrix_rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Task 10D.123 endpoint & label decision package verification")
    parser.add_argument(
        "--out-json",
        type=Path,
        default=REPO_ROOT / "docs/task_10d_123_decision_summary.json",
    )
    parser.add_argument(
        "--out-csv",
        type=Path,
        default=REPO_ROOT / "docs/task_10d_123_record_disposition_matrix.csv",
    )
    args = parser.parse_args()

    summary, matrix_rows = build_decision_artifacts()
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(matrix_rows[0].keys())
    with args.out_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(matrix_rows)

    print(
        f"Verified {summary['v2_counts']['total_records']} v2 records -> "
        f"{args.out_csv} & {args.out_json} (accepted={summary['v2_counts']['status_counts'].get('ACCEPTED', 0)})",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
