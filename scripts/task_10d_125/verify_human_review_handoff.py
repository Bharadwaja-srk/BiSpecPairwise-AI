"""Read-only verification of NSCLC & HCC qualified human review handoff packages (Task 10D.125).

Verifies presence, SHA-256 digests, and untouched blankness (zero checked
boxes) of existing operative NSCLC and HCC review packages, reproducibility
scripts/outputs (Task 10D.114 and Task 10D.115), and Task 10D.125 handoff docs.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]

CHECKED_BOX_RE = re.compile(r"\[[xX]\]")
UNCHECKED_BOX_RE = re.compile(r"\[ \]")

NSCLC_FILES = [
    ("decision_anchor", "docs/task_10d_84_nsclc_final_biological_validation_decision.md"),
    ("addendum_index", "docs/task_10d_92_nsclc_human_review_addendum_v1.md"),
    ("operative_questionnaire", "docs/task_10d_92_nsclc_human_review_questionnaire_v2.md"),
    ("operative_blank_template", "docs/task_10d_89_nsclc_reviewer_response_template.md"),
    ("superseded_questionnaire", "docs/task_10d_89_nsclc_human_review_questionnaire.md"),
    ("gap_assessment", "docs/task_10d_98_nsclc_remaining_evidence_gap_assessment.md"),
    ("panel_v2_report", "docs/task_10d_100_nsclc_marker_panel_remediation_report.md"),
    ("panel_v2", "docs/task_10d_100_nsclc_marker_panel_v2.md"),
    ("reassessment", "docs/task_10d_107_nsclc_scientific_evidence_reassessment.md"),
    ("claim_matrix", "docs/task_10d_107_nsclc_claim_evidence_matrix.csv"),
    ("validation_gaps", "docs/task_10d_107_nsclc_remaining_validation_gaps.md"),
    ("package_impl_report", "docs/task_10d_111_nsclc_human_review_package_implementation_report.md"),
    ("patient_level_validation", "docs/task_10d_114_nsclc_patient_level_scientific_validation.md"),
    ("patient_crosswalk_csv", "docs/task_10d_114_nsclc_patient_crosswalk.csv"),
    ("repro_runner", "scripts/task_10d_114/run_all.py"),
    ("repro_verifier", "scripts/task_10d_114/verify_outputs.py"),
    ("handoff_125", "docs/task_10d_125_nsclc_qualified_human_review_handoff.md"),
]

HCC_FILES = [
    ("decision_anchor", "docs/task_10d_86_hcc_final_biological_validation_and_human_review.md"),
    ("marker_panel", "docs/task_10d_73_hcc_marker_panel_v1.md"),
    ("validation_criteria", "docs/task_10d_73_hcc_validation_criteria.md"),
    ("readiness_report", "docs/task_10d_103_hcc_human_review_readiness_report.md"),
    ("operative_questionnaire", "docs/task_10d_103_hcc_human_review_questionnaire.md"),
    ("operative_blank_template", "docs/task_10d_103_hcc_reviewer_response_template.md"),
    ("reassessment", "docs/task_10d_108_hcc_scientific_evidence_reassessment.md"),
    ("claim_matrix", "docs/task_10d_108_hcc_claim_evidence_matrix.csv"),
    ("validation_gaps", "docs/task_10d_108_hcc_remaining_validation_gaps.md"),
    ("prior_handoff_112", "docs/task_10d_112_hcc_human_reviewer_handoff.md"),
    ("gse149614_repro_report", "docs/task_10d_115_hcc_gse149614_reference_reproduction.md"),
    ("repro_gse149614_script", "scripts/task_10d_115/reproduce_gse149614_reference.py"),
    ("repro_local_script", "scripts/task_10d_115/reproduce_hcc_local_concordance.py"),
    ("repro_tests", "tests/feature_engineering/test_hcc_gse149614_reference_repro.py"),
    ("gse149614_metadata", "data/processed/experiments/hcc_reference_gse149614_v1/GSE149614_HCC.metadata.updated.txt.gz"),
    ("gse149614_counts", "data/processed/experiments/hcc_reference_gse149614_v1/GSE149614_HCC.scRNAseq.S71915.count.txt.gz"),
    ("gse149614_summary_json", "data/processed/experiments/hcc_reference_gse149614_v1/gse149614_reproduced_summary.json"),
    ("hcc_local_repro_json", "data/processed/experiments/hcc_reference_gse149614_v1/hcc_local_reproduced_validation.json"),
    ("handoff_125", "docs/task_10d_125_hcc_qualified_human_review_handoff.md"),
]

BLANK_FORMS = [
    "docs/task_10d_89_nsclc_reviewer_response_template.md",
    "docs/task_10d_92_nsclc_human_review_questionnaire_v2.md",
    "docs/task_10d_103_hcc_reviewer_response_template.md",
    "docs/task_10d_103_hcc_human_review_questionnaire.md",
    "docs/task_10d_125_nsclc_qualified_human_review_handoff.md",
    "docs/task_10d_125_hcc_qualified_human_review_handoff.md",
]


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(8 * 1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def _inspect_file_list(specs: list[tuple[str, str]]) -> dict[str, Any]:
    entries: dict[str, Any] = {}
    for role, rel_path in specs:
        full = REPO_ROOT / rel_path
        exists = full.is_file()
        entries[role] = {
            "path": rel_path,
            "exists": exists,
            "bytes": int(full.stat().st_size) if exists else 0,
            "sha256": _sha256(full) if exists else None,
        }
    return entries


def _inspect_blankness(rel_path: str) -> dict[str, Any]:
    full = REPO_ROOT / rel_path
    if not full.is_file():
        return {"path": rel_path, "exists": False, "checked_boxes": None, "unchecked_boxes": None, "blank": False}
    text = full.read_text(encoding="utf-8")
    checked = len(CHECKED_BOX_RE.findall(text))
    unchecked = len(UNCHECKED_BOX_RE.findall(text))
    return {
        "path": rel_path,
        "exists": True,
        "checked_boxes": checked,
        "unchecked_boxes": unchecked,
        "blank": checked == 0,
    }


def verify_handoff_packages() -> dict[str, Any]:
    nsclc = _inspect_file_list(NSCLC_FILES)
    hcc = _inspect_file_list(HCC_FILES)
    blank_checks = [_inspect_blankness(p) for p in BLANK_FORMS]

    nsclc_anchor = (REPO_ROOT / "docs/task_10d_84_nsclc_final_biological_validation_decision.md").read_text(encoding="utf-8")
    hcc_anchor = (REPO_ROOT / "docs/task_10d_86_hcc_final_biological_validation_and_human_review.md").read_text(encoding="utf-8")
    superseded_q = (REPO_ROOT / "docs/task_10d_89_nsclc_human_review_questionnaire.md").read_text(encoding="utf-8")

    return {
        "task_id": "Task 10D.125",
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "preserved_statuses": {
            "NSCLC": {
                "biological_decision_preserved": "NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED" in nsclc_anchor,
                "human_review_pending_preserved": "HUMAN SCIENTIFIC REVIEW PENDING" in nsclc_anchor,
                "v1_questionnaire_marked_superseded": "SUPERSEDED" in superseded_q,
            },
            "HCC": {
                "biological_decision_preserved": "PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING" in hcc_anchor,
                "human_review_pending_preserved": "HUMAN SCIENTIFIC REVIEW PENDING" in hcc_anchor,
            },
        },
        "nsclc_files": nsclc,
        "hcc_files": hcc,
        "blank_form_checks": blank_checks,
        "all_source_files_present": all(v["exists"] for v in nsclc.values()) and all(v["exists"] for v in hcc.values()),
        "all_forms_strictly_blank": all(c["exists"] and c["blank"] for c in blank_checks),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify Task 10D.125 NSCLC and HCC human review handoff packages")
    parser.add_argument(
        "--out-json",
        type=Path,
        default=REPO_ROOT / "docs/task_10d_125_handoff_verification.json",
    )
    args = parser.parse_args()

    payload = verify_handoff_packages()
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(
        f"Verified NSCLC/HCC handoff packages -> {args.out_json} "
        f"(all_files={payload['all_source_files_present']}, all_blank={payload['all_forms_strictly_blank']})",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
