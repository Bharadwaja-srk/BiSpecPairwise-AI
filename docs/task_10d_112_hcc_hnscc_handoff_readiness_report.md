# Task 10D.112 — HCC and HNSCC Human Reviewer Handoff Readiness Report

**Task scope:** Reviewer coordination and handoff package preparation only — **NOT** biological validation, scientific adjudication, or qualified human review.  
**Preserved authoritative decisions (unchanged):**
- **HCC (`GSE156625`):** `PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING`
- **HNSCC (`GSE164690`):** `PARTIALLY BIOLOGICALLY SUPPORTED — BROAD-LINEAGE MARKER SUPPORT ONLY — HUMAN REVIEW PENDING`
- **Downstream feature readiness / target ranking / pairwise ML:** `BLOCKED` / `NO-GO` across both indications (`Task 10D.23`, `10D.67`, `10D.88A`, `10D.104`, `10D.108`, `10D.109`)

---

## 1. Executive Handoff Decision

Two **separate, disease-specialist human review handoff packages** have been prepared cleanly from audited local documents without merging HCC and HNSCC scientific assessments:

| Indication Package | Handoff Guide Created | Specialist Expertise Required | Bounded Expert Review Readiness | External Reference Computational Reproduction Readiness | Human Review Status |
|---|---|---|---|---|---|
| **HCC (`GSE156625`)** | `docs/task_10d_112_hcc_human_reviewer_handoff.md` | Hepatopathology, liver cancer biology, single-cell transcriptomics (+ hepatic/T-NK immunology) | **READY TO SHARE** *(with explicit disclosure of absent `GSE149614` files & unknown overlap)* | **NOT REPRODUCIBLE IN CHECKOUT** (`reference_inputs/task_10d_73_gse149614_v1/` absent in repository) | **`HUMAN SCIENTIFIC REVIEW PENDING`** |
| **HNSCC (`GSE164690`)** | `docs/task_10d_112_hnscc_human_reviewer_handoff.md` | Head-and-neck pathology, tumour immunology, single-cell transcriptomics (+ sorting/case provenance) | **READY TO SHARE** *(Task `10D.97` Item 5 fix verified intact; disclose `26/73` HVG dropouts, `+8,835` count gap, `C13` `86.2%` `HN01` skew)* | **NO INDEPENDENT REFERENCE COMPARISON DONE** (`GSE103322` / `GSE172577` literature-cited only; absent locally) | **`HUMAN SCIENTIFIC REVIEW PENDING`** |

Consistent with `docs/task_10d_110_three_dataset_human_review_coordination_audit.md` (§6.5 & §7), **HCC and HNSCC must be routed to separate, independent disease-specific specialist reviewers or panels**. Combining them into one scientific review risks cross-disease confusion (e.g., applying HNSCC's `2,000`-HVG pan-T omission or scaled signal rules to HCC's full-gene count reconstruction, or assuming HCC's `GSE149614` comparison applies to HNSCC).

---

## 2. Complete Source Document Existence, Readability & Blank-Template Audit

All `26` referenced source files and both `10D.112` handoff files were verified directly on disk (`docs/`) as UTF-8 readable, internally consistent, and unmodified relative to existing classifications and blank review templates:

### 2.1 HCC Source Package Verification (`13` Existing Files + `1` Missing Checkout Reference Directory)

| Role / Reference | File Path | Exists / Size | Status / Provenance Role |
|---|---|---:|---|
| Consolidated validation report | `docs/task_10d_86_hcc_final_biological_validation_and_human_review.md` | Present (`28,307` B) | Authoritative `21`-cluster record (`5/8/5/3/0`), `HN1` exclusion, SHA-256 verification |
| Readiness report | `docs/task_10d_103_hcc_human_review_readiness_report.md` | Present (`9,676` B) | Bounded share readiness (`READY TO SHARE`), missing `GSE149614` disclosure |
| Reviewer questionnaire | `docs/task_10d_103_hcc_human_review_questionnaire.md` | Present (`5,744` B) | `11` neutral items; `0` checked boxes; `PENDING` verified |
| Reviewer response template | `docs/task_10d_103_hcc_reviewer_response_template.md` | Present (`3,794` B) | Blank official intake form (`0` checked boxes; no reviewer fields filled) |
| AI-assisted reassessment | `docs/task_10d_108_hcc_scientific_evidence_reassessment.md` | Present (`28,222` B) | Reassessment of all `21` clusters, `T/NK` limits, `C15`/`17–20` skew |
| Claim-evidence matrix | `docs/task_10d_108_hcc_claim_evidence_matrix.csv` | Present (`17,853` B) | `50` structured claims (`CLM-001`–`CLM-050`) |
| Remaining validation gaps | `docs/task_10d_108_hcc_remaining_validation_gaps.md` | Present (`18,756` B) | `20` prioritized gaps (`GAP-IR/LR/PR/OV/CT/PP/GV`) |
| Corrected v4 analysis & panel/criteria | `docs/task_10d_73_hcc_final_biological_validation_report.md`, `..._marker_panel_v1.md`, `..._validation_criteria.md` | Present (`26,798` / `21,300` / `7,208` B) | `54`-gene positive panel + frozen `v1.1` criteria (`980164b3...`) |
| Supporting decision & limitations | `docs/task_10d_74_hcc_remaining_limitations_and_review_readiness.md`, `10d_75...`, `10d_76...` | Present (`22,133` / `19,405` / `25,850` B) | Detailed limitations (`74`, `76`); note `10D.75` is superseded historical package |
| Coordination audit | `docs/task_10d_110_three_dataset_human_review_coordination_audit.md` | Present (`46,005` B) | Cross-dataset readiness & separate specialist review mandate |
| **New HCC handoff guide** | `docs/task_10d_112_hcc_human_reviewer_handoff.md` | Created (`19,709` B) | Reading order, hepatopathology/HCC specialist criteria, disclosures, checklist |
| **External reference checkout dir** | `reference_inputs/task_10d_73_gse149614_v1` | **ABSENT in repo checkout** | Confirmed missing (`reassess_local_hcc_clusters_v2.py` & `v4.json` cannot be recomputed locally) |

### 2.2 HNSCC Source Package Verification (`13` Existing Files + `1` Verified Task 10D.97 Edit)

| Role / Reference | File Path | Exists / Size | Status / Provenance Role |
|---|---|---:|---|
| Initial validation report & companion docs | `docs/task_10d_87_hnscc_initial_biological_validation_report.md`, `..._marker_panel_v1.md`, `..._validation_criteria_v1.md`, `..._metadata_completeness.md`, `..._evidence_provenance_inventory.md` | Present (`14,267` / `7,047` / `4,732` / `3,912` / `6,586` B) | Authoritative `27`-cluster screen (`6/14/4/3/0`), `73`-gene panel (`47` present / `26` absent), `18` `HN` cases / `51` GSMs |
| Readiness report | `docs/task_10d_95_hnscc_human_review_readiness.md` | Present (`9,301` B) | Clustering sidecar summary, fraction breakdown (`18`/`18`/`15`), scope boundaries |
| Reviewer questionnaire (`Task 10D.97`-corrected) | `docs/task_10d_95_hnscc_human_review_questionnaire.md` | Present (`7,792` B) | `11` neutral items; `0` checked boxes; verified `11`-line diff replacing legacy Item 5 (`"Confirm that..."`) with neutral open questions |
| Reviewer response template | `docs/task_10d_95_hnscc_reviewer_response_template.md` | Present (`3,217` B) | Blank official intake form (`0` checked boxes; no reviewer fields filled) |
| Independent package audit | `docs/task_10d_96_hnscc_human_review_package_independent_audit.md` | Present (`9,026` B) | `PASS WITH MINOR CORRECTIONS` (`1,971` marker rows & `51` GSMs verified); originated Item 5 fix |
| AI-assisted reassessment | `docs/task_10d_109_hnscc_scientific_evidence_reassessment.md` | Present (`39,271` B) | Verifies `27` clusters, `C13` (`86.2%` `HN01`), `hnscc_leiden.h5ad` raw diagnostics on `26` missing genes, `C10`/`C23`/`C26`/`C21` (`E1`/`E7`), FACS carryover |
| Claim-evidence matrix | `docs/task_10d_109_hnscc_claim_evidence_matrix.csv` | Present (`33,731` B) | `39` structured claim rows (`27` clusters `CL-00`–`CL-26` + `12` dataset rows `DS-01`–`DS-12`) |
| Remaining validation gaps | `docs/task_10d_109_hnscc_remaining_validation_gaps.md` | Present (`16,405` B) | `11` prioritized gaps (`GAP-HNSCC-01`–`11`) |
| Coordination audit | `docs/task_10d_110_three_dataset_human_review_coordination_audit.md` | Present (`46,005` B) | Cross-dataset readiness & separate specialist review mandate |
| **New HNSCC handoff guide** | `docs/task_10d_112_hnscc_human_reviewer_handoff.md` | Created (verified on disk) | Reading order, HNSCC pathology/immunology criteria, Task `10D.97` note, disclosures, checklist |

---

## 3. Side-by-Side Operational Comparison (Without Merging Scientific Assessments)

This table compares **administrative logistics and risk controls** across the two separate packages so coordinators keep both reviews uncontaminated:

| Coordination Dimension | HCC Package (`GSE156625`) | HNSCC Package (`GSE164690`) | Coordination Control |
|---|---|---|---|
| **Specialist panel** | Hepatopathology + liver cancer biology + scRNA-seq (+ hepatic T/NK immunology) | Head-and-neck pathology + tumour immunology + scRNA-seq (+ sorting/provenance) | Recruit **two completely separate reviewer pools** (`Task 10D.110 §6.5`). |
| **Authoritative baseline** | `Task 10D.86` (`5` Sup / `8` Part / `5` Amb / `3` NotAss / `0` Unsup across `21` clusters, `73,589` cells) | `Task 10D.87` (`6` Sup / `14` Part / `4` Amb / `3` NotAss / `0` Unsup across `27` clusters, `143,441` cells) | Supply disease-specific Tier 1 reading order only. |
| **Primary matrix trap to warn reviewer against** | `obs.n_counts` sums `19,852` legacy genes while `Task 10D.73 v4` uses `33,694` reconstructed genes (`21,435`-cell diff) | `hnscc.h5ad` is `2,000`-HVG z-scored (`-5.6838` to `10.0`, clipped, no exact zeros) and drops all `4` pan-T / `3` CD4 genes | Highlight scale caveats explicitly in transmittal notes. |
| **Primary patient/sample trap** | `58` specimens != `58` patients (`14` HCC patients `P1–P11,P13–P15`); `HN1` (`388` cells) excluded; `C18–20` single-patient (`>=97.7%`), `C15` threshold-sensitive (`59.9%`) | `51` GSM libraries != `51` patients (`18` `HN` cases; `HN02–04` lack `CD45−`); `C13` `86.2%` `HN01` inside Supported; `C14/17/18/19/21/22` skewed | State biological replication denominator explicitly (`14` vs `18`). |
| **Primary normal/comparator gap** | Adjacent-normal (`15,947`) + `HN1` (`388`) exist locally, **but** `GSE149614` reproduction files are absent & participant overlap is unknown | **Zero** normal head-and-neck tissue locally (`PBL` is blood; `CD45−` is non-immune tumor sort); `GSE103322`/`GSE172577` absent locally | Disclose missing comparators upfront; never extrapolate across datasets. |
| **Questionnaire validity check** | `11` items + `"Cannot assess — insufficient evidence"` valid (`Task 10D.103`) | `11` items + `"Cannot assess — insufficient evidence"` valid (`Task 10D.95` + `10D.97` fix) | Confirm `0` pre-selected checkboxes before dispatch. |

---

## 4. Operational Dispatch & Post-Review Governance Protocol

1. **Pre-Dispatch Package Freeze:** Bundle only disease-specific files (`docs/task_10d_112_<disease>_human_reviewer_handoff.md` + Tier 1 docs listed therein), compute/record SHA-256 checksums, and verify blank template status.
2. **Independent Recruitment & COI Clearance:** Recruit separate hepatopathology/HCC and head-and-neck/HNSCC specialists uninvolved in BSPAI pipeline execution; record independence and conflicts of interest prior to transmitting materials.
3. **Bounded Review Execution:** Remind reviewers that `Cannot assess — insufficient evidence` is an explicitly encouraged response where reproduction inputs, full-gene normalized tables, CNV calls, or reference matrices are missing, and request citation of external literature or evidence for every item.
4. **Verbatim Archiving & Governance Gate:** When signed responses return, archive each reviewer's original document verbatim alongside this readiness record. Do **not** alter `PARTIALLY BIOLOGICALLY SUPPORTED` statuses unless a formal post-review scientific governance review evaluates all reviewer findings and executes mandated follow-up analyses (`GSE149614` restoration/T-NK resolution for HCC; full-gene normalized re-scoring + `134,606` barcode reconciliation + CNV/reference comparison for HNSCC).

---

## 5. Governance Compliance and Preservation Statement

- **No biological validation or adjudication performed:** Zero marker calculations, cluster reclassifications, or reference mappings were executed.
- **No fabricated reviewer records:** Zero reviewer names, affiliations, credentials, responses, dates, or approvals were created; all questionnaires and response templates remain completely blank.
- **Existing statuses preserved unchanged:** HCC remains `PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING`; HNSCC remains `PARTIALLY BIOLOGICALLY SUPPORTED — BROAD-LINEAGE MARKER SUPPORT ONLY — HUMAN REVIEW PENDING`; downstream pairwise ML/ranking remains `BLOCKED` / `NO-GO`.
- **Worktree & Git preservation:** Zero source datasets, clustering outputs, questionnaires, response templates, or pre-existing worktree edits were modified; no commits or pushes were performed. Verification checks (`git diff --check` and deliverable readability/existence checks) are executed immediately following creation of this report.
