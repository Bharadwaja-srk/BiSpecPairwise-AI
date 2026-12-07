"""Task 10D.119 — build the pairwise label eligibility matrix from real artifacts.

Read-only: parses the curated label proposal, the NSCLC program evidence table,
and the existing feature stores. It never edits labels, never creates a label
value, never imputes a feature, and never trains a model.

Output: docs/task_10d_119_pairwise_label_eligibility_matrix.csv
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from ml.data.feature_contract import load_feature_store


ROOT = Path(".")
PROPOSAL = ROOT / "docs/target_universe/curated_label_proposal_v1.json"
NSCLC_PROGRAMS = ROOT / "data/training/nsclc_v2_3/clinical_program_evidence.csv"
OUT = ROOT / "docs/task_10d_119_pairwise_label_eligibility_matrix.csv"

STORES = {
    "NSCLC": (
        ROOT / "data/features/nsclc_v2/nsclc_feature_store_v2.json",
        "NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — HUMAN REVIEW PENDING",
    ),
    "HCC": (
        ROOT / "data/processed/hcc_v2/feature_store.json",
        "PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING",
    ),
    "HNSCC": (
        ROOT / "data/precomputed_features_hnscc.json",
        "PARTIALLY BIOLOGICALLY SUPPORTED — BROAD-LINEAGE ONLY — HUMAN REVIEW PENDING",
    ),
}

# Conservative, source-grounded study-ID resolutions. A candidate is recorded only
# when an NCT number is explicitly present in the proposal's own evidence fields
# or source references. It is a recommendation, not a mutation of the label record.
VERIFIED_STUDY_CANDIDATES: dict[int, tuple[str, str]] = {
    1: ("NCT02609776", "evidence_review.source_identifier (CHRYSALIS)"),
    7: ("NCT05984277", "evidence_review.source_references + NSCLC program evidence"),
    14: ("NCT03631706", "evidence_review.source_references (INTR@PID Lung 037)"),
    17: ("NCT04444167", "evidence_review.source_references"),
    19: ("NCT05775159", "evidence_review.source_references"),
}

# Per-record scientific assessment. Tier meanings:
# A = outcome-bearing; review + endpoint harmonization
# B = maturity/disposition/registry only; no efficacy outcome
# C = composite/ambiguous source; split before review
# D = PDAC biological validation out of scope
# R = REJECTED; not submittable without construct/source remediation
RECORD_ASSESSMENT: dict[int, dict[str, str]] = {
    1: dict(
        tier="A",
        evidence="FDA approval in EGFR exon20ins NSCLC; CHRYSALIS NCT02609776; direct; narrow molecular subgroup.",
        reason="Pending: real regulatory outcome but no approved pairwise endpoint or transfer rule; label_value=null; provenance unverified; review not approved.",
        required="Approve an EGFR exon20ins endpoint (population, line, comparator, timepoint); extract ORR/OS/PFS from the approval basis; record BLA ID and full ISO evidence_date; VERIFIED provenance; APPROVED review reference.",
    ),
    2: dict(
        tier="A",
        evidence="FDA accelerated approval / NEJM phase II eNRGy; ORR/DOR; NRG1 fusion; single-arm biomarker subgroup.",
        reason="Pending: single-arm biomarker-defined cohort with no common endpoint; label_value=null; provenance unverified; review not approved.",
        required="Approve an NRG1-fusion endpoint; extract ORR/DOR with line/comparator/timepoint; record FDA BLA 761352 and full ISO date; verify trial ID; APPROVED review reference.",
    ),
    3: dict(
        tier="C",
        evidence="RCT paper + registry; HARMONi-2 outcome; the row merges HARMONi-2 and HARMONi-3 trials/populations.",
        reason="Pending: composite row has no single valid value; different trials/populations; label_value=null; provenance unverified.",
        required="Split into separate HARMONi-2 and HARMONi-3 records with distinct NCT IDs, populations, endpoints and dates; then review each as A/B.",
    ),
    4: dict(
        tier="C",
        evidence="Clinical studies/abstracts; phase II outcomes; phase III source link absent; separate studies/endpoints unresolved.",
        reason="Pending: multiple studies and endpoints are conflated; do not infer phase III evidence from phase II; label_value=null.",
        required="Separate each study/cohort; obtain primary phase III results; define a common endpoint; then review.",
    ),
    5: dict(
        tier="B",
        evidence="Registry/NCI; ARTEMIDE-Lung02 NCT06692738; maturity only, no outcome; same pair as record 06.",
        reason="Pending: no efficacy outcome; maturity is descriptive only; same target pair as another trial; label_value=null.",
        required="Obtain actual efficacy results from NCT06692738; otherwise it may support only a separate program-level maturity analysis, never an efficacy label.",
    ),
    6: dict(
        tier="B",
        evidence="Registry; ARTEMIDE-Lung03 NCT06627647; no outcome; same pair as record 05.",
        reason="Pending: no outcome and no independent pair group; label_value=null.",
        required="Obtain efficacy results from NCT06627647; keep separate from NCT06692738; it cannot count as an independent pair example.",
    ),
    7: dict(
        tier="B",
        evidence="Sponsor/registry; eVOLVE-Lung02 Phase III stopped for futility; disposition, not an efficacy estimate.",
        reason="Pending: futility/disposition must not be translated into an efficacy rank; label_value=null.",
        required="If a negative label is proposed, require documented failure of the prespecified primary efficacy endpoint with analysis population/comparator; otherwise record phase attained and disposition only.",
    ),
    8: dict(
        tier="B",
        evidence="Registry; NCT06635824; no outcome; distinct NCT05117242 was terminated for portfolio prioritization.",
        reason="Pending: no outcome; program identity/version needs verification; label_value=null.",
        required="Obtain efficacy results from NCT06635824; verify program identity; do not conflate the terminated NCT05117242.",
    ),
    9: dict(
        tier="R",
        evidence="Registry; SHR-1701 is a PD-L1/TGF-beta trap/fusion; TGFB1 is not a conventional antibody arm.",
        reason="Rejected: construct/target-pair semantics incompatible; not a negative clinical outcome.",
        required="Re-open only if an approved target-pair definition explicitly covers TGF-beta trap fusions AND primary outcomes are obtained.",
    ),
    10: dict(
        tier="R",
        evidence="ASCO/registry; IBI363 is a PD-1/IL-2 fusion; no outcome.",
        reason="Rejected: cytokine-fusion modality makes IL2-PDCD1 pair semantics incompatible; not a negative outcome.",
        required="Re-open only if cytokine-fusion modality is explicitly in scope and primary outcomes are obtained.",
    ),
    11: dict(
        tier="R",
        evidence="Registry + secondary review; NSCLC-specific efficacy outcome unverified.",
        reason="Rejected: no verified indication-specific candidate endpoint; not a negative outcome.",
        required="Provide a verified NSCLC-specific primary outcome and primary source; otherwise remains out of scope.",
    ),
    12: dict(
        tier="R",
        evidence="Single sponsor press release; no outcome; shared source with the HCC opamtistomig record.",
        reason="Rejected: source insufficiency / no independent evidence; not a negative outcome.",
        required="Independent primary evidence plus outcomes; a single press release is insufficient.",
    ),
    13: dict(
        tier="A",
        evidence="Peer-reviewed first-in-human study; direct program; partial cohort mapping; no common endpoint.",
        reason="Pending: candidate-specific outcomes still need extraction; label_value=null; provenance unverified.",
        required="Extract candidate-specific outcomes with population/line/regimen; verify alias (tobemstomig/sabestomig); approve endpoint; APPROVED review reference.",
    ),
    14: dict(
        tier="R",
        evidence="Sponsor/registry; bintrafusp alfa is a PD-L1/TGF-beta trap fusion; disposition recorded; construct mismatch.",
        reason="Rejected: construct/pair outside label scope; not a negative clinical outcome.",
        required="Re-open only if TGF-beta trap fusions are explicitly in scope; otherwise remains excluded.",
    ),
    15: dict(
        tier="A",
        evidence="Peer-reviewed trial; ORR reported; cadonilimab + anlotinib combination; single-arm; attribution limited.",
        reason="Pending: reported outcome is not a common pairwise efficacy endpoint; combination confounds attribution; label_value=null.",
        required="Approve a combination-regimen attribution rule and endpoint; extract ORR with population/line/comparator; primary source; review reference.",
    ),
    16: dict(
        tier="A",
        evidence="Peer-reviewed trial; 55-patient outcomes; single-arm; no harmonized endpoint.",
        reason="Pending: outcome exists but no harmonized endpoint and combination attribution is unresolved; label_value=null.",
        required="Harmonize an HCC endpoint with other programs; define regimen attribution; extract outcome with population/line; primary source; review reference.",
    ),
    17: dict(
        tier="A",
        evidence="Primary paper found; outcomes reported; different endpoint/regimen from KN046; source date partial.",
        reason="Pending: endpoint/regimen differs from record 16; full ISO date and primary source need confirmation; label_value=null.",
        required="Harmonize endpoint/regimen with KN046; capture full ISO date; verify primary source; APPROVED review reference.",
    ),
    18: dict(
        tier="R",
        evidence="Single company press release; no outcome; shared source with the NSCLC opamtistomig record.",
        reason="Rejected: no outcome or independent evidence; not a negative outcome.",
        required="Independent primary evidence plus outcomes; a single press release is insufficient.",
    ),
    19: dict(
        tier="B",
        evidence="Sponsor appendix + registry; trial identity traceable; no result.",
        reason="Pending: no outcome; cannot support an efficacy label; label_value=null.",
        required="Obtain efficacy results from NCT05775159; otherwise use only for a separate program-level maturity analysis.",
    ),
    20: dict(
        tier="R",
        evidence="Registry; unnamed PD-1/IL-2 fusion; product and target-pair identity incomplete.",
        reason="Rejected: identity/pair semantics unsupported; not a negative outcome.",
        required="Establish product identity and construct, then obtain primary outcomes; otherwise remains out of scope.",
    ),
    21: dict(
        tier="B",
        evidence="Registry; NCT05773105; phase absent; no outcome.",
        reason="Pending: traceable candidate but no endpoint value and incomplete phase/record version; label_value=null.",
        required="Confirm phase, date and record version; obtain efficacy results; define endpoint; review.",
    ),
    22: dict(
        tier="D",
        evidence="NEJM/FDA; zenocutuzumab outcomes; single-arm biomarker subgroup; PDAC biological validation is out of scope.",
        reason="Pending but out of biological scope: PDAC has no feature store and remains computationally validated only.",
        required="No submission under current scope. Requires an explicit scope change, a PDAC feature store, an approved endpoint, and qualified review.",
    ),
    23: dict(
        tier="D",
        evidence="ASCO trial-in-progress/registry; KN046; no outcome; PDAC out of biological scope.",
        reason="Pending but out of biological scope: protocol maturity only; no feature store.",
        required="No submission under current scope. Requires scope change plus outcomes, feature store and endpoint.",
    ),
    24: dict(
        tier="R",
        evidence="Peer-reviewed retrospective; cadonilimab; confounded treatment assignment.",
        reason="Rejected: retrospective, non-prospective design unsuitable for program ranking; not a negative outcome.",
        required="Re-open only with a prospective comparable endpoint and unbiased design.",
    ),
    25: dict(
        tier="B",
        evidence="Registry; NCT06129864; maturity only, no outcome; post-cCRT setting differs from R/M disease.",
        reason="Pending: phase is maturity, not outcome; label_value=null.",
        required="Obtain efficacy results and define the population/line; otherwise use only for maturity analysis.",
    ),
    26: dict(
        tier="A",
        evidence="ASCO abstract/registry; interim clinical outcomes; peripheral-blood RNAseq is pharmacodynamic, not tumor scRNA or efficacy.",
        reason="Pending: interim outcome exists but no common endpoint; distinct R/M study cannot merge with consolidation trial; label_value=null.",
        required="Extract interim/final efficacy with endpoint, population and line; keep distinct from NCT06129864; APPROVED review reference.",
    ),
    27: dict(
        tier="B",
        evidence="Registry; NCT06525220; registry does not specify EGFR-LGR5 mechanism; LGR5 is outside the staged feature universe.",
        reason="Pending: target coverage/outcome unresolved; no feature attachment for LGR5; label_value=null.",
        required="Verify EGFR-LGR5 mechanism; add/approve an LGR5 feature or exclude the pair; obtain outcomes; define endpoint.",
    ),
    28: dict(
        tier="B",
        evidence="Registry; NCT06496178; no outcome; same pair as record 27 with different line/regimen; LGR5 feature absent.",
        reason="Pending: no outcome and no independent pair group; LGR5 feature absent; label_value=null.",
        required="Obtain efficacy results from NCT06496178; keep separate from NCT06525220 (LiGeR-HN1); resolve LGR5 feature coverage.",
    ),
}


def _load_programs() -> dict[str, dict[str, str]]:
    if not NSCLC_PROGRAMS.is_file():
        return {}
    with NSCLC_PROGRAMS.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    return {row["drug"]: row for row in rows}


def _missing_provenance(record: dict[str, Any]) -> list[str]:
    missing: list[str] = []
    if not record.get("evidence_type"):
        missing.append("evidence_type")
    if not record.get("evidence_identifier"):
        missing.append("evidence_identifier")
    if not record.get("endpoint_name"):
        missing.append("endpoint_name")
    if not record.get("endpoint_definition"):
        missing.append("endpoint_definition")
    if not record.get("evidence_date"):
        missing.append("evidence_date")
    return missing


def main() -> int:
    payload = json.loads(PROPOSAL.read_text(encoding="utf-8"))
    programs = _load_programs()

    stores: dict[str, Any] = {}
    for indication, (path, status) in STORES.items():
        if path.is_file():
            stores[indication] = load_feature_store(
                path, indication=indication, biological_validation_status=status
            )

    columns = [
        "record_no",
        "label_id",
        "indication",
        "target_pair",
        "program",
        "program_id",
        "dataset_id",
        "current_label_status",
        "label_value",
        "endpoint_name",
        "endpoint_definition_present",
        "evidence_type_present",
        "evidence_source",
        "evidence_identifier",
        "evidence_date",
        "provenance_status",
        "scientific_review_status",
        "patient_group_id",
        "study_group_id",
        "verified_study_group_id_candidate",
        "verified_study_basis",
        "patient_group_resolution",
        "missing_provenance_fields",
        "evidence_available",
        "reports_actual_outcome",
        "evidence_directness",
        "feature_store_pair_present",
        "feature_store_row_complete",
        "eligibility",
        "eligibility_reason",
        "review_submission_tier",
        "evidence_required_for_review",
    ]

    out_rows: list[dict[str, str]] = []
    for idx, item in enumerate(payload["candidate_records"], start=1):
        rec = item["label_record"]
        review = item.get("evidence_review", {})
        meta = rec.get("source_metadata") or {}
        assessment = RECORD_ASSESSMENT[idx]

        indication = rec["indication"]
        pair = rec["target_pair"]
        store = stores.get(indication)
        pair_present = bool(store and pair in store.rows_by_pair)
        row_complete = bool(
            store and pair in store.rows_by_pair and store.rows_by_pair[pair].complete
        )

        program_name = str(meta.get("program") or "")
        program_row = programs.get(program_name, {}) if indication == "NSCLC" else {}
        study_candidate, study_basis = VERIFIED_STUDY_CANDIDATES.get(idx, ("", ""))

        status = rec["label_status"]
        if status == "REJECTED":
            eligibility = "INELIGIBLE — REJECTED"
        else:
            eligibility = "NOT ELIGIBLE — PENDING REVIEW"

        out_rows.append(
            {
                "record_no": f"{idx:02d}",
                "label_id": rec["label_id"],
                "indication": indication,
                "target_pair": pair,
                "program": program_name,
                "program_id": program_row.get("program_id", ""),
                "dataset_id": rec["dataset_id"],
                "current_label_status": status,
                "label_value": "" if rec["label_value"] is None else str(rec["label_value"]),
                "endpoint_name": rec.get("endpoint_name") or "",
                "endpoint_definition_present": "yes" if rec.get("endpoint_definition") else "no",
                "evidence_type_present": "yes" if rec.get("evidence_type") else "no",
                "evidence_source": rec.get("evidence_source") or "",
                "evidence_identifier": rec.get("evidence_identifier") or "",
                "evidence_date": rec.get("evidence_date") or "",
                "provenance_status": rec.get("provenance_status") or "",
                "scientific_review_status": rec.get("scientific_review_status") or "",
                "patient_group_id": rec.get("patient_group_id") or "",
                "study_group_id": rec.get("study_group_id") or "",
                "verified_study_group_id_candidate": study_candidate,
                "verified_study_basis": study_basis,
                "patient_group_resolution": (
                    "Not resolvable: clinical program/trial record has no verified "
                    "subject-level link to an expression-cohort patient; GSE patient "
                    "IDs are not trial subject IDs."
                ),
                "missing_provenance_fields": "; ".join(_missing_provenance(rec)),
                "evidence_available": assessment["evidence"],
                "reports_actual_outcome": str(review.get("reports_actual_outcome") or ""),
                "evidence_directness": str(review.get("directness") or ""),
                "feature_store_pair_present": "yes" if pair_present else "no",
                "feature_store_row_complete": "yes" if row_complete else "no",
                "eligibility": eligibility,
                "eligibility_reason": assessment["reason"],
                "review_submission_tier": assessment["tier"],
                "evidence_required_for_review": assessment["required"],
            }
        )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(out_rows)

    from collections import Counter

    statuses = Counter(r["current_label_status"] for r in out_rows)
    tiers = Counter(r["review_submission_tier"] for r in out_rows)
    print(f"wrote {OUT.as_posix()} ({len(out_rows)} rows)")
    print("statuses:", dict(statuses))
    print("tiers:", dict(tiers))
    print(
        "feature pair present:",
        sum(1 for r in out_rows if r["feature_store_pair_present"] == "yes"),
        "complete:",
        sum(1 for r in out_rows if r["feature_store_row_complete"] == "yes"),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
