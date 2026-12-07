# Task 10D.95 — HNSCC Human Review Readiness

**Prepared:** 2026-12-07
**Dataset:** HNSCC, GEO GSE164690
**Current biological assessment:** **PARTIALLY BIOLOGICALLY SUPPORTED — broad-lineage marker support only.**
**Qualified human review:** **HUMAN SCIENTIFIC REVIEW PENDING.**

## 1. Purpose and scope

This package organizes the Task 10D.87 HNSCC evidence for review by qualified human experts. It is documentation and review preparation only. It does not add biological validation, recover or invent missing evidence, approve cell identities, or change cluster labels. AI-assisted review is not qualified human scientific review.

The Task 10D.87 decision is retained exactly: six clusters have broad-lineage marker support only, 14 are partially supported, four are ambiguous, three are not assessable, and none were classified unsupported. This is not a validated 27-cell-type taxonomy.

## 2. Dataset and clustering overview

The canonical artifact `data/processed/hnscc.h5ad` is GSE164690 and contains 143,441 cells × 2,000 genes. Read-only HDF5 metadata inspection confirmed the shape, float64 dense matrix, 51 `sample` categories, and 27 existing `leiden` categories. The clustering sidecar identifies the same canonical input hash and records 143,441 cells, 51 libraries, and 27 computational clusters.

The sidecar reports determinism ARI 1.000, seed-stability ARI 0.770, alternate-backend stability ARI 0.850, subsample ARI 0.476, silhouette 0.183, modularity 0.883, neighbor-label agreement 0.960, and cluster/sample AMI 0.331. These are computational partition and metadata-association measures only; they do not validate biological identities. The sidecar says no fraction selection was applied and biological interpretation is not independently validated.

## 3. Summary of broad-lineage evidence

The existing marker screen used the canonical scaled/log-normalized 2,000-HVG matrix and a literature-grounded panel. Its classifications are cautious broad-lineage hypotheses:

| Task 10D.87 assessment | Clusters | Number |
|---|---|---:|
| Supported — broad lineage only | 2, 8, 11, 13, 15, 25 | 6 |
| Partially supported | 1, 3, 4, 5, 6, 7, 12, 14, 17, 18, 19, 21, 22, 24 | 14 |
| Ambiguous | 0, 9, 16, 20 | 4 |
| Not assessable | 10, 23, 26 | 3 |
| Unsupported | None assigned | 0 |

The report associates clusters 2 and 15 with myeloid/monocyte-like signals, clusters 8 with vascular/endothelial, 11 with fibroblast/stromal, 13 with epithelial, and 25 with mast-cell signals. These are broad interpretations of existing summaries, not confirmed identities. PBL enrichment in clusters 2 and 15 supports blood-derived myeloid cells, not tumor-associated myeloid cells. Epithelial signal in cluster 13 does not establish malignancy. Clusters 4 and 6 are partial because of CD45-negative tumor-derived fraction representation that conflicts with an immune-lineage reading.

The cluster-level source is `data/processed/experiments/hnscc_biological_validation_v1/hnscc_cluster_assessment.csv`. The count summary is from Task 10D.87 and is not a new assessment.

## 4. Marker coverage and interpretation limits

The 73-gene panel has 47 symbols present and 26 absent from the canonical 2,000-HVG matrix. All four listed pan-T markers (`CD3D`, `CD3E`, `TRAC`, `CD2`) and the three CD4 candidates (`CD4`, `IL7R`, `LTB`) are absent. Other unavailable markers include `CD8A`, `NKG7`, `EPCAM`, `PECAM1`, and `CDH5`. Missing genes were not reconstructed in Task 10D.87.

The canonical matrix is dense float64 scaled/log-normalized expression, with negative values and no exact zeros. The marker summary contains cluster means and standard deviations of stored scaled `log1p` signal; it does not contain detection percentages, positive-cell rates, p-values, or differential-expression tests. Mean/SD summaries cannot establish same-cell co-expression or cell identity. The full-gene count artifacts (`hnscc_raw.h5ad` and `hnscc_leiden.h5ad`) were inspected for representation but were not used to reconstruct missing markers or calculate the summaries. This package reports no new marker measurements.

## 5. PBL and tumor-derived fractions

The 51 local libraries map through the GEO/fraction manifest to 18 study-coded HN case groups:

| Source fraction | Libraries | Local cells | Supported interpretation |
|---|---:|---:|---|
| PBL | 18 | 37,782 | Peripheral blood; not normal head-and-neck tissue |
| CD45+ | 18 | 63,202 | Tumor-derived CD45-positive sorted fraction; contains immune cells, not a fine cell-type label |
| CD45− | 15 | 42,457 | Tumor-derived non-immune fraction; not synonymous with malignant epithelium |
| Total | 51 | 143,441 | 18 source-study case groups, not 51 independent patients |

HN02–HN04 lack CD45− libraries. `HN01`–`HN18` are study-coded case labels, not direct globally linkable patient identifiers. PBL must not be treated as a healthy head-and-neck reference. The cohort provides no healthy normal head-and-neck tissue, so tumor-versus-normal tissue comparisons are unsupported. CD45 sorting does not itself identify a fine cell type or prove malignancy.

## 6. Dataset cell-count discrepancy

GEO reports 134,606 cells. The local raw artifact is reported as 151,680 × 33,545, and the canonical artifact contains 143,441 × 2,000. The local QC record reports 8,239 removed cells. The canonical cell count is 8,835 greater than the GEO series count. No barcode-level comparison against the exact published retained-cell set was performed; the difference remains unresolved and must not be silently corrected or described as reconciled.

## 7. Metadata and patient-level limitations

The canonical object has 51 library-level `sample` values and numeric Leiden labels, but no direct `patient_id`, fraction, HPV status, treatment, author cell-type, or clinical outcome field. The separate `data/hnscc_geo_fraction_manifest.csv` maps 51 GSM/library records to case groups and fractions. The 18 HN group labels support study-level grouping as reported, but are not direct clinical identifiers or proof of cross-study independence. Some clusters have limited case breadth or strong case/fraction concentration. Library counts must not be treated as independent patient counts.

## 8. Independent biological validation

Task 10D.87 identifies Puram et al. / GSE103322 and Peng et al. / GSE172577 as potential references. Neither was downloaded, inspected at matrix level, or compared computationally with the 27 clusters. Participant non-overlap has not been established. The source study by Kürten et al. is not an independent validation of clusters generated from GSE164690. No independent biological validation is claimed.

## 9. Recommended reviewer expertise

One or more reviewers should collectively have documented expertise in:

- HNSCC/head-and-neck tumour biology or pathology.
- Single-cell RNA sequencing and transcriptomic analysis.
- Tumour immunology and tumour-microenvironment interpretation.
- Computational biology and statistical validation.
- Tissue-fraction, patient/case, batch, and source-metadata provenance.

## 10. Documents and evidence for review

Primary Task 10D.87 materials:

- `docs/task_10d_87_hnscc_initial_biological_validation_report.md`
- `docs/task_10d_87_hnscc_marker_panel_v1.md`
- `docs/task_10d_87_hnscc_validation_criteria_v1.md`
- `docs/task_10d_87_hnscc_metadata_completeness.md`
- `docs/task_10d_87_hnscc_evidence_provenance_inventory.md`
- `data/processed/experiments/clustering_v1/hnscc_clustering_v1.json`
- `data/processed/experiments/clustering_v1/hnscc_clusters_v1.csv.gz`
- `data/processed/experiments/hnscc_biological_validation_v1/hnscc_cluster_assessment.csv`
- `data/processed/experiments/hnscc_biological_validation_v1/hnscc_marker_summary_v1.csv`
- `data/hnscc_geo_fraction_manifest.csv`
- `data/processed/qc_hnscc.json` and `data/processed/qc_hnscc_leiden.json`
- `data/processed/hnscc.h5ad`, `data/processed/hnscc_raw.h5ad`, and `data/processed/hnscc_leiden.h5ad`, if the reviewer is given authorized access and can inspect them safely.

Prior context:

- `docs/task_10d_23_hnscc_scientific_remediation_report.md`
- `docs/task_10d_66_four_dataset_clustering_report.md`
- `docs/task_10d_67_four_dataset_scientific_validation_report.md`
- `docs/task_10d_68_biological_validation_initial_assessment.md`, if present (the Task 10D.87 provenance inventory lists it as reviewed).

The original study and GEO sources are linked in the Task 10D.87 report and evidence inventory. Reference candidates are context only; the reviewer should not assume they have been independently compared.

## 11. Review-readiness conclusion

**READY FOR QUALIFIED HUMAN REVIEW OF THE DOCUMENTED EVIDENCE, WITH LIMITS.** A reviewer can assess whether the broad-lineage interpretations and their caveats are appropriately stated, whether the marker panel and methods are reasonable, and what evidence is needed next. The package does not support confirming all cluster identities, resolving the GEO/local cell-count discrepancy, asserting malignancy, or claiming independent biological validation.

No qualified human review has yet been completed. Preserve the Task 10D.87 assessment as **PARTIALLY BIOLOGICALLY SUPPORTED — broad-lineage marker support only** and keep **HUMAN SCIENTIFIC REVIEW PENDING**.
