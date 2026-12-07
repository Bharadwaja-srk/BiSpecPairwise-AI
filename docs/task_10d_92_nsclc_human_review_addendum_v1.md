# Task 10D.92 — NSCLC Versioned Human Review Addendum

**Package version:** v1.0
**Prepared:** 2026-12-07
**Status:** Review-preparation addendum; no human review recorded
**Authoritative biological decision:** **NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED**
**Qualified human review:** **HUMAN SCIENTIFIC REVIEW PENDING**

## 1. Purpose and relationship to prior documents

This addendum supplements the historical Task 10D.89 package with the evidence recovered or reconciled in Tasks 10D.90 and 10D.91. Preserve the original Task 10D.89 readiness report, questionnaire, and reviewer-response template as historical records; this addendum does not overwrite or revoke them. Use it together with the updated Task 10D.92 questionnaire and the original blank reviewer-response template.

This package prepares evidence for qualified human review. It is not a biological validation, reviewer response, scientific approval, or authorization to infer cell identities. It does not duplicate or alter the independent evidence-recovery work reported in Task 10D.90.

## 2. Current decision and scope

The decision in Task 10D.84 remains authoritative and unchanged:

> **NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED**

No qualified human reviewer response has been found. Keep **HUMAN SCIENTIFIC REVIEW PENDING** until an actual reviewer provides a traceable response. Task 10D.88A reports zero accepted clinical/experimental outcome labels and zero valid pairwise comparison rows; supervised pairwise training remains paused and is outside this package.

This review concerns a computational partition of the GSE131907 lung adenocarcinoma cohort. It does not establish a validated cell-type taxonomy, malignant identity, protein expression, therapeutic efficacy, or clinical target-pair utility.

## 3. Recovered expression representations

Task 10D.90 identified full-gene UMI matrices that had already existed locally; their recorded modification times predate that audit. Task 10D.91 independently inspected HDF5 metadata and selected observation fields without loading the full matrices or changing them.

| Artifact | Representation and dimensions | Review interpretation |
|---|---|---|
| `data/processed/nsclc_raw.h5ad` | CSR `int32` UMI counts; 208,506 cells × 29,634 genes; `nnz=331,860,266`. Its `uns/bspai_nsclc_parse` records source path `data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz`, parser `nsclc-parse/1.0`, and sample-prefixed `Index` join key. | Full-gene processed raw UMI-count matrix. It is not raw sequencing reads/FASTQ. |
| `data/processed/nsclc.stage_filtered.h5ad` | CSR `int32` UMI counts; 208,505 cells × 27,578 genes; `nnz=331,856,673`. | Full-gene filtered UMI-count matrix. Cell order, IDs, `Sample`, `Sample_Origin`, listed cell-annotation columns, and `total_counts` were checked against `data/processed/nsclc.h5ad` and matched. |
| `data/processed/nsclc.stage_hvg.h5ad` | CSR `float32`; 208,505 × 2,000; pre-scaling `log1p(CP10k)` according to Task 10D.90. | Normalized HVG representation; still omits many proposed markers. |
| `data/processed/nsclc.h5ad` | 208,505 × 2,000 scaled/clipped canonical clustering input; 58 `Sample` categories and 29 stored Leiden clusters. | Not a full-gene raw-count matrix and not the preferred input for raw-count marker detection. `obs` has no `patient_id` field. |

**Raw-count terminology:** GEO lists the processed raw UMI count matrix as a supplementary file. The original sequencing reads are distinct data and are reported by GEO as controlled-access because of patient privacy. Thus the locally available matrix supports count-based expression review without implying that raw reads are locally available or unrestricted. See [GEO GSE131907](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE131907) and the [original study](https://doi.org/10.1038/s41467-020-16164-1).

The specifically named output `data/processed/experiments/NSCLC_raw_reconstruction/NSCLC_raw_counts_208505x29634.h5ad` is still absent. The older partial reconstruction remains `FAILED_OR_INCOMPLETE` and is not valid input. The existing full-gene H5ADs are separate pre-existing artifacts, not a successful completion of that failed reconstruction run. Task 10D.91 verified their shapes, sparse storage types, selected metadata alignment, and marker-symbol coverage, but did not recompute checksums or every count value.

Gene-symbol presence is only a coverage check. It does not show that a gene is expressed in a cluster, that its marker interpretation is valid, or that a cluster has a particular identity.

## 4. Marker panel: unresolved and not approved

The current `docs/task_10d_78_nsclc_marker_panel_v1.md` is not suitable for screening or as a validated review panel:

- It declares 52 markers; Section 2 contains 129 table rows and 122 distinct tokens; Sections 2 and 3 contain 143 rows and 123 distinct tokens.
- The file contains literal `\n` sequences rather than ordinary Markdown line breaks, complicating review and parsing.
- Task 10D.90 identified symbol/description and Ensembl-ID errors, including `HDH`, the `FCER2`/`CR2` description conflict, an incorrect `AGER` description, and incorrect Ensembl IDs. `HDC` is present in the full-gene matrices; `HDH` is absent.
- The audited matrix-symbol presence is 83/122 tokens in the canonical HVG matrix, 120/122 in the filtered matrix, and 121/122 in the raw matrix. `HTR1B` is present in raw but absent after filtering; `HDH` is absent from both raw and filtered matrices.

These counts describe candidate-token coverage, not marker results. Do not silently fix or approve panel v1. A qualified biological reviewer must curate and version a corrected panel, resolve aliases/composite entries, verify official identifiers and descriptions, and cite evidence for each lineage panel before screening.

## 5. Sample and patient mapping

Task 10D.90 documents a GEO-derived table with 58 sample records and 44 patient labels. Task 10D.91 confirmed that the table has 58 distinct GSM/sample-alias rows and 44 distinct patient IDs, and that its 58 aliases match the 58 `Sample` categories in the canonical H5AD. The GEO series description independently reports 58 samples from 44 patients. The 10D.91 audit did not re-fetch every GSM record to independently validate all 58 individual patient links.

The persisted `data/processed/nsclc_v2/specimen_patient_crosswalk.csv` remains 22 rows covering 12 patients, and the canonical AnnData `obs` does not contain `patient_id`. Therefore:

- Describe the 58/44 mapping as source-backed and documented in the Task 10D.90 inventory, not as a newly persisted or fully revalidated canonical metadata field.
- Do not infer patient identity from sample-name suffixes.
- Before patient-aware marker summaries, prepare and validate a versioned 58-row crosswalk with GSM accession, local sample alias, patient ID, tissue origin, evidence/source URL, and repeated-sample rules.
- Account for repeated samples: Task 10D.90 reports 14 patients with two samples and 30 with one.

Task 10D.90 reports patient-concentration flags for clusters 11, 12, 17, 18, 19, 21, 23, 24, and 25 (82.3%–100% from one patient under its mapping). These are descriptive concentration findings. They do not prove technical artifact, malignancy, or biological identity.

## 6. C4 and C7 remain unassessed

### C4 — patient recurrence

The existing criteria define C4 using at least three patients with at least 20 cells **expressing the panel**, plus the stated expected-direction requirement. Task 10D.90's patient counts are counts of cluster membership, not panel-expressing cells. Its nine patient-concentration flags therefore cannot be treated as formal C4 failures. With no approved panel or marker screen, C4 remains **UNASSESSABLE**.

### C7 — independent reference concordance

Task 10D.90 identified candidate external studies and corrected earlier accession/study misattributions, but reports zero independent references downloaded, harmonized, or compared locally. C7 remains **UNASSESSABLE**. Candidate study citations alone are not concordance evidence. Any integrated atlas used as a reference must exclude GSE131907-derived cells to preserve independence.

## 7. Marker-screening and cluster evidence status

The existing Task 10D.79 marker summary still has 123 rows, all `NOT_RUN`; no per-cluster marker detection, normalized expression, co-detection, or patient recurrence from panel-expressing cells was recovered. C1–C3 and C8 have no marker-screen evidence; C4 and C7 remain unassessed for the reasons above. All 29 cluster classifications therefore remain not assessable by marker-based criteria. No new marker-screening results are asserted in this addendum.

The reported computational cluster metrics and same-study author-annotation correspondence remain computational/descriptive evidence. They are not independent cell-type validation. The corrected study provenance is GSE131907, Kim et al., *Nature Communications* 2020; prior panel text incorrectly attributes this GEO accession to a different study. The Task 10D.90 recovery report should be consulted for detailed evidence and citations.

## 8. What a qualified reviewer is being asked to assess

The updated questionnaire asks the reviewer to assess:

1. Whether the distinction between processed UMI counts and raw sequencing reads is clear and scientifically appropriate.
2. Whether the recovered H5AD provenance and structural checks are adequate for a future marker screen, and what additional integrity checks are needed.
3. How the defective marker panel should be scientifically re-curated, including correct symbols, identifiers, shared markers, and composite entries.
4. Whether the 58/44 GEO-derived mapping is sufficiently traceable, what record-level checks are still needed, and how repeated specimens should be grouped.
5. How to interpret the patient-concentration observations without turning them into identity or artifact claims.
6. Why C4 must remain unassessed until panel-expressing cells are counted by patient.
7. Which independent reference is compatible, and what overlap exclusions and harmonization checks are required for C7.
8. Whether the unchanged decision is appropriately cautious and which evidence is required before reconsideration.

Recommended expertise collectively includes thoracic/NSCLC biology or pathology, single-cell transcriptomics, tumour immunology/microenvironment, computational biology/statistical validation, and patient/tissue/batch provenance.

## 9. Reviewer guardrails and status

The reviewer may evaluate the evidence and recommend follow-up. The reviewer must not be asked to endorse marker-expression findings that have not been calculated. No reviewer identity, credentials, affiliation, conflicts, response, date, or approval is prefilled or implied. A real qualified reviewer must complete the original response template and identify the materials actually inspected.

**Current conclusion:** the package is prepared for qualified human review of evidence boundaries and required work. It does not establish biological validation. Keep the final decision **NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED** and review status **HUMAN SCIENTIFIC REVIEW PENDING**.

## 10. Reviewer document index and source records

### 10.1 Operative review package (authoritative reading order)

| Order | Document | Role |
|---|---|---|
| 1 | `docs/task_10d_84_nsclc_final_biological_validation_decision.md` | Authoritative biological decision (**unchanged**) |
| 2 | `docs/task_10d_92_nsclc_human_review_addendum_v1.md` | Package overview, consolidated evidence limitations, and document index |
| 3 | `docs/task_10d_92_nsclc_human_review_questionnaire_v2.md` | **Authoritative operative questionnaire** (11 neutral items; supersedes Task 10D.89 questionnaire) |
| 4 | `docs/task_10d_89_nsclc_reviewer_response_template.md` | **Authoritative operative blank reviewer response template** (remains completely blank) |
| 5 | `docs/task_10d_98_nsclc_remaining_evidence_gap_assessment.md` | Remaining evidence gap assessment and C1–C8 gate status |
| 6 | `docs/task_10d_107_nsclc_scientific_evidence_reassessment.md` | Independent AI-assisted scientific evidence reassessment (**not** qualified human review) |
| 7 | `docs/task_10d_107_nsclc_claim_evidence_matrix.csv` | Claim-level evidence matrix (`CLM-001`–`CLM-050`) |
| 8 | `docs/task_10d_107_nsclc_remaining_validation_gaps.md` | Prioritized NSCLC validation gap registry (`GAP-*`) |
| 9 | `docs/task_10d_110_three_dataset_human_review_coordination_audit.md` | Cross-dataset review coordination audit (NSCLC sections only) |
| 10 | `docs/task_10d_111_nsclc_human_review_package_implementation_report.md` | Implementation record of NSCLC review package corrections (supplements `docs/task_10d_111_nsclc_human_review_package_corrections.md`) |

### 10.2 Historical records (read-only; not to be issued as the operative instrument)

| Document | Status |
|---|---|
| `docs/task_10d_89_nsclc_human_review_readiness.md` | Historical readiness report; superseded in scope by this addendum |
| `docs/task_10d_89_nsclc_human_review_questionnaire.md` | **SUPERSEDED** by `task_10d_92_nsclc_human_review_questionnaire_v2.md`; banner added in Task 10D.111, body unchanged |
| `docs/task_10d_79_nsclc_marker_screening_summary.csv` | 123 rows, all `NOT_RUN` |
| `docs/task_10d_79_nsclc_cluster_classifications.csv` | All 29 clusters not assessable |

### 10.3 Supporting evidence trail

- `docs/task_10d_90_nsclc_biological_evidence_recovery_report.md`
- `docs/task_10d_90_nsclc_evidence_inventory.md`
- `docs/task_10d_78_nsclc_marker_panel_v1.md` (defective; not approved)
- `docs/task_10d_78_nsclc_validation_criteria_v1_1.md`
- `docs/task_10d_100_nsclc_marker_panel_remediation_report.md`
- `docs/task_10d_100_nsclc_marker_panel_v2.md` (candidate only; not approved, no screening run)
- `docs/task_10d_100_nsclc_marker_source_inventory.md`
- `docs/task_10d_88a_pairwise_training_data_availability_audit.md`
- GEO GSE131907 and Kim et al. DOI links listed above

### 10.4 Task-workspace reports not present in project `docs/`

These two reports exist only in the originating task workspace. Their locations were verified during Task 10D.111 (files present, non-zero size, correct titles); they are not in the project repository `docs/` folder.

- **Task 10D.91 reconciliation:**
  `C:\Users\Bharadwaja\Documents\Codex\2026-12-04\continue-bispecpairwise-ai-task-10d-14\outputs\task_10d_91_nsclc_evidence_reconciliation.md`
- **Task 10D.93 package audit:**
  `C:\Users\Bharadwaja\Documents\Codex\2026-12-04\continue-bispecpairwise-ai-task-10d-14\outputs\task_10d_93_nsclc_human_review_package_final_audit.md`

The Task 10D.91 findings used in Sections 3–5 of this addendum are paraphrased and qualified here; the reviewer does not need the workspace file to assess the package, but should be told it is an external-workspace report if cited.

## 11. Consolidated NSCLC Evidence Limitations and Governance Boundaries

All reviewers must weigh the six dataset-wide limitations below before assessing any individual cluster or question:

1. **Defective marker panel (`52` declared vs `123` actual tokens):** `docs/task_10d_78_nsclc_marker_panel_v1.md` declares `52` markers, whereas auditing extracts `129` rows / `122` unique symbols in Section 2 and `143` rows / `123` distinct tokens overall (including composite `S100A8/A9`), alongside `315` literal `\n` sequences, absent `HDH` (`HDC` present), `FCER2`/`CR2` and `AGER`/`AGTRAP` conflations, and Ensembl-ID errors. The remediation candidate `docs/task_10d_100_nsclc_marker_panel_v2.md` (`18` provisional core symbols) remains unapproved. Formal C1–C3 screening is **`NOT_RUN`** (`123` rows).
2. **Incomplete persisted patient crosswalk (`22 / 58` samples):** Canonical `data/processed/nsclc.h5ad` and full-gene count objects (`nsclc_raw.h5ad`, `nsclc.stage_filtered.h5ad`) lack a `patient_id` column in `obs`. The only persisted crosswalk (`data/processed/nsclc_v2/specimen_patient_crosswalk.csv`) covers **`22` of `58` samples (`12` patients)**. While `Task 10D.90` documented a `58`-sample / `44`-patient GEO-derived mapping (`14` two-sample, `30` one-sample patients), `Task 10D.91` explicitly qualified that every individual GSM record was not re-fetched, and no versioned `58`-row crosswalk exists on disk.
3. **Patient concentration & origin concentration flags:** Under the unpersisted `44`-patient GEO mapping, `9` clusters (`11, 12, 17, 18, 19, 21, 23, 24, 25`) show `82.3%–100.0%` single-patient concentration, and `12` clusters show `>80%` single `Sample_Origin` (`C5` flags across `4` distinct tissue dissociation protocols). These are descriptive flags only—neither artifact proof nor malignant/cell-identity proof.
4. **Missing independent reference datasets (`0` local comparisons):** Candidate references (Lambrechts 2018, Zilionis 2019, Leader 2021, Bischoff 2021, Travaglini 2020 healthy lung, LuCA/HLCA excluding `GSE131907`) are identified in literature tables only; **zero** external reference matrices have been downloaded, harmonized, or compared against BSPAI NSCLC clusters.
5. **Unassessed `C4` / `C7` (and blocked `C1`–`C3`) validation criteria:** Because `C1`–`C3` have `0` executed screening rows, `C4` (patient recurrence requiring `>=3` patients with `>=20` *panel-expressing* cells and expected direction) remains **UNASSESSED**, `C7` (independent reference concordance) remains **BLOCKED**, and all `29` Leiden clusters remain **not assessable** for marker-based lineage assignment.
6. **Absence of an approved scientific endpoint and pairwise labels:** `Task 10D.88A` and `data/training/nsclc_v2_3/endpoint_assessment.json` confirm **`0` accepted pairwise labels**, **`0` validated pairwise comparison rows** (`pairwise_comparisons.csv` empty), and `NO_DEFENSIBLE_PAIRWISE_ENDPOINT`. Technical RNA matrix availability (`nsclc_raw.h5ad`, `nsclc.stage_filtered.h5ad`) does not authorize target-pair ranking, efficacy/safety claims, or supervised training.

### Boundary Between AI-Assisted Reassessment and Qualified Human Review

- All local audits and syntheses in this package (`Task 10D.90`, `Task 10D.91`, `Task 10D.93`, `Task 10D.98`, `Task 10D.100`, `Task 10D.107`, `Task 10D.110`, and `Task 10D.111`) are **AI-assisted technical/documentation reviews only**.
- AI-assisted reassessment cannot curate clinical/biological panels, resolve `FCER2`/`HDH`/`AGER` domain intent, adjudicate `C5` origin exceptions, validate malignancy, or approve cluster biology. Qualified human scientific review remains **`HUMAN SCIENTIFIC REVIEW PENDING`** until a signed response from independent domain experts is returned via `docs/task_10d_89_nsclc_reviewer_response_template.md`.

No source data, matrices, labels, cluster assignments, or model files were modified in preparing this addendum.

**Index and limitations update (Task 10D.111, 2026-12-07):** Section 10 was expanded into a complete reviewer index (including `Task 10D.98`, `Task 10D.107`, and verified external-workspace paths for `Task 10D.91`/`10D.93`), and Section 11 added consolidated limitations and AI-vs-human governance boundaries. No evidence statement, classification, or decision in Sections 1–9 was changed. See `docs/task_10d_111_nsclc_human_review_package_implementation_report.md` (and `docs/task_10d_111_nsclc_human_review_package_corrections.md`).
