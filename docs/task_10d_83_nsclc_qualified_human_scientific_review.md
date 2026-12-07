# Task 10D.83 — NSCLC Qualified Human Scientific Review Package

**Review status: HUMAN SCIENTIFIC REVIEW PENDING**

**Compilation date:** 2026-12-07

## 1. Review purpose and scope

This package presents the available GSE131907 computational and metadata evidence for independent expert review. The reviewer is asked to assess whether any limited broad-lineage interpretation is defensible and what evidence is still needed. The package does not claim that a review was requested, received, or completed.

Marker-expression measurements are unavailable: Task 10D.79 did not calculate marker detection, normalized expression, co-detection, or marker combinations. Reviewers should not be asked to evaluate hypothetical marker-expression results. This package does not establish cell-type identity, malignant identity, independent biological validation, or clinical relevance.

## 2. Project and dataset overview

The canonical NSCLC AnnData artifact is GSE131907, with 208,505 cells, 2,000 canonical HVGs, 58 Sample groups, and 29 stored Leiden clusters, as documented in Tasks 10D.77 and 10D.79. The canonical matrix is scaled/log-normalized HVG data, not full-gene raw UMI counts. The original raw UMI matrix exists locally, but no verified full-gene reconstruction H5AD is available.

## 3. Dataset provenance

- Accession: GSE131907, Lambrechts et al., human lung cancer single-cell study.
- Canonical artifact: data/processed/nsclc.h5ad; Task 10D.77 records SHA-256 99fae24111be4ffa2d6ec6afad80b605186aa9523f703b212dcd276c08aafea0.
- Raw UMI source: data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz; Task 10D.79 records SHA-256 b44a9c6635d0b59ec66b5eb6b40b40e7292c3a75aaf8afc4f933eb0550a26372.
- Source annotation: data/raw/GSE131907_Lung_Cancer_cell_annotation.txt.gz; includes seven Sample_Origin categories: PE, mBrain, mLN, nLN, nLung, tL/B, and tLung.
- Patient crosswalk: data/processed/nsclc_v2/specimen_patient_crosswalk.csv; maps 22 of 58 canonical Sample IDs to 12 patient labels.

The raw matrix has 208,506 cell IDs versus 208,505 canonical IDs. Task 10D.79 verified every canonical ID occurs in raw input and identified GGGTCTGTCATAGCAC_NS_03 as the raw-only ID. Canonical and raw order differ, so exact ID mapping is required.

## 4. Computational clustering evidence

Task 10D.77 and the clustering sidecar report 29 Leiden clusters. Reported computational checks include same-seed determinism ARI 1.000, seed stability ARI 0.679, alternate-backend ARI 0.736, silhouette 0.220, and modularity 0.888; the same report notes subsample stability ARI 0.192. These values characterize computational reproducibility and partition structure, not biological cell identity.

Task 10D.79 reconciled the cluster assignments with the canonical artifact and source annotation table: all 208,505 records joined by exact cell ID, with zero row-order, sample-ID, or Leiden-label mismatches. This is metadata alignment evidence only.

## 5. Initial biological assessment (Task 10D.77)

Task 10D.77 described broad-lineage correspondence between some clusters and author-provided labels, reporting alignment for 10 of 29 clusters. These labels originate from the same study and cells; they are not an independent reference. The report also described mixed/ambiguous clusters, sample-origin concentration, incomplete patient mapping, and limits on independently confirming malignant assignments.

## 6. Task 10D.78 marker panel and reconstruction status

The panel document declares 52 markers, while its table inventory yields 143 occurrences and 123 distinct tokens, including composite S100A8/A9 alongside S100A8 and S100A9. The discrepancy remains unresolved; no subset was selected.

The Task 10D.78 report claimed a full-gene reconstruction was completed. Task 10D.79 checked the expected path and found the final artifact absent. The earlier report also asserted raw/canonical cell ordering was identical, while later exact-ID checks showed explicit mapping was needed. The prior report has not been rewritten; its success claim is not current artifact evidence.

## 7. Task 10D.79 actual outcome

The guarded reconstruction stopped during count streaming when available RAM fell below its 1 GiB safety floor, after 8,000 genes. Run status is FAILED_OR_INCOMPLETE. An incomplete partial H5AD is preserved for diagnosis only; no final reconstruction, success marker, or matrix-integrity validation was produced. It is not a valid analysis input.

Marker screening did not run. All 29 clusters are Not assessable for marker-based lineage interpretation. All 123 marker-summary rows are NOT_RUN. No detection fractions, normalized summaries, distributions, co-detection, or patient recurrence statistics were calculated.

## 8. All cluster classifications and limitations

The table is from the Task 10D.79 metadata-only output. Author annotations are same-study evidence. C1–C4 and C7 are unassessable; C5 records only the >80% sample-origin flag, without deciding its expected-origin exception; C6 is descriptive only; C8 is not scorable. Crosswalk values are incomplete, not independent-patient totals for the full cohort.

| Cluster | Cells | Same-study annotation (fraction) | Dominant origin (fraction) | Mapped / cluster sample IDs | Mapped patients* | C1–C4 | C5 | C6 | C7 | C8 | Classification |
|---:|---:|---|---|---:|---:|---|---|---|---|---|---|
| 0 | 38577 | T/NK cells (71.9%) | nLN (39%) | 22 / 57 | 12 | Unassessable | No >80% flag | Descriptive only | Unassessable | Not scorable | Not assessable |
| 1 | 23162 | B lymphocytes (99.5%) | nLN (40.6%) | 22 / 56 | 12 | Unassessable | No >80% flag | Descriptive only | Unassessable | Not scorable | Not assessable |
| 2 | 19126 | T/NK cells (70.4%) | tLung (31.8%) | 22 / 58 | 12 | Unassessable | No >80% flag | Descriptive only | Unassessable | Not scorable | Not assessable |
| 3 | 17048 | Myeloid cells (99.7%) | tLung (28.9%) | 22 / 58 | 12 | Unassessable | No >80% flag | Descriptive only | Unassessable | Not scorable | Not assessable |
| 4 | 14755 | T/NK cells (62.8%) | nLung (66.8%) | 22 / 58 | 12 | Unassessable | No >80% flag | Descriptive only | Unassessable | Not scorable | Not assessable |
| 5 | 13733 | Myeloid cells (99.8%) | nLung (86.1%) | 22 / 35 | 12 | Unassessable | Flag >80%; exception unresolved | Descriptive only | Unassessable | Not scorable | Not assessable |
| 6 | 10216 | Myeloid cells (99.1%) | nLung (36.5%) | 22 / 58 | 12 | Unassessable | No >80% flag | Descriptive only | Unassessable | Not scorable | Not assessable |
| 7 | 7142 | T/NK cells (64.4%) | nLN (62%) | 21 / 53 | 12 | Unassessable | No >80% flag | Descriptive only | Unassessable | Not scorable | Not assessable |
| 8 | 6577 | Epithelial cells (99.3%) | tLung (39.5%) | 11 / 35 | 9 | Unassessable | No >80% flag | Descriptive only | Unassessable | Not scorable | Not assessable |
| 9 | 6402 | T/NK cells (87%) | tLung (38.1%) | 22 / 56 | 12 | Unassessable | No >80% flag | Descriptive only | Unassessable | Not scorable | Not assessable |
| 10 | 5393 | Epithelial cells (99.8%) | nLung (55.6%) | 22 / 29 | 12 | Unassessable | No >80% flag | Descriptive only | Unassessable | Not scorable | Not assessable |
| 11 | 5193 | Epithelial cells (98%) | mBrain (99.9%) | 1 / 6 | 1 | Unassessable | Flag >80%; exception unresolved | Descriptive only | Unassessable | Not scorable | Not assessable |
| 12 | 4623 | Epithelial cells (100%) | tL/B (99.9%) | 1 / 7 | 1 | Unassessable | Flag >80%; exception unresolved | Descriptive only | Unassessable | Not scorable | Not assessable |
| 13 | 4133 | Fibroblasts (91.5%) | tLung (41.7%) | 22 / 56 | 12 | Unassessable | No >80% flag | Descriptive only | Unassessable | Not scorable | Not assessable |
| 14 | 3826 | B lymphocytes (96.1%) | tLung (39.9%) | 22 / 58 | 12 | Unassessable | No >80% flag | Descriptive only | Unassessable | Not scorable | Not assessable |
| 15 | 3652 | T/NK cells (73.1%) | PE (87.8%) | 20 / 45 | 12 | Unassessable | Flag >80%; exception unresolved | Descriptive only | Unassessable | Not scorable | Not assessable |
| 16 | 3614 | MAST cells (93.7%) | tLung (50.8%) | 22 / 52 | 12 | Unassessable | No >80% flag | Descriptive only | Unassessable | Not scorable | Not assessable |
| 17 | 2832 | Epithelial cells (99.5%) | mBrain (99.9%) | 0 / 6 | 0 | Unassessable | Flag >80%; exception unresolved | Descriptive only | Unassessable | Not scorable | Not assessable |
| 18 | 2718 | Epithelial cells (100%) | mBrain (99.9%) | 1 / 3 | 1 | Unassessable | Flag >80%; exception unresolved | Descriptive only | Unassessable | Not scorable | Not assessable |
| 19 | 2433 | Epithelial cells (99.9%) | tLung (99.7%) | 7 / 9 | 6 | Unassessable | Flag >80%; exception unresolved | Descriptive only | Unassessable | Not scorable | Not assessable |
| 20 | 2265 | Endothelial cells (92.6%) | nLung (58.9%) | 22 / 49 | 12 | Unassessable | No >80% flag | Descriptive only | Unassessable | Not scorable | Not assessable |
| 21 | 2206 | Epithelial cells (50.5%) | mBrain (100%) | 0 / 1 | 0 | Unassessable | Flag >80%; exception unresolved | Descriptive only | Unassessable | Not scorable | Not assessable |
| 22 | 1962 | T/NK cells (37.8%) | mLN (41.2%) | 21 / 56 | 12 | Unassessable | No >80% flag | Descriptive only | Unassessable | Not scorable | Not assessable |
| 23 | 1686 | Epithelial cells (93.4%) | tL/B (80.7%) | 9 / 30 | 8 | Unassessable | Flag >80%; exception unresolved | Descriptive only | Unassessable | Not scorable | Not assessable |
| 24 | 1368 | Epithelial cells (99.3%) | mBrain (99.8%) | 2 / 3 | 2 | Unassessable | Flag >80%; exception unresolved | Descriptive only | Unassessable | Not scorable | Not assessable |
| 25 | 1290 | Epithelial cells (99.8%) | mLN (100%) | 0 / 1 | 0 | Unassessable | Flag >80%; exception unresolved | Descriptive only | Unassessable | Not scorable | Not assessable |
| 26 | 960 | Epithelial cells (97.8%) | nLung (71.2%) | 19 / 29 | 12 | Unassessable | No >80% flag | Descriptive only | Unassessable | Not scorable | Not assessable |
| 27 | 890 | Unavailable (60.3%) | PE (33.1%) | 22 / 49 | 12 | Unassessable | No >80% flag | Descriptive only | Unassessable | Not scorable | Not assessable |
| 28 | 723 | Unavailable (99.3%) | mBrain (100%) | 0 / 8 | 0 | Unassessable | Flag >80%; exception unresolved | Descriptive only | Unassessable | Not scorable | Not assessable |

## 9. Sample-origin concentration

Twelve clusters are flagged above 80% from a single Sample_Origin: 5, 11, 12, 15, 17, 18, 19, 21, 23, 24, 25, and 28. The flags are review prompts, not evidence of a technical artifact, tissue-specific identity, or malignancy. Criteria v1.1 permits expected-origin exceptions, but their applicability cannot be adjudicated as a biological conclusion without marker evidence and expert interpretation.

## 10. Patient-mapping limitations

Only 22 of 58 canonical Sample IDs map to 12 patient labels; 36 lack a mapping. Coverage varies by cluster, including clusters with no mapped patient labels. The table's per-cluster values are limited to known crosswalk rows and cannot establish complete patient concentration, recurrence, or independent biological replication. Missing IDs were not inferred.

## 11. Independent-reference gap

Task 10D.78 lists candidate references including HLCA/Travaglini materials and Han et al. GSE127465, but reports that candidate inputs were not downloaded and processed for direct comparison. C7 remains unassessed. Same-study labels do not fill this gap.

## 12. Required reviewer qualifications

Independent reviewers should collectively have documented expertise in:

- Single-cell RNA sequencing and computational transcriptomics.
- Lung cancer biology and the tumor microenvironment.
- Cell-lineage annotation and mixed-population interpretation.
- Patient/sample/tissue-origin confounding and batch effects.
- Independent reference validation and cross-study compatibility.

No reviewer identity, qualification, affiliation, institutional approval, or conflict statement is supplied or assumed.

## 13. Review materials and artifact inventory

**Core reports:**
- docs/task_10d_77_nsclc_biological_validation_initial_assessment.md
- docs/task_10d_78_nsclc_full_gene_reconstruction_report.md
- docs/task_10d_78_nsclc_marker_panel_v1.md
- docs/task_10d_78_nsclc_validation_criteria_v1_1.md
- docs/task_10d_78_nsclc_independent_reference_readiness.md
- docs/task_10d_79_nsclc_local_marker_screening_report.md

**Task 10D.79 data and run evidence:**
- docs/task_10d_79_nsclc_cluster_classifications.csv (29 rows; all Not assessable)
- docs/task_10d_79_nsclc_marker_screening_summary.csv (123 rows; all NOT_RUN)
- docs/task_10d_79_nsclc_sample_origin_assessment.csv (203 cluster-by-origin rows)
- data/processed/experiments/NSCLC_task_10d_79/run_status_20261206T214046Z_e4564f2d.json (FAILED_OR_INCOMPLETE)
- data/processed/experiments/NSCLC_task_10d_79/metadata_assessment_12cc2e39.json
- data/processed/experiments/NSCLC_task_10d_79/preflight_20261206T214009Z_e5a24ad6.json
- data/processed/experiments/NSCLC_raw_reconstruction/.NSCLC_raw_counts_20261206T214046Z_e4564f2d.partial.h5ad (incomplete; not a valid matrix input)

**Source and canonical artifacts:**
- data/processed/nsclc.h5ad
- data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz
- data/raw/GSE131907_Lung_Cancer_cell_annotation.txt.gz
- data/processed/experiments/clustering_v1/nsclc_clusters_v1.csv.gz
- data/processed/experiments/clustering_v1/nsclc_clustering_v1.json
- data/processed/nsclc_v2/specimen_patient_crosswalk.csv

## 14. Structured scientific review questions

1. Does the clustering and same-study annotation correspondence support any carefully limited broad-lineage interpretation? Which claims are defensible?
2. Is metadata-level evidence sufficient for any biological conclusion when marker-expression screening was not performed?
3. How should the 12 sample-origin concentration flags be interpreted, and which require follow-up?
4. How materially does the 22/58 patient crosswalk constrain patient concentration or recurrence claims?
5. Is the marker panel scientifically coherent? What correction/versioning process should resolve 52 stated markers versus 143 occurrences/123 tokens?
6. Which independent reference is appropriate for broad-lineage concordance, and what compatibility checks are necessary?
7. What additional evidence is required before broad-lineage classification, finer identity, or malignant status?
8. Which conclusions must remain prohibited pending that evidence?

Do not review hypothetical marker-expression results; none exist.

## 15. Reviewer response template

**Reviewer name:** [complete]

**Affiliation:** [complete, if applicable]

**Relevant qualifications:** [specific experience]

**Independence and conflicts of interest:** [complete]

**Review date:** [YYYY-MM-DD]

**Materials and versions reviewed:** [complete]

**Evidence limitations acknowledged:** [yes/no and details]

| Question | Assessment and rationale | Supporting evidence | Additional work needed |
|---|---|---|---|
| 1. Broad-lineage interpretation | [complete] | [complete] | [complete] |
| 2. Metadata sufficiency | [complete] | [complete] | [complete] |
| 3. Sample-origin concentration | [complete] | [complete] | [complete] |
| 4. Patient mapping | [complete] | [complete] | [complete] |
| 5. Marker-panel coherence | [complete] | [complete] | [complete] |
| 6. Independent reference | [complete] | [complete] | [complete] |
| 7. Further evidence | [complete] | [complete] | [complete] |
| 8. Prohibited claims | [complete] | [complete] | [complete] |

**Overall recommendation:** [complete with rationale]

**Reviewer comments and limitations:** [complete]

**Permission to retain/cite this review:** [record explicitly]

## 16. Outstanding evidence requirements

1. Resolve and version the marker panel before analysis; do not choose an arbitrary subset.
2. Produce and independently verify a complete raw-count artifact using a controlled, resource-safe approach; preserve the existing partial and original data.
3. Run reproducible marker detection and normalized summaries only after panel review and valid inputs.
4. Obtain and process a compatible independent reference for C7, with gene mapping and annotation provenance documented.
5. Improve the patient crosswalk or keep patient-level criteria explicitly incomplete.
6. Review origin flags without presuming artifact or malignant identity.
7. Receive and document genuine qualified human feedback before marking review complete.

## 17. Review status and next steps

A repository search of project Markdown, text, and JSON documentation plus Task 10D.79 run records found no NSCLC reviewer identity, qualifications, review date, comments, recommendation, or verifiable response. HCC review documents were inspected as structural references only and record review pending.

**HUMAN SCIENTIFIC REVIEW PENDING**

This package is ready to be provided to an actual independent qualified reviewer. It is not evidence that a reviewer has been engaged or that scientific approval exists.
