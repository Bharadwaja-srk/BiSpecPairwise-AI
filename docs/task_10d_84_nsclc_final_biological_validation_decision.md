# Task 10D.84 — Final NSCLC Biological Validation Decision

**Final decision: NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED**

**Qualified human scientific review: HUMAN SCIENTIFIC REVIEW PENDING (Task 10D.83)**

## 1. Executive summary

The GSE131907 NSCLC canonical dataset has a 29-cluster Leiden partition with computational reproducibility evidence and same-study author annotations. Metadata alignment for 208,505 cells was verified. However, no valid full-gene raw-count reconstruction is present; the guarded attempt stopped at its RAM safety threshold; marker-expression screening did not run; all 29 clusters remain Not assessable for marker-based lineage interpretation; no independent reference comparison was completed; and no qualified human review response was found.

The evidence supports the computational partition's existence and the alignment of its metadata, plus descriptive correspondence to same-study annotations. It does not establish a biologically validated cell-type taxonomy. NSCLC has not achieved full biological validation.

## 2. Final decision

**NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED.**

Task 10D.77's historical decision, “PARTIAL EVIDENCE — FURTHER VALIDATION REQUIRED,” remains a useful description of same-study annotation correspondence. Task 10D.79 is the decisive current marker-screening result: screening was not performed, and all 29 marker-based classifications are Not assessable. Annotation correspondence is not independent biological confirmation.

## 3. Scope

This decision integrates Tasks 10D.77–10D.83 and checks their current reports, CSVs, and run-status records. It does not rerun clustering, reconstruct counts, screen expression, obtain external data, change labels, or simulate human feedback. It addresses biological validation, not clinical outcome prediction or therapeutic utility.

## 4. Dataset provenance and dimensions

- Dataset: NSCLC, GEO GSE131907.
- Canonical artifact: data/processed/nsclc.h5ad, reported as 208,505 cells × 2,000 HVGs, 58 Sample groups, and 29 Leiden clusters.
- Raw UMI source: data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz; source inspection recorded 208,506 cell identifiers and 29,634 genes.
- Source annotation: data/raw/GSE131907_Lung_Cancer_cell_annotation.txt.gz, with same-study cell labels and seven Sample_Origin categories: PE, mBrain, mLN, nLN, nLung, tL/B, and tLung.
- Canonical hash recorded in Task 10D.77: 99fae24111be4ffa2d6ec6afad80b605186aa9523f703b212dcd276c08aafea0.

Task 10D.79 verified that all canonical cell IDs appear in the raw source; raw has one extra ID, GGGTCTGTCATAGCAC_NS_03. Raw and canonical ordering differ and must be reconciled by explicit identifier mapping. The canonical expression matrix is scaled/log-normalized and limited to 2,000 HVGs; it is not a full raw-count matrix.

## 5. Evidence-component status

| Evidence component | Actual status | Interpretation |
|---|---|---|
| Computational clustering | Previously validated computationally | Reproducibility checks concern the partition, not cell identity. |
| Metadata alignment | Verified for 208,505 cells | Exact-ID joins to canonical sample/Leiden fields and source annotations had zero reported mismatches. |
| Metadata-level assessment | Completed | Same-study labels, sample origins, and partial patient crosswalk are summarized. |
| Marker-expression screening | Not performed | No detection, normalized marker expression, co-detection, or marker evidence exists. |
| Full-gene raw-count reconstruction | Not successfully completed | Expected final artifact is absent; the run stopped below the 1 GiB RAM guard after 8,000 genes. |
| Marker-based classifications | All 29 Not assessable | Missing evidence, not a biological negative. |
| Independent biological comparison | Not completed | No independent reference was processed for C7. |
| Qualified human review | Pending | No genuine reviewer response was found in repository records. |

## 6. Computational clustering validation

Task 10D.77 reports same-seed determinism ARI 1.000, seed stability ARI 0.679, alternate-backend ARI 0.736, silhouette 0.220, and modularity 0.888. It also reports subsample stability ARI 0.192, a limitation for that resampling procedure. These findings characterize computation and partition structure, not independent biological reproducibility.

Task 10D.79 reconciled the cluster-assignment table to the canonical H5AD and source annotation by exact cell ID: 208,505 rows joined, with zero reported order, sample-ID, or Leiden-label mismatches. This confirms metadata alignment only.

## 7. Initial biological evidence

Task 10D.77 reported broad-lineage correspondence for 10 of 29 clusters using author-provided annotations from the same GSE131907 study and cells. This is descriptive same-study correspondence, not independent validation. The same assessment documented mixed/ambiguous clusters, origin concentration, incomplete patient mapping, and limits on confirming malignant assignments.

Task 10D.79 did not perform marker-expression analysis and therefore did not upgrade these historical correspondences.

## 8. Marker-panel assessment

The marker panel at docs/task_10d_78_nsclc_marker_panel_v1.md states 52 markers, while a table inventory yields 143 occurrences and 123 distinct tokens. S100A8/A9 appears as a composite entry as well as separate S100A8 and S100A9. The discrepancy is unresolved; no subset was selected or silently substituted.

Criteria v1.1 at docs/task_10d_78_nsclc_validation_criteria_v1_1.md defines C1–C8. These criteria were not weakened. Without the valid count matrix and an approved panel, C1–C4 and C7 cannot be evaluated, C5 remains a metadata flag, C6 is descriptive, and C8 is not scorable.

## 9. Full-gene reconstruction status

The Task 10D.78 report claimed the artifact data/processed/experiments/NSCLC_raw_reconstruction/NSCLC_raw_counts_208505x29634.h5ad was completed. Task 10D.79 inspected the live path and found it absent. The run record data/processed/experiments/NSCLC_task_10d_79/run_status_20261206T214046Z_e4564f2d records FAILED_OR_INCOMPLETE during count streaming with error “Available RAM below 1 GB; stopping stream,” after 8,000 genes.

The partial file data/processed/experiments/NSCLC_raw_reconstruction/.NSCLC_raw_counts_20261206T214046Z_e4564f2d.partial.h5ad is diagnostic and incomplete. It was not validated as a readable matrix and must not be used for analysis. No full reconstruction, success marker, or reconstruction retry was produced in Tasks 10D.83/10D.84.

## 10. Task 10D.79 local screening outcome

The report docs/task_10d_79_nsclc_local_marker_screening_report.md concludes “LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED.” Marker screening did not run. The marker summary contains 123 listed-token rows, all NOT_RUN. No UMI detection, normalized expression, distributions, co-detection, patient recurrence, or marker scores were calculated. Planned normalization to target sum 10,000 followed by log1p was not executed.

## 11. All 29 cluster classifications

The following table is copied from Task 10D.79 metadata outputs. All cluster classifications are Not assessable for marker-based lineage interpretation. C1–C4 and C7 are unassessable; C5 is a descriptive >80% origin flag where present; C6 is descriptive only; C8 is not scorable. Patient information reflects only the incomplete crosswalk.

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

Twelve clusters exceed 80% in a single dominant sample-origin category: 5, 11, 12, 15, 17, 18, 19, 21, 23, 24, 25, and 28. These are flags, not evidence of artifact, cell identity, or malignancy.

## 12. Sample-origin concentration

The seven origin categories are source metadata. Cluster-specific distributions are in docs/task_10d_79_nsclc_sample_origin_assessment.csv. A high single-origin fraction is not equivalent to patient concentration and does not prove technical artifact or tumor identity. The criteria's expected-origin exception remains unadjudicated without marker evidence and scientific interpretation.

## 13. Patient-mapping limitations

The crosswalk maps 22 of 58 canonical Sample IDs to 12 patient labels; 36 Sample IDs lack mapping. Coverage is uneven across clusters, including clusters with zero mapped patient labels. Per-cluster mapped counts are partial and cannot support full-cohort patient recurrence, patient independence, or complete patient concentration. No missing identifiers were inferred.

## 14. Independent-reference validation

Task 10D.78 lists HLCA/Travaglini and Han et al. GSE127465 as candidate references, but states that these inputs were not downloaded and processed for the C7 comparison. No cross-study marker concordance or independent cluster validation is available. Same-study annotations cannot substitute for independent evidence.

## 15. Qualified human review

The Task 10D.83 repository review found no NSCLC reviewer identity, qualifications, review date, comments, recommendation, or verifiable response. The HCC review documents were used only as structural references and record pending review.

**HUMAN SCIENTIFIC REVIEW PENDING.** Preparing a review package is not equivalent to receiving a review or approval.

## 16. Evidence strengths

- Canonical GSE131907 artifact and existing 29-cluster assignments are available.
- Computational reproducibility metrics were reported, with limitations stated.
- Original same-study annotations and sample-origin metadata are available for descriptive assessment.
- Exact-ID reconciliation across 208,505 cells was completed and reported with zero metadata mismatches.
- The reconstruction process stopped at its resource guard rather than claiming success; the partial artifact and failed status remain identifiable.

## 17. Evidence weaknesses and limitations

- No valid full-gene raw-count H5AD is available; marker screening did not run.
- The marker panel has an unresolved 52 versus 143-occurrence/123-token discrepancy.
- Author annotations are same-study labels, not independent validation.
- Twelve clusters exceed the 80% sample-origin flag; expected-origin exceptions are unresolved.
- Patient crosswalk is partial (22/58 samples, 12 patient labels).
- No independent reference comparison or C7 result exists.
- The reported subsample stability is low (ARI 0.192); computational reproducibility does not guarantee biological validity.
- No orthogonal protein, spatial, functional, or clinical validation is provided here.

## 18. Claims supported by the evidence

- The canonical artifact is reported as 208,505 × 2,000 with 58 Sample groups and 29 stored Leiden clusters.
- The computational partition has the reproducibility metrics reported in Task 10D.77, including its stated resampling limitation.
- Task 10D.79 reports exact metadata alignment for 208,505 cluster cells.
- Same-study annotation and tissue-origin distributions can be described as metadata.
- Reconstruction failed safely; no marker-expression screening was completed.
- Biological validation remains insufficient and qualified human review is pending.

## 19. Claims not supported by the evidence

Do not claim that:

- All 29 clusters have confirmed NSCLC cell identities or form a validated cell-type taxonomy.
- Specific cell identities are independently validated.
- Tumor origin alone establishes malignant identity.
- Same-study author annotations independently validate the BSPAI clusters.
- Marker expression, co-detection, normalized expression, or patient-recurrence results were obtained.
- Independent cohort concordance was completed.
- RNA establishes protein expression, function, therapeutic efficacy, or clinical validity.
- Qualified human review or scientific approval has been obtained.

## 20. Requirements before future biological validation

1. Scientifically resolve and version the marker panel, including symbols, aliases, and composite entries.
2. Produce a complete, provenance-backed raw-count artifact with adequate resources, preserving source and canonical inputs; independently validate shape, ID order, gene identity, integer/nonnegative values, metadata, labels, hashes, and source value samples.
3. Perform reproducible marker detection and normalized summaries using the approved panel and unchanged documented criteria.
4. Obtain and process a compatible independent reference for C7; document gene overlap, tissue/annotation compatibility, and provenance.
5. Improve the sample-to-patient crosswalk or retain patient-level conclusions as incomplete.
6. Review origin concentration without assuming artifact, malignancy, or cell identity.
7. Obtain actual qualified independent human review and preserve a verifiable response before claiming expert endorsement.

## 21. Final conclusion

NSCLC has not achieved full biological validation. The current evidence establishes a computational partition and correctly aligned metadata, and documents correspondence with same-study annotations. The marker screen required for local expression-based assessment was not performed because the full-gene reconstruction failed safely and the panel inventory remains inconsistent. Independent comparison and qualified human review are still absent.

The final decision is **NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED**. No cluster identity, malignant identity, clinical efficacy, or therapeutic target-pair inference is authorized by these data.

## 22. Reproducibility and artifact inventory

| Evidence | Path | Status |
|---|---|---|
| Initial assessment | docs/task_10d_77_nsclc_biological_validation_initial_assessment.md | Same-study annotation assessment; computational results reported |
| Reconstruction report | docs/task_10d_78_nsclc_full_gene_reconstruction_report.md | Earlier completion claim conflicts with later live artifact check |
| Marker panel | docs/task_10d_78_nsclc_marker_panel_v1.md | 52 declared vs 143 occurrences/123 tokens unresolved |
| Criteria | docs/task_10d_78_nsclc_validation_criteria_v1_1.md | Applied without weakening; many criteria unassessable |
| Reference readiness | docs/task_10d_78_nsclc_independent_reference_readiness.md | Candidate refs not processed for C7 |
| Task 10D.79 report | docs/task_10d_79_nsclc_local_marker_screening_report.md | Screening not run; evidence insufficient |
| Cluster classifications | docs/task_10d_79_nsclc_cluster_classifications.csv | 29 rows; all Not assessable |
| Marker summary | docs/task_10d_79_nsclc_marker_screening_summary.csv | 123 rows; all NOT_RUN |
| Sample-origin table | docs/task_10d_79_nsclc_sample_origin_assessment.csv | 203 rows; 29 × 7 origins |
| Run status | data/processed/experiments/NSCLC_task_10d_79/run_status_20261206T214046Z_e4564f2d.json | FAILED_OR_INCOMPLETE after 8,000 genes; RAM guard |
| Partial output | data/processed/experiments/NSCLC_raw_reconstruction/.NSCLC_raw_counts_20261206T214046Z_e4564f2d.partial.h5ad | Incomplete diagnostic only; not valid input |
| Expected final reconstruction | data/processed/experiments/NSCLC_raw_reconstruction/NSCLC_raw_counts_208505x29634.h5ad | Absent |
| Canonical H5AD | data/processed/nsclc.h5ad | Present; dimensions/hash recorded in Task 10D.77 |
| Raw UMI source | data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz | Present; hash recorded in Task 10D.79 |
| Source annotation | data/raw/GSE131907_Lung_Cancer_cell_annotation.txt.gz | Present; exact join documented in Task 10D.79 |
| Cluster data and sidecar | data/processed/experiments/clustering_v1/nsclc_clusters_v1.csv.gz; data/processed/experiments/clustering_v1/nsclc_clustering_v1.json | Present; exact metadata match reported |
| Patient crosswalk | data/processed/nsclc_v2/specimen_patient_crosswalk.csv | 22/58 sample IDs mapped to 12 patient labels |

## 23. Audit trail

- Task 10D.77: initial assessment; reported same-study broad-lineage correspondence and computational validation, with major limitations; decision partial evidence/further validation required.
- Task 10D.78: prepared panel and criteria and asserted reconstruction completion; expected artifact was absent in later live inspection.
- Task 10D.79: verified metadata joins, recorded panel inconsistency, stopped full reconstruction at the RAM guard, preserved the partial, did not run marker screening, and decided local evidence insufficient.
- Task 10D.83: prepared an independent human-review package; no genuine NSCLC reviewer response was found; review pending.
- Task 10D.84: integrates prior evidence without changing earlier reports, data, annotations, clustering, feature stores, models, databases, Docker resources, or readiness gates.
- No model training, prediction generation, marker-expression calculation, reconstruction retry, commit, or push was performed for these tasks.
