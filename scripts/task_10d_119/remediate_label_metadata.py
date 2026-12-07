"""Task 10D.119 computational metadata remediation (labels).

Reads the audited ``curated_label_proposal_v1.json`` baseline and emits a
superseding, versioned proposal that performs only metadata changes:

1. Adds five source-grounded ``study_group_id`` values.
2. Normalises the two already-exact ISO ``evidence_date`` values.
3. Populates ``evidence_type`` and ``evidence_identifier`` from the proposal's
   own cited-source fields (``evidence_review`` / ``source_identifier``).
4. Splits composite records 03 and 04 into single-study records without
   assigning a label, endpoint, patient identifier, or review approval.

It never promotes a label, creates an endpoint, invents an identifier, or
imputes a feature. The v1 baseline is read-only.
"""
from __future__ import annotations

import copy
import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any

from ml.data.feature_contract import sha256_file
from ml.labels.provenance import validate_label_provenance
from ml.labels.schema import LabelRecord, LabelStatus


ROOT = Path(".")
V1 = ROOT / "docs/target_universe/curated_label_proposal_v1.json"
V2 = ROOT / "docs/target_universe/curated_label_proposal_v2.json"
CHANGES_CSV = ROOT / "docs/task_10d_119_metadata_remediation_changes.csv"

# Five study IDs explicitly present in the proposal's own evidence fields.
STUDY_GROUP_ID_ADDITIONS: dict[int, tuple[str, str]] = {
    1: ("NCT02609776", "evidence_review.source_identifier: 'CHRYSALIS NCT02609776'"),
    7: ("NCT05984277", "evidence_review.source_identifier: 'NCT05984277; AZ update 2026-08-17'"),
    14: ("NCT03631706", "evidence_review.source_identifier: 'NCT03631706 INTR@PID Lung 037'"),
    17: ("NCT04444167", "evidence_review.source_identifier: 'NCT04444167 COMPASSION-08'"),
    19: ("NCT05775159", "evidence_review.source_identifier: 'NCT05775159 GEMINI-Hepatobiliary'"),
}

# Only records whose own source metadata carries a full ISO date.
EXACT_DATE_NORMALISATIONS: dict[int, tuple[str, str]] = {
    7: ("2026-08-17", "source_metadata.evidence_date_raw / evidence_review.source_evidence_date_raw"),
    14: ("2021-01-20", "source_metadata.evidence_date_raw / evidence_review.source_evidence_date_raw"),
}

# Records with no identifier in their own cited fields are deliberately omitted.
EVIDENCE_IDENTIFIER_ADDITIONS: dict[int, tuple[str, str]] = {
    1: ("NCT02609776", "evidence_review.source_identifier"),
    2: ("NCT02912949", "evidence_review.source_identifier: 'eNRGy NCT02912949'"),
    7: ("NCT05984277", "evidence_review.source_identifier"),
    14: ("NCT03631706", "evidence_review.source_identifier"),
    17: ("NCT04444167", "evidence_review.source_identifier"),
    19: ("NCT05775159", "evidence_review.source_identifier"),
    22: ("NCT02912949", "evidence_review.source_identifier: 'eNRGy NCT02912949'"),
    24: ("DOI:10.1016/j.isci.2025.113136", "evidence_review.source_identifier: 'DOI 10.1016/j.isci.2025.113136'"),
}


def _load_v1() -> dict[str, Any]:
    return json.loads(V1.read_text(encoding="utf-8"))


def _record_no(idx: int) -> str:
    return f"{idx:02d}"


def _split_03(parent: dict[str, Any]) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    """Split ivonescimab into HARMONi-2 and HARMONi-3 source records."""
    base_id = parent["label_record"]["label_id"]

    harmoni2 = copy.deepcopy(parent)
    r2 = harmoni2["label_record"]
    r2["label_id"] = f"{base_id}-HARMONI2"
    r2["evidence_type"] = "RCT paper"
    r2["evidence_source"] = "https://pubmed.ncbi.nlm.nih.gov/40057343/"
    r2["evidence_identifier"] = "PMID:40057343"
    r2["evidence_date"] = None
    r2["study_group_id"] = None
    r2["source_metadata"]["evidence_date_raw"] = None
    r2["source_metadata"]["split_context"] = {
        "split_from_label_id": base_id,
        "constituent": "HARMONi-2",
        "description": "Randomised, double-blind phase 3 trial of ivonescimab versus pembrolizumab (PMID 40057343).",
        "date_note": "Parent evidence_date_raw '2026-09' described the secondary summary, not this publication; date left unnormalised for review.",
        "label_value_assigned": False,
    }
    harmoni2["evidence_review"] = {
        "source_identifier": "PMID 40057343 (HARMONi-2)",
        "source_endpoint": "HARMONi-2 PFS/OS",
        "evidence_type": "RCT paper",
        "directness": "Direct for HARMONi-2 only",
        "reports_actual_outcome": "Yes",
        "limitations": "Randomised phase 3; China-only population; single trial. No common pairwise endpoint approved.",
        "recommended_status": "PENDING_REVIEW",
        "reason": "Split from composite record 03; no label value or endpoint assigned.",
        "source_references": ["https://pubmed.ncbi.nlm.nih.gov/40057343/"],
        "feature_independent": "YES: clinical/regulatory source, not derived from BSPAI expression; no patient-level linkage staged.",
        "source_evidence_date_raw": None,
        "label_value_assigned": False,
        "training_eligible": False,
    }

    harmoni3 = copy.deepcopy(parent)
    r3 = harmoni3["label_record"]
    r3["label_id"] = f"{base_id}-HARMONI3"
    r3["evidence_type"] = "Registry"
    r3["evidence_source"] = "https://clinicaltrials.gov/study/NCT05899608"
    r3["evidence_identifier"] = "NCT05899608"
    r3["evidence_date"] = None
    r3["study_group_id"] = "NCT05899608"
    r3["source_metadata"]["evidence_date_raw"] = None
    r3["source_metadata"]["split_context"] = {
        "split_from_label_id": base_id,
        "constituent": "HARMONi-3",
        "description": "Registry record for HARMONi-3 (NCT05899608); design/status only, no results.",
        "date_note": "No exact evidence date in the cited registry fields; date left null.",
        "label_value_assigned": False,
    }
    harmoni3["evidence_review"] = {
        "source_identifier": "NCT05899608 (HARMONi-3)",
        "source_endpoint": "HARMONi-3 design/status; no results",
        "evidence_type": "Registry",
        "directness": "Registry only",
        "reports_actual_outcome": "No",
        "limitations": "Registry/design only; no outcome. Not comparable as an efficacy label.",
        "recommended_status": "PENDING_REVIEW",
        "reason": "Split from composite record 03; no outcome, label value, or endpoint.",
        "source_references": ["https://clinicaltrials.gov/study/NCT05899608"],
        "feature_independent": "YES: registry source, not derived from BSPAI expression; no patient-level linkage staged.",
        "source_evidence_date_raw": None,
        "label_value_assigned": False,
        "training_eligible": False,
    }
    return [(harmoni2, harmoni2["label_record"]), (harmoni3, harmoni3["label_record"])]


def _split_04(parent: dict[str, Any]) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    """Split NSCLC KN046 into its two verified phase II studies.

    The abstract of PMID 37393762 registers NCT03838848 (platinum-pretreated
    monotherapy). The abstract of PMID 38508135 registers NCT04054531
    (first-line plus chemotherapy). The parent record also asserted a phase III
    initiation with an unresolved identifier; that unsupported assertion is not
    turned into a candidate record.
    """
    base_id = parent["label_record"]["label_id"]

    def _child(
        *,
        suffix: str,
        nct: str,
        pmid: str,
        description: str,
        endpoint: str,
        limitations: str,
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        child = copy.deepcopy(parent)
        rec = child["label_record"]
        rec["label_id"] = f"{base_id}-{suffix}"
        rec["evidence_type"] = "Peer-reviewed phase II study"
        rec["evidence_source"] = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
        rec["evidence_identifier"] = nct
        rec["evidence_date"] = None
        rec["study_group_id"] = nct
        rec["source_metadata"]["evidence_date_raw"] = None
        rec["source_metadata"]["split_context"] = {
            "split_from_label_id": base_id,
            "constituent": nct,
            "description": description,
            "publication_pmid": pmid,
            "date_note": "Parent evidence_date_raw '2023-08' described the parent summary; this constituent's publication date was not normalised under the metadata-only remediation.",
            "phase_iii_assertion_excluded": (
                "The parent record separately asserted phase III initiation with an unresolved "
                "identifier. That assertion is excluded from both split records and is not a "
                "candidate record because no cited identifier supports it."
            ),
            "label_value_assigned": False,
        }
        child["evidence_review"] = {
            "source_identifier": f"{nct}; PMID {pmid}",
            "source_endpoint": endpoint,
            "evidence_type": "Peer-reviewed phase II study",
            "directness": "Direct for this phase II study",
            "reports_actual_outcome": "Yes",
            "limitations": limitations,
            "recommended_status": "PENDING_REVIEW",
            "reason": "Split from composite record 04; phase II evidence only; no label value or endpoint assigned.",
            "source_references": [
                f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                f"https://clinicaltrials.gov/study/{nct}",
            ],
            "feature_independent": "YES: clinical source, not derived from BSPAI expression; no patient-level linkage staged.",
            "source_evidence_date_raw": None,
            "label_value_assigned": False,
            "training_eligible": False,
        }
        return child, rec

    return [
        _child(
            suffix="NCT03838848",
            nct="NCT03838848",
            pmid="37393762",
            description="Phase II KN046 monotherapy after platinum failure or intolerance (PMID 37393762).",
            endpoint="Phase II ORR by BIRC in platinum-pretreated NSCLC",
            limitations="Single-arm phase II; ORR is not a common pairwise endpoint; no approved comparator/attribution rule.",
        ),
        _child(
            suffix="NCT04054531",
            nct="NCT04054531",
            pmid="38508135",
            description="Phase II KN046 plus chemotherapy as first-line metastatic NSCLC (PMID 38508135).",
            endpoint="Phase II ORR in first-line metastatic NSCLC with chemotherapy",
            limitations="Single-arm phase II combination; attribution to KN046 is confounded; no approved endpoint.",
        ),
    ]


def _apply_non_split_metadata(
    idx: int,
    rec: dict[str, Any],
    review: dict[str, Any],
    changes: list[dict[str, str]],
    record_no: str,
) -> None:
    label_id = rec["label_id"]

    def _set(field: str, value: Any, basis: str) -> None:
        old = rec.get(field)
        if old == value:
            return
        rec[field] = value
        changes.append(
            {
                "change_type": "field_update",
                "record_no": record_no,
                "label_id": label_id,
                "field": field,
                "old_value": "" if old is None else str(old),
                "new_value": "" if value is None else str(value),
                "basis": basis,
            }
        )

    if not rec.get("evidence_type") and review.get("evidence_type"):
        _set("evidence_type", review["evidence_type"], "evidence_review.evidence_type (cited-source classification)")

    if not rec.get("evidence_identifier") and idx in EVIDENCE_IDENTIFIER_ADDITIONS:
        value, basis = EVIDENCE_IDENTIFIER_ADDITIONS[idx]
        _set("evidence_identifier", value, basis)

    if idx in EXACT_DATE_NORMALISATIONS:
        value, basis = EXACT_DATE_NORMALISATIONS[idx]
        _set("evidence_date", value, basis)

    if idx in STUDY_GROUP_ID_ADDITIONS and not rec.get("study_group_id"):
        value, basis = STUDY_GROUP_ID_ADDITIONS[idx]
        _set("study_group_id", value, basis)


def _record_split_field_changes(
    changes: list[dict[str, str]],
    record_no: str,
    parent: dict[str, Any],
    child: dict[str, Any],
) -> None:
    constituent = child["source_metadata"]["split_context"]["constituent"]
    for field in (
        "evidence_type",
        "evidence_source",
        "evidence_identifier",
        "evidence_date",
        "study_group_id",
    ):
        old = parent.get(field)
        new = child.get(field)
        if old == new:
            continue
        changes.append(
            {
                "change_type": "split_field_update",
                "record_no": record_no,
                "label_id": child["label_id"],
                "field": field,
                "old_value": "" if old is None else str(old),
                "new_value": "" if new is None else str(new),
                "basis": f"composite split: {constituent}",
            }
        )


def _issue_counts(records: list[dict[str, Any]]) -> tuple[int, int, int, dict[str, int]]:
    structural = 0
    provenance = 0
    eligible = 0
    issues: Counter[str] = Counter()
    for raw in records:
        try:
            model = LabelRecord.model_validate(raw)
        except Exception:
            continue
        structural += 1
        validation = validate_label_provenance(model, endpoint_registry={})
        provenance += int(validation.provenance_valid)
        eligible += int(validation.eligible_for_pairwise)
        issues.update(validation.issues)
    return structural, provenance, eligible, dict(sorted(issues.items()))


def main() -> int:
    payload_v1 = _load_v1()
    v1_sha = sha256_file(V1)
    changes: list[dict[str, str]] = []

    new_records: list[dict[str, Any]] = []
    split_manifest: list[dict[str, Any]] = []

    for idx, item in enumerate(payload_v1["candidate_records"], start=1):
        rec = copy.deepcopy(item["label_record"])
        review = copy.deepcopy(item.get("evidence_review", {}))
        record_no = _record_no(idx)

        if idx == 3:
            children = _split_03({"label_record": rec, "evidence_review": review})
            new_records.extend(child for child, _ in children)
            split_manifest.append(
                {
                    "parent_record": record_no,
                    "parent_label_id": rec["label_id"],
                    "reason": "Composite record merged HARMONi-2 (PMID 40057343) and HARMONi-3 (NCT05899608).",
                    "children": [child["label_record"]["label_id"] for child, _ in children],
                    "label_values_assigned": 0,
                }
            )
            for child, child_rec in children:
                changes.append(
                    {
                        "change_type": "composite_split",
                        "record_no": record_no,
                        "label_id": child_rec["label_id"],
                        "field": "record",
                        "old_value": rec["label_id"],
                        "new_value": child_rec["label_id"],
                        "basis": child_rec["source_metadata"]["split_context"]["constituent"],
                    }
                )
                _record_split_field_changes(changes, record_no, rec, child_rec)
            continue

        if idx == 4:
            children = _split_04({"label_record": rec, "evidence_review": review})
            new_records.extend(child for child, _ in children)
            split_manifest.append(
                {
                    "parent_record": record_no,
                    "parent_label_id": rec["label_id"],
                    "reason": "Composite record conflated two phase II studies and an unresolved phase III assertion.",
                    "children": [child["label_record"]["label_id"] for child, _ in children],
                    "excluded_components": [
                        "Asserted phase III initiation with unresolved identifier (no cited source/identifier; not a candidate record)."
                    ],
                    "label_values_assigned": 0,
                }
            )
            for child, child_rec in children:
                changes.append(
                    {
                        "change_type": "composite_split",
                        "record_no": record_no,
                        "label_id": child_rec["label_id"],
                        "field": "record",
                        "old_value": rec["label_id"],
                        "new_value": child_rec["label_id"],
                        "basis": child_rec["source_metadata"]["split_context"]["constituent"],
                    }
                )
                _record_split_field_changes(changes, record_no, rec, child_rec)
            continue

        _apply_non_split_metadata(idx, rec, review, changes, record_no)
        new_records.append({"label_record": rec, "evidence_review": review})

    records = [item["label_record"] for item in new_records]
    status_counts = Counter(r["label_status"] for r in records)
    structural, provenance, eligible, issues = _issue_counts(records)

    v2 = {
        "artifact_version": "label_curation_proposal/1.1.0",
        "created_date": "2026-12-07",
        "evidence_cutoff_date": payload_v1.get("evidence_cutoff_date"),
        "supersedes": {
            "path": V1.as_posix(),
            "sha256": v1_sha,
            "artifact_version": payload_v1.get("artifact_version"),
            "candidate_records": len(payload_v1["candidate_records"]),
        },
        "status": payload_v1.get("status"),
        "scientific_endpoint_registry": payload_v1.get("scientific_endpoint_registry"),
        "counts": {
            "candidate_records": len(records),
            "source_records": len(payload_v1["candidate_records"]),
            "composite_parent_records_split": len(split_manifest),
            "split_child_records": sum(len(item["children"]) for item in split_manifest),
            "accepted": status_counts.get(LabelStatus.ACCEPTED.value, 0),
            "pending_review": status_counts.get(LabelStatus.PENDING_REVIEW.value, 0),
            "uncertain": status_counts.get(LabelStatus.UNCERTAIN.value, 0),
            "rejected": status_counts.get(LabelStatus.REJECTED.value, 0),
            "provenance_valid": provenance,
            "pairwise_eligible": eligible,
        },
        "note": (
            "Metadata-only remediation of the v1 proposal. All label_value fields remain null. "
            "No endpoint, patient identifier, approval, or biological feature was invented. "
            "Rejected is not a negative clinical outcome. Not a training dataset."
        ),
        "remediation": {
            "task": "10D.119",
            "class": "computational_metadata_only",
            "completed_date": "2026-12-07",
            "baseline_sha256": v1_sha,
            "changes": {
                "study_group_ids_added": [
                    {
                        "record_no": _record_no(idx),
                        "label_id": next(
                            r["label_id"] for r in records if r.get("study_group_id") == value
                        ),
                        "field": "study_group_id",
                        "value": value,
                        "basis": basis,
                    }
                    for idx, (value, basis) in sorted(STUDY_GROUP_ID_ADDITIONS.items())
                ],
                "exact_dates_verified": [
                    {
                        "record_no": _record_no(idx),
                        "label_id": next(
                            r["label_id"] for r in records if r.get("evidence_date") == value
                        ),
                        "field": "evidence_date",
                        "value": value,
                        "basis": basis,
                        "already_normalised_in_v1": True,
                        "changed": False,
                        "note": "Already a full ISO date in v1; preserved unchanged. No other record has an exact date.",
                    }
                    for idx, (value, basis) in sorted(EXACT_DATE_NORMALISATIONS.items())
                ],
                "evidence_type_populated_count": sum(1 for r in records if r.get("evidence_type")),
                "evidence_identifier_populated_count": sum(1 for r in records if r.get("evidence_identifier")),
                "records_with_evidence_type": sum(1 for r in records if r.get("evidence_type")),
                "records_with_evidence_identifier": sum(1 for r in records if r.get("evidence_identifier")),
                "records_with_study_group_id": sum(1 for r in records if r.get("study_group_id")),
                "records_with_exact_evidence_date": sum(1 for r in records if r.get("evidence_date")),
                "records_with_patient_group_id": sum(1 for r in records if r.get("patient_group_id")),
                "composite_splits": split_manifest,
            },
            "invariants": {
                "label_values_assigned": sum(1 for r in records if r.get("label_value") is not None),
                "labels_promoted_to_accepted": status_counts.get(LabelStatus.ACCEPTED.value, 0),
                "endpoints_created": sum(1 for r in records if r.get("endpoint_name")),
                "patient_group_ids_assigned": sum(1 for r in records if r.get("patient_group_id")),
                "provenance_status_upgraded": sum(
                    1 for r in records if r.get("provenance_status") == "VERIFIED"
                ),
                "scientific_reviews_approved": sum(
                    1 for r in records if r.get("scientific_review_status") == "APPROVED"
                ),
                "features_imputed": 0,
                "training_performed": False,
            },
        },
        "candidate_records": new_records,
        "validation": {
            "structural_valid": structural,
            "provenance_valid": provenance,
            "pairwise_eligible": eligible,
            "issues": issues,
        },
    }

    V2.parent.mkdir(parents=True, exist_ok=True)
    V2.write_text(json.dumps(v2, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    with CHANGES_CSV.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["change_type", "record_no", "label_id", "field", "old_value", "new_value", "basis"],
        )
        writer.writeheader()
        writer.writerows(changes)

    print(f"wrote {V2.as_posix()} ({len(records)} records)")
    print(f"wrote {CHANGES_CSV.as_posix()} ({len(changes)} change rows)")
    print(f"v1 sha256: {v1_sha}")
    print(f"v2 sha256: {sha256_file(V2)}")
    print(f"statuses: {dict(status_counts)}")
    print(f"structural_valid={structural} provenance_valid={provenance} pairwise_eligible={eligible}")
    print(f"label_value non-null: {sum(1 for r in records if r.get('label_value') is not None)}")
    print(f"endpoint_name non-null: {sum(1 for r in records if r.get('endpoint_name'))}")
    print(f"patient_group_id non-null: {sum(1 for r in records if r.get('patient_group_id'))}")
    print(f"study_group_id non-null: {sum(1 for r in records if r.get('study_group_id'))}")
    print(f"evidence_type non-null: {sum(1 for r in records if r.get('evidence_type'))}")
    print(f"evidence_identifier non-null: {sum(1 for r in records if r.get('evidence_identifier'))}")
    print(f"evidence_date non-null: {sum(1 for r in records if r.get('evidence_date'))}")
    print("issues:", json.dumps(issues, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
