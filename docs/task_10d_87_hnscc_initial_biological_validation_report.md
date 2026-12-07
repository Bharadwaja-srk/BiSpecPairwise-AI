# Task 10D.87 — HNSCC Initial Biological Validation

**Review date:** 2026-12-07  
**Dataset:** HNSCC, GEO GSE164690  
**Decision:** **PARTIALLY BIOLOGICALLY SUPPORTED — broad-lineage marker support only.**  
**Human review:** **HUMAN SCIENTIFIC REVIEW PENDING.**

## Executive decision

The existing 27 computational clusters can be screened against the available canonical expression matrix and a literature-grounded marker panel. The results support broad lineage signals in a subset of clusters, but do not establish a complete cell-type taxonomy, malignant-cell identities, tumor-specific target biology, or independent biological validation.

The canonical artifact contains 143,441 cells × 2,000 genes with 27 existing Leiden labels. The 51 library/sample labels reconcile one-to-one to the existing cluster table and to 18 study-coded HN case groups using the local GEO crosswalk. The 51 libraries comprise PBL, tumor-derived CD45-positive and tumor-derived CD45-negative fractions. PBL is peripheral blood, not healthy head-and-neck tissue; CD45-negative is a sorted tumor-derived non-immune fraction, not a normal reference.

The canonical matrix is scaled log-normalized expression, not counts. It is dense float64, has no raw or layers slot, contains negative values, has no exact zeros, and ranges from -5.684 to 10.0. Therefore, a positive-value fraction is not a valid cell detection percentage. Marker summaries report only the mean and standard deviation of the stored gene-wise scaled log1p signal. They are descriptive screens, not differential-expression tests. A separate full-gene raw-count artifact exists, but it was not used for marker reconstruction or expression calculation in this task.

### Cluster assessment counts

| Assessment | Clusters | Count |
| --- | --- | ---: |
| Supported - broad lineage only | 2, 8, 11, 13, 15, 25 | 6 |
| Partially supported | 1, 3, 4, 5, 6, 7, 12, 14, 17, 18, 19, 21, 22, 24 | 14 |
| Ambiguous | 0, 9, 16, 20 | 4 |
| Not assessable | 10, 23, 26 | 3 |
| Unsupported | None assigned | 0 |

“Supported” is limited to a broad marker-defined lineage signal in this dataset. It is not independent dataset validation, a verified author annotation, a clinical claim, or a label suitable for downstream prediction. Cluster IDs and labels were not changed.

## Evidence reviewed

### Local artifacts and repository records

- Canonical AnnData: data/processed/hnscc.h5ad — 143,441 × 2,000, size 2,389,799,522 bytes, SHA-256 c88cdfcf945a7e734f2c3a6727e6ac71e52c84becc75f07b342a9a589fc50482.
- Existing cluster assignment table: data/processed/experiments/clustering_v1/hnscc_clusters_v1.csv.gz — 143,441 rows, 27 cluster IDs, SHA-256 55fb94bb84960727869ad9f28bde9c5a807f39bc86cd9faa709c7fb8f3e7ee5a.
- Clustering sidecar: data/processed/experiments/clustering_v1/hnscc_clustering_v1.json — records the same canonical input hash, 27 clusters, 143,441 cells, 51 sample IDs, computational status, and biological status not independently validated.
- Sample-fraction crosswalk: data/hnscc_geo_fraction_manifest.csv.
- QC and alignment records: data/processed/qc_hnscc.json and data/processed/qc_hnscc_leiden.json.
- Full-gene count artifacts inspected read-only: data/processed/hnscc_raw.h5ad (151,680 × 33,545) and data/processed/hnscc_leiden.h5ad (143,441 × 33,545). Streaming scans of their sparse nonzero payloads found finite integer values from 1 to 32,550. These artifacts were not used to generate marker summaries.
- Preprocessing implementation: feature_engineering/preprocessing/pipeline.py, especially PreprocessConfig and normalize/run_pca. It specifies total-count normalization to target_sum 10,000, log1p, selection of 2,000 HVGs, and scale(max_value=10) before PCA. The HNSCC object records normalization/HVG/PCA flags and log1p metadata, but does not persist every run parameter; the exact normalization configuration is therefore partly code-supported rather than fully self-contained in the artifact.
- Prior reports: docs/task_10d_23_hnscc_scientific_remediation_report.md, docs/task_10d_66_four_dataset_clustering_report.md, docs/task_10d_67_four_dataset_scientific_validation_report.md, and docs/task_10d_68_biological_validation_initial_assessment.md.
- docs/task_10d_43_hnscc_scientific_validation_report.md was not present during inspection.

### Original study and reference sources

- NCBI GEO GSE164690: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE164690. GEO describes 6 HPV-positive and 12 HPV-negative HNSCC cases with tumor and matched peripheral-blood specimens, and reports 134,606 cells.
- Kürten et al., “Investigating immune and non-immune cell interactions in head and neck tumors by single-cell RNA sequencing,” Nature Communications (2021), DOI 10.1038/s41467-021-27619-4: https://doi.org/10.1038/s41467-021-27619-4. The paper describes CD45-positive PBL/TIL from 18 patients and CD45-negative non-immune cells from tumor specimens for 15 patients. Its author annotations are not a mapping for BSPAI’s 27 Leiden IDs.
- Puram et al., “Single-cell transcriptomic analysis of primary and metastatic tumor ecosystems in head and neck cancer,” Cell (2017), DOI 10.1016/j.cell.2017.10.044; GEO GSE103322: https://doi.org/10.1016/j.cell.2017.10.044 and https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE103322. This is an independent publication/reference candidate. The study distinguished malignant cells using inferred chromosomal alterations and WES in addition to epithelial markers, supporting the limitation that keratin expression alone does not establish malignancy.
- Peng et al., “Single-cell profiling of tumor-infiltrating TCF1/TCF7-positive T cells reveals a T lymphocyte subset associated with tertiary lymphoid structures/organs and a superior prognosis in oral cancer,” Oral Oncology (2021), DOI 10.1016/j.oraloncology.2021.105348, PMID 34044317; GEO GSE172577: https://doi.org/10.1016/j.oraloncology.2021.105348 and https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE172577. GEO and the paper describe six untreated oral-cancer patients. This is a candidate independent reference, not a completed comparison.

The literature supports the choice of broad marker families. It does not independently validate BSPAI cluster labels. No external reference matrix was downloaded or compared in Task 10D.87, and participant overlap between published cohorts was not assessed.

## Sample, patient and tissue reconciliation

The AnnData observation field sample contains 51 unique library-level values, each formatted with a GSM accession and HN case label. All 51 map to the 51 entries in data/hnscc_geo_fraction_manifest.csv. The local cluster table’s sample_id matches the AnnData sample for all 143,441 cells; cluster labels match AnnData obs leiden for all cells. There are no missing or extra cells in this join.

| Source fraction | GEO/library count | Local cells | Interpretation |
| --- | ---: | ---: | --- |
| PBL | 18 | 37,782 | Peripheral blood; not normal head-and-neck tissue |
| CD45+ | 18 | 63,202 | Tumor-derived CD45-positive sorted fraction, as supported by GEO/study records |
| CD45− | 15 | 42,457 | Tumor-derived non-immune sorted fraction; not synonymous with malignant epithelium |
| Total | 51 | 143,441 | 18 study-coded HN case groups |

HN02–HN04 lack a CD45-negative library in the crosswalk. The HN case labels are source-study group identifiers, not direct clinical identifiers. GEO/study-level HPV and treatment-naïve information is not attached at per-cell level in the canonical AnnData.

A source-count discrepancy remains unresolved: GEO describes 134,606 cells, while the local canonical object has 143,441 cells and the local pre-QC object has 151,680 cells; the local QC report records 8,239 removed cells. No barcode-level comparison against the exact published retained-cell set was conducted, so the additional 8,835 canonical cells relative to the GEO series summary are not reconciled.

## Expression and marker methodology

The canonical object has 2,000 unique gene-symbol index entries, 143,441 unique cell IDs, and numeric Leiden labels 0–26. It has no raw slot and no expression layer. Its X matrix is dense float64, finite throughout, ranges from -5.6838 to 10.0, and contains no exact zeros. This matches the documented scaled log1p pipeline (total-count normalization, log1p, HVG selection, scale capped at 10); it is not count-scale expression.

A predeclared 73-gene panel covered T cells, CD4/CD8/Treg candidates, NK, B/plasma, myeloid/monocyte/macrophage, dendritic, endothelial, fibroblast, pericyte/smooth muscle, epithelial, mast, Schwann and cycling-state markers. Forty-seven symbols were present and 26 absent. All four pan-T markers (CD3D, CD3E, TRAC, CD2) and all three CD4 candidates (CD4, IL7R, LTB) were absent; CD8A, NKG7, EPCAM, PECAM1 and CDH5 were also absent. Missing markers were not reconstructed.

Marker summaries were computed in 1,024-row chunks from the canonical matrix for all 143,441 cells, aggregating mean and standard deviation by the pre-existing cluster label. No positive-cell percentage, raw detection rate, p-value, differential-expression test, annotation transfer, or clustering rerun was performed. Resource preflight observed 15.64 GiB physical RAM, 2.42 GB available RAM at 85% utilization, and 79.76 GB free on C:. The canonical matrix was streamed in 1,024-row blocks; sparse count values were scanned in chunks without loading full matrices into memory. Full details and gene availability are in data/processed/experiments/hnscc_biological_validation_v1/hnscc_marker_summary_v1.csv.

## Cluster findings

The per-cluster evidence and caveats are in data/processed/experiments/hnscc_biological_validation_v1/hnscc_cluster_assessment.csv.

- Broad marker-supported signals remain in myeloid/monocyte-associated clusters 2 and 15; vascular/endothelial cluster 8; fibroblast/stromal cluster 11; epithelial cluster 13; and mast-cell cluster 25. Clusters 4 (B-lineage) and 6 (myeloid-associated) are partial because 21.1% and 15.1%, respectively, map to CD45-negative tumor libraries, which conflicts with immune-lineage interpretation. For clusters 2 and 15, PBL enrichment means the evidence supports blood myeloid cells, not tumor-associated myeloid cells. Epithelial cluster 13 does not establish malignant identity.
- Cytotoxic lymphoid/NK-like signals in clusters 1, 3 and 7 remain T/NK-ambiguous because the canonical matrix lacks the core pan-T genes. Cluster 5 has a regulatory/activated T-like marker pattern, but T-cell identity and Treg subtype cannot be confirmed without the missing T-cell panel.
- Vascular, epithelial, stromal and plasma/B-lineage patterns in clusters 12, 14, 17, 18, 19, 21, 22 and 24 remain partial because of marker overlap, mixed source fractions, limited case breadth, or strong case concentration.
- Clusters 0, 9, 16 and 20 are ambiguous due to no coherent available marker module or competing lineage-associated signals.
- Clusters 10, 23 and 26 are not assessable: essential lineage markers are missing, and cluster 26 contains only 17 cells.

The cluster-level assessments are initial broad-lineage hypotheses. A cluster with a marker pattern can still contain multiple cell states, ambient RNA, or doublets; this task did not perform a cell-level doublet or ambient-RNA audit.

## Independent reference status

Potential references were identified but not compared:

1. GSE103322 / Puram et al. (2017), an oral-cavity primary/metastatic HNSCC single-cell study. Its malignant-cell calls used multiple evidence types, including inferred CNV and WES.
2. GSE172577 / Peng et al. (2021), six untreated oral-cancer cases with a study focused on TCF7-positive tumor-infiltrating lymphocytes.

Both provide biological context, but neither was locally inspected or computationally compared to this cluster assignment table. Different GEO accessions do not by themselves prove participant non-overlap. No independent biological validation is claimed.

## Human review readiness

The evidence packet is prepared for qualified review, but this report does not simulate review. HUMAN SCIENTIFIC REVIEW PENDING.

Required reviewers:
- HNSCC/head-and-neck tumor biologist.
- Tumor immunologist with lymphoid and myeloid expertise.
- Single-cell transcriptomics/computational biology reviewer.

Questions for review:
1. Are the broad lineage signals and their limitations described appropriately?
2. How should PBL-enriched clusters be separated from tumor-derived populations in any future analysis?
3. What cell-level evidence is required to distinguish NK from cytotoxic T cells and regulatory T cells?
4. Is the source-count discrepancy material, and what exact barcode manifest can resolve it?
5. What independent reference and participant-overlap checks are necessary before label transfer?
6. What orthogonal evidence is needed before calling any epithelial cluster malignant?

## Final decision and limits

**Partially biologically supported — broad-lineage marker support only.** Six clusters meet the broad-lineage screen, 14 are partial, 4 ambiguous, and 3 not assessable; none unsupported. This does not establish the 27 clusters as a validated cell taxonomy.

Tumor/normal comparisons are blocked because there is no normal head-and-neck specimen in this cohort. Malignant-cell claims are not supported. Independent comparison is pending. Target-specific analysis, protein co-expression, therapeutic efficacy, safety and clinical outcome claims are outside the evidence.

No model was trained. No source code, original AnnData, raw-count artifact, cluster label, clustering sidecar, feature store, database or Docker resource was changed. No HCC or NSCLC decision/readiness status was reassessed, and PDAC biological validation remained out of scope. Only new versioned validation outputs and Task 10D.87 documentation were created. The repository ignore rule at .gitignore line 58 excludes data/processed/experiments/*; the two new HNSCC CSVs are present locally but do not appear in git status. The ignore rule was not changed and the CSVs were not force-added.
