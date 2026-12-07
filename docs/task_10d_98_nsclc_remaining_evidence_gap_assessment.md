# Task 10D.98 — NSCLC Remaining Evidence Gap Assessment

**Audit date:** 2026-12-07
**Scope:** Read-only evidence reconciliation; no new biological validation
**NSCLC evidence-recovery status:** **PARTIALLY RECOVERED — BIOLOGICAL VALIDATION REMAINS BLOCKED**
**Task 10D.84 decision:** **NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED**
**Qualified human review:** **HUMAN SCIENTIFIC REVIEW PENDING**

## 1. Executive decision

Tasks 10D.90–10D.93 materially improved the *availability and documentation* of NSCLC evidence: full-gene processed raw UMI-count H5ADs already exist locally, sample-origin metadata are available, and Task 10D.90 documented a GEO-derived mapping of 58 sample aliases to 44 patient labels. This does not amount to marker screening, independent biological validation, or completed human review.

The central biological gate remains blocked. The marker panel is internally inconsistent and malformed, the 123 previously planned screening rows are still `NOT_RUN`, and all 29 clusters remain not assessable under the marker-based criteria. The persistent crosswalk is still only 22 rows/12 patients; the full 58/44 mapping is documented in a report but is not a reusable 58-row local crosswalk or canonical `patient_id` field. Task 10D.91 did not independently re-fetch all 58 GEO patient records. C4 therefore remains unassessed, and C7 remains blocked because no independent reference is staged or compared.

**No change is justified to Task 10D.84.** Keep biological claims and cluster identities unvalidated, keep human review pending, and keep supervised pairwise training paused. Task 10D.94 remains skipped; this assessment does not reopen it.

## 2. Scope and records inspected

### Project reports and criteria

- `docs/task_10d_84_nsclc_final_biological_validation_decision.md`
- `docs/task_10d_90_nsclc_biological_evidence_recovery_report.md`
- `docs/task_10d_90_nsclc_evidence_inventory.md`
- `outputs/task_10d_91_nsclc_evidence_reconciliation.md` — available in the task workspace, not in project `docs/`
- `docs/task_10d_92_nsclc_human_review_addendum_v1.md`
- `docs/task_10d_92_nsclc_human_review_questionnaire_v2.md`
- `outputs/task_10d_93_nsclc_human_review_package_final_audit.md` — available in the task workspace, not in project `docs/`
- `docs/task_10d_88a_pairwise_training_data_availability_audit.md`
- `docs/task_10d_89_nsclc_human_review_readiness.md`
- `docs/task_10d_89_nsclc_human_review_questionnaire.md`
- `docs/task_10d_89_nsclc_reviewer_response_template.md`
- `docs/task_10d_78_nsclc_marker_panel_v1.md`
- `docs/task_10d_78_nsclc_validation_criteria_v1_1.md`
- `docs/task_10d_79_nsclc_local_marker_screening_report.md`
- `docs/task_10d_79_nsclc_marker_screening_summary.csv`
- `docs/task_10d_79_nsclc_cluster_classifications.csv`
- `docs/task_10d_79_nsclc_sample_origin_assessment.csv`

No Task 10D.91 or Task 10D.93 report was found in project `docs/`; both were found in the task workspace `outputs` directory. No Task 10D.94 remediation was performed.

**Path clarification (Task 10D.111, 2026-12-07):** the two workspace reports listed above were located and title-verified at `C:\Users\Bharadwaja\Documents\Codex\2026-12-04\continue-bispecpairwise-ai-task-10d-14\outputs\task_10d_91_nsclc_evidence_reconciliation.md` and `...\outputs\task_10d_93_nsclc_human_review_package_final_audit.md`. They remain outside the project repository. Also note that `docs/task_10d_89_nsclc_human_review_questionnaire.md` is **SUPERSEDED** by `docs/task_10d_92_nsclc_human_review_questionnaire_v2.md`; the Task 10D.89 response template remains the operative (blank) response form.

### Local artifacts

- `data/processed/nsclc.h5ad`
- `data/processed/nsclc_raw.h5ad`
- `data/processed/nsclc.stage_qc.h5ad`
- `data/processed/nsclc.stage_filtered.h5ad`
- `data/processed/nsclc.stage_hvg.h5ad`
- `data/processed/nsclc_feat.h5ad`
- `data/processed/nsclc_v2/nsclc_log1p_norm.h5ad`
- `data/processed/nsclc_v2/specimen_patient_crosswalk.csv`
- `data/processed/nsclc_v2/processing_manifest.json`
- `data/processed/experiments/NSCLC_raw_reconstruction/.NSCLC_raw_counts_20261206T214046Z_e4564f2d.partial.h5ad`
- `data/processed/experiments/NSCLC_task_10d_79/run_status_20261206T214046Z_e4564f2d.json`
- `data/processed/experiments/NSCLC_task_10d_79/metadata_assessment_12cc2e39.json`
- `data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz`
- `data/raw/GSE131907_Lung_Cancer_cell_annotation.txt.gz`
- `data/raw/GSE131907_Lung_Cancer_normalized_log2TPM_matrix.rds.gz`
- `data/training/nsclc_v2_3/endpoint_assessment.json`
- `data/training/nsclc_v2_3/pairwise_comparisons.csv`

## 3. Evidence recovery inventory

The current H5ADs were opened in read-only HDF5 mode for structural and observation-metadata inspection. No full expression matrix was materialized, rescanned, or changed. Matrix-wide hashes were not recomputed in this assessment.

| Artifact | Current observed representation | Metadata/provenance and use limits |
|---|---|---|
| Canonical `data/processed/nsclc.h5ad` | 208,505 × 2,000 dense `float64`; 58 `Sample` categories; 7 `Sample_Origin` categories; 29 Leiden values | Scaled/clipped HVG clustering input. Observation metadata has no `patient_id`. It is not a full-gene count matrix. |
| `data/processed/nsclc_raw.h5ad` | 208,506 × 29,634 CSR; `int32`; 331,860,266 stored entries; 58 `Sample` categories | `uns/bspai_nsclc_parse` identifies the GEO UMI matrix source and parser lineage. This is processed raw UMI counts, not raw sequencing reads/FASTQ. One raw-only cell is documented in Tasks 10D.90/91. No `patient_id` in `obs`. |
| `data/processed/nsclc.stage_qc.h5ad` | 208,506 × 29,634 CSR; `int32`; same stored-entry count as raw; 58 samples | Full-gene UMI count checkpoint with QC fields; no patient field. |
| `data/processed/nsclc.stage_filtered.h5ad` | 208,505 × 27,578 CSR; `int32`; 331,856,673 stored entries; 58 samples | Read-only chunk comparison in this audit found exact equality to the canonical cell order and values for `Index`, `Sample`, `Sample_Origin`, `Cell_type`, `Cell_type.refined`, `Cell_subtype`, and `total_counts`. This establishes metadata alignment for the filtered/canonical pair, not marker validity. |
| `data/processed/nsclc.stage_hvg.h5ad` | 208,505 × 2,000 CSR; `float32`; 58 samples | Intermediate HVG representation; its stored scale is not used here to claim marker-screen results. No patient field. |
| `data/processed/nsclc_feat.h5ad` | 88,144 × 29,634 CSR; `int32`; 22 sample categories | Primary/distant lung subset, not the full 58-sample cohort. No `patient_id` in this artifact’s `obs`. |
| `data/processed/nsclc_v2/nsclc_log1p_norm.h5ad` | 88,144 × 29,634 CSR; `float32`; 22 sample categories | Manifest records per-cell normalization to 10,000 and natural `log1p`; the artifact has `patient_id` and `geo_accession`, but only for the 22-sample/12-patient subset. It does not supply a full-cohort crosswalk. |
| Persistent crosswalk CSV | `specimen_patient_crosswalk.csv`: 22 rows, 12 unique patient IDs | Covers only 22 GSM/sample records. It is not the 58-row mapping described by Task 10D.90. |
| Partial reconstruction | 144,431,591-byte HDF5 file with a stored 208,505 × 29,634 CSC shape, but only 96,058,476 stored entries | Run status is `FAILED_OR_INCOMPLETE`, with “Available RAM below 1 GB; stopping stream.” HDF5 readability does not make this partial output complete or valid. Do not use it as a reconstructed matrix. |

The original raw UMI text table and cell annotation table are present locally. The normalized log2TPM RDS is also present. This audit checked file presence and size, not the RDS object or the full values in any matrix. The complete GEO sample-characteristics export for GSM3827114–GSM3827171 was not found as a separate local metadata artifact.

### Verified versus report-derived claims

- **Verified directly here:** current H5AD presence, dimensions, storage metadata, `obs` fields and category counts; absence of `patient_id` from the canonical and full-cohort count objects; 22-row persistent crosswalk; exact filtered/canonical observation alignment for the fields listed above; 203 sample-origin rows covering 29 clusters × 7 origins; zero C5 exception adjudications; 123 screening rows all `NOT_RUN`; 29 classification rows all `Not assessable`; zero rows in the formal v2.3 pairwise comparison CSV; endpoint-assessment JSON decision.
- **Recovered and documented, but not fully independently reproduced here:** the 58/58 GSM-to-patient table and 44-patient distribution in Task 10D.90; its full row-level patient assignments and the reported per-patient cluster concentration percentages. Task 10D.91 independently checked that 58 aliases match canonical `Sample` categories and reviewed GEO cohort-level and selected-record evidence, but explicitly did not re-fetch every individual GSM record.

## 4. Marker evidence limitations

The panel remains unsuitable for formal C1–C3 screening and was not repaired or normalized in this task.

- It declares **52** markers, but Task 10D.91 parsed **122 unique tokens in Section 2** and **123 distinct tokens when the ambiguity table is included** (129 Section-2 rows; 143 total rows including ambiguity entries).
- Reported gene-symbol coverage is **121/122** in the full raw UMI matrix, **120/122** in the filtered matrix, and **83/122** in the canonical 2,000-HVG matrix. These are matrix-presence figures, not expression/detection results.
- `HDH` versus `HDC` is unresolved: `HDH` is not present; `HDC` is present. The panel’s `FCER2`/`CR2` description and `AGER` annotation are identified as labeling errors. Multiple Ensembl identifiers are wrong. The panel also claims 14 RP/AC/CTD loci where the recovery audit found no matching claimed loci.
- Task 10D.91 reports malformed panel text: 315 literal `\n` sequences but only 7 actual line breaks. This impairs reliable parsing and review.
- The Task 10D.79 marker summary has **123 rows, all `NOT_RUN`**. No detection fractions, normalized expression summaries from the panel, same-cell co-detection, or marker-based cluster conclusions exist. Its cluster table has 29 rows, all `Not assessable`.

Consequently, matrix coverage cannot be treated as observed marker expression, biological marker validity, or cluster identity. Formal C1–C3 calculations require a scientifically curated and approved versioned panel, clear alias/identifier handling, and an adequate resource preflight. This report does not reopen or perform Task 10D.94.

## 5. Patient and sample provenance

- Task 10D.90 reports that GEO GSM3827114–GSM3827171 resolve 58 sample aliases to 44 patient labels: 14 patients with two samples and 30 with one. It reports no inferred IDs and no mismatch against the 22-row subset crosswalk or `Sample_Origin`.
- The persistent `data/processed/nsclc_v2/specimen_patient_crosswalk.csv` remains **22 rows / 12 patients**. Canonical `nsclc.h5ad` has 58 `Sample` categories but no `patient_id`; neither the full raw nor filtered count H5AD contains that field. The normalized v2 object contains patient IDs only for the 22-sample subset.
- The 58/44 map is therefore **source-backed and documented in Task 10D.90, but not independently reproduced in full by Task 10D.91 or this assessment and not persisted as a reusable full-cohort crosswalk**. A reviewer should not treat the report table as a canonical metadata field. Verify all 58 source records and preserve a versioned GSM-to-local-sample-to-patient crosswalk before patient-level marker recurrence calculations.
- Task 10D.90 reports nine patient-concentrated clusters: 11, 12, 17, 18, 19, 21, 23, 24, and 25 (82.3%–100.0% of cells from one patient under its mapping). These are descriptive composition findings only; they do not establish biological state, technical artifact, or causation.
- Those nine patient-concentration findings are distinct from C5 sample-origin flags. The current origin file has **12 clusters** with an origin above 80% (5, 11, 12, 15, 17, 18, 19, 21, 23, 24, 25, 28). No expected-origin exception is adjudicated. Task 10D.90 reports four dissociation protocols across tissue origins, which complicates interpretation.

## 6. C1–C7 validation criteria

| Criterion | Evidence available | Evidence missing / limitation | Current status | Can be addressed without panel remediation? |
|---|---|---|---|---|
| **C1 — Per-gene detection fraction** (≥1 UMI in ≥20% of cluster cells) | Full-gene integer UMI matrices are available; coverage is reported for 121/122 panel tokens in raw counts. | Panel is defective/unapproved; no per-cluster expression calculations. All summary rows remain `NOT_RUN`. | **BLOCKED** | **No.** A valid, reviewed gene list is required. |
| **C2 — Panel prevalence** (≥2 qualifying genes and relative panel signal) | Matrix inputs exist. | Depends on valid C1 detections and a defined comparison cluster; neither was computed. | **BLOCKED** | **No.** Requires panel remediation and C1. |
| **C3 — Same-cell co-detection and recurrence** | Count-scale matrices are available. | No same-cell panel co-detection or patient recurrence calculation; no approved panel; full reusable patient mapping absent. | **BLOCKED** | **No.** Requires panel remediation and validated patient grouping. |
| **C4 — Patient recurrence** (≥3 patients with ≥20 panel-expressing cells and expected direction in ≥70%) | Task 10D.90 documents 58/44 mapping and cluster-membership concentration; Task 10D.91 qualifies its independent verification. | No panel-expressing-cell counts by patient. Counts of ≥20 cluster cells do **not** meet the criterion. Full crosswalk is not persisted or independently verified across all records. | **NOT ASSESSED** | **No.** Requires a valid panel screen and reusable patient crosswalk. |
| **C5 — Sample-origin concentration and expected-origin exception** | `task_10d_79_nsclc_sample_origin_assessment.csv` has 203 rows: each of 29 clusters across seven origins. Twelve clusters have >80% single-origin flags. | No C5 exception adjudication (0 recorded); four reported dissociation protocols add technical ambiguity. | **PARTIAL** | **Yes, for descriptive origin distributions and flags.** No, for adjudicating expected biological origin without expert review. |
| **C6 — Tumor/non-tumor context reporting** | All seven `Sample_Origin` categories are represented for each cluster in the 203-row assessment; context is reported without using origin alone to infer malignancy. | Tissue labels and same-study annotations do not independently prove malignant identity; no orthogonal CNV/genotype evidence is supplied here. | **PASS — reporting requirement only** | **Yes**, as metadata reporting only. |
| **C7 — Independent reference concordance** | Candidate references and exclusions are discussed in Task 10D.90/91. | No independent reference matrix is staged, downloaded, harmonized, or compared. Any integrated atlas must exclude GSE131907-derived cells. No valid panel-based concordance result exists. | **BLOCKED** | **No.** Requires a valid panel and compatible independent reference. |

These statuses are not aggregate biological validation. C6 passing its reporting requirement does not establish that a cluster is malignant or that a marker-defined identity is correct. C4 and C7 remain unassessed as analyses even though the table uses `NOT ASSESSED` and `BLOCKED` as the current gate statuses.

## 7. Human-review readiness

Task 10D.89 is a pre-recovery package and contains now-outdated descriptions of full-gene input availability and 22/58 patient mapping. It should remain historical and must not be silently overwritten.

Task 10D.92’s versioned addendum and questionnaire correctly update those particulars: they distinguish processed UMI counts from raw sequencing reads; describe the available full-gene H5ADs; state that the full 58/44 mapping is documented rather than persisted or fully revalidated; keep the nine patient-concentration clusters descriptive; leave C4/C7 unassessed; identify panel defects; and preserve the original Task 10D.84 decision and pending review status. Task 10D.93 independently audited this distinction and passed the package with a minor document-location note.

The package is appropriate for a qualified reviewer to assess the evidence boundaries, claims, and required next work. It does not authorize a reviewer to endorse biological cluster identities from current screening results, because no valid marker screen or independent comparison exists. **HUMAN SCIENTIFIC REVIEW PENDING.** No human response or approval was found in the records inspected.

## 8. Pairwise training implications

Task 10D.88A and current training artifacts remain a clear NO-GO for supervised pairwise training:

- `data/training/nsclc_v2_3/pairwise_comparisons.csv` contains **0 rows**.
- `data/training/nsclc_v2_3/endpoint_assessment.json` states `NO_DEFENSIBLE_PAIRWISE_ENDPOINT` and `pairwise_comparison_count: 0`.
- Task 10D.88A reports **zero accepted pairwise labels** and **zero validated pairwise comparison records**; there is no defensible common clinical outcome endpoint.
- No synthetic labels, efficacy outcomes, or pairwise comparisons may be inferred from RNA expression, patient concentration, clustering, trial phase, or program disposition.

Do not train a supervised model. Data recovery does not change the label or endpoint evidence.

## 9. Remaining work, in the agreed priority order

| Priority | Project task | Current state | Defensible next action |
|---:|---|---|---|
| 1 | NSCLC evidence recovery | Partially advanced: count matrices and a source-documented 58/44 mapping are available; panel and C4/C7 remain blocked. | Preserve the explicit decision to skip Task 10D.94. Before any screening, obtain scientific authorization for any panel work, independently verify all 58 GEO sample records, and create a versioned full crosswalk. Recheck resource availability before a bounded, approved analysis. |
| 2 | HNSCC initial biological assessment | Task 10D.87 initial assessment is complete; separate indication. | No NSCLC-related action; do not alter its existing decision. |
| 3 | Pairwise training-data availability | Task 10D.88A complete; 0 accepted labels and 0 comparisons. | Retain NO-GO; seek a genuine, harmonized outcome source before reconsidering. |
| 4 | Baseline training pipeline | Blocked by labels, endpoint, feature readiness, and independent evaluation evidence. | Remain paused until all scientific gates pass; do not train now. |
| 5 | Model limitations and evaluation documentation | Pending, but cannot substitute for missing evidence. | Document after a legitimate objective/data path is approved; do not present infrastructure as model evidence. |

Task 10D.94 is not reopened or recommended as an immediate execution task. Any future panel re-curation or screening requires explicit authorization and scientific review.

## 10. Methods, limitations, and preservation

Read-only checks used Python 3.14.4, h5py 3.16.0, and AnnData 0.13.4 for HDF5 metadata/structure and chunked observation-column comparison; PowerShell for file presence, sizes, crosswalk and CSV counts, and run-status JSON; and direct reading of the cited reports. No expression matrix values were analyzed or normalized. No RDS contents were loaded. No GEO GSM patient records were newly fetched or independently reconciled one by one. No full H5AD hashes were recomputed. No tests were run because no code changed.

The project Git path was not available to Git commands in this environment (`fatal: cannot change to 'C:\Users\Bharadwaja\OneDrive\Desktop\BiSpecPairwise AI main': Permission denied`); repository status and `git diff --check` therefore could not be verified. No Git mutation command was run.

No source data, matrices, metadata, feature stores, marker panel, cluster labels, training labels, model artifacts, readiness decisions, or prior reports were changed. No model was trained. No commit or push was performed.

## 11. Final NSCLC evidence-recovery status

**PARTIALLY RECOVERED — TECHNICAL INPUTS AND DOCUMENTED SOURCE MAPPING ARE AVAILABLE; BIOLOGICAL VALIDATION REMAINS BLOCKED.** Full-gene processed UMI matrices and descriptive sample-origin data are locally available, and Task 10D.90 documents the 58/44 GEO mapping. The marker panel is not approved, all 123 marker-screen rows remain `NOT_RUN`, the complete patient crosswalk is not persisted or fully independently reproduced, C4 has not been evaluated on panel-expressing cells, and C7 has no staged independent reference comparison. Task 10D.84 remains unchanged: **NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED**; **HUMAN SCIENTIFIC REVIEW PENDING**.