# Task 10D.87 — HNSCC Evidence and Provenance Inventory

## Local evidence

| Artifact | Verified contents/provenance | Use in this task |
| --- | --- | --- |
| data/processed/hnscc.h5ad | 143,441 × 2,000; 2,389,799,522 bytes; SHA-256 c88cdfcf945a7e734f2c3a6727e6ac71e52c84becc75f07b342a9a589fc50482; sample and leiden obs; X_pca and graph; no raw slot/layers | Canonical expression representation and existing labels |
| data/processed/hnscc_raw.h5ad | 151,680 × 33,545 sparse matrix; 1,558,650,256 bytes; X/data values finite, integer-valued, range 1–32,550; SHA-256 not recomputed because this was not an analysis input | Read-only check of available count-scale artifact; not used for marker summary |
| data/processed/hnscc_leiden.h5ad | 143,441 × 33,545 sparse matrix with sample/leiden; 1,539,554,794 bytes; X/data values finite, integer-valued, range 1–32,550; SHA-256 not recomputed because this was not an analysis input | Read-only count-scale provenance check; not used to reconstruct missing markers |
| data/processed/experiments/clustering_v1/hnscc_clusters_v1.csv.gz | 143,441 rows; cell_id, cluster, sample_id; 27 cluster IDs; SHA-256 55fb94bb84960727869ad9f28bde9c5a807f39bc86cd9faa709c7fb8f3e7ee5a | Exact match to canonical obs labels and sample IDs |
| data/processed/experiments/clustering_v1/hnscc_clustering_v1.json | Sidecar records input hash equal to current canonical hash, output hash equal to cluster table hash, 143,441 cells, 27 clusters, 51 libraries and computational validation only | Provenance check; sidecar limitations retained |
| data/hnscc_geo_fraction_manifest.csv | 51 GSM-to-HN-case-to-fraction rows with source GEO URLs | Library-level source reconciliation |
| data/processed/qc_hnscc.json | 143,441 cells, 2,000 genes, 27 clusters, 51 local samples, raw input 151,680 × 33,545 | QC checkpoint facts |
| data/processed/qc_hnscc_leiden.json | Records 143,441 mapped cells, 8,239 QC-removed cells, no duplicate IDs, no orphan IDs, no sample mismatch | Alignment provenance |
| data/processed/log_hnscc.txt | Pipeline run log; reports checkpoint dimensions, markers and QC summary | Supporting local processing history |
| feature_engineering/preprocessing/pipeline.py | Default config target_sum=10,000, n_top_genes=2,000, n_pcs=50; normalize_total then log1p; scale(max_value=10) before PCA | Processing implementation; not a substitute for an artifact-specific parameter manifest |
| docs/task_10d_23_hnscc_scientific_remediation_report.md | Prior source/fraction, expression scale and legacy feature limitations | Prior evidence reviewed |
| docs/task_10d_66_four_dataset_clustering_report.md | Computational clustering status and caveat that clusters are not biological cell types | Existing clustering validation context |
| docs/task_10d_67_four_dataset_scientific_validation_report.md | HNSCC sample, cluster and feature readiness limitations; GEO/local count discrepancy | Prior cross-dataset evidence reviewed |
| docs/task_10d_68_biological_validation_initial_assessment.md | Prior four-dataset biological validation context | Prior assessment reviewed |

The local versioned summary data/processed/experiments/hnscc_biological_validation_v1/hnscc_marker_summary_v1.csv contains 1,971 cluster-marker rows (73 genes × 27 clusters), 47 observed genes and 26 unavailable genes. It reports cluster mean/SD of scaled log1p signal and does not contain a detection percentage.

## External authoritative and scientific sources

1. [NCBI GEO GSE164690](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE164690): series metadata and linked GSM sample records; source describes the HNSCC cohort and matched blood/tumor design.
2. [Kürten et al. 2021, DOI 10.1038/s41467-021-27619-4](https://doi.org/10.1038/s41467-021-27619-4): original study for GSE164690; describes 18 patient PBL/TIL samples and CD45-negative non-immune tumor samples from 15 patients. Same study, not an independent clustering validation.
3. [Puram et al. 2017, DOI 10.1016/j.cell.2017.10.044](https://doi.org/10.1016/j.cell.2017.10.044), [GEO GSE103322](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE103322): independent published HNSCC reference candidate; used multiple evidence types including inferred CNV and WES for malignant-cell distinction. Participant non-overlap with GSE164690 is not independently verified here.
4. [Peng et al. 2021, DOI 10.1016/j.oraloncology.2021.105348, PMID 34044317](https://doi.org/10.1016/j.oraloncology.2021.105348), [GEO GSE172577](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE172577): independent published oral-cancer reference candidate with six untreated cases; participant non-overlap is not independently verified here.

GSE103322 and GSE172577 were not found among the locally inspected HNSCC artifacts and were not downloaded or compared. They are cited as reference candidates and marker context only.

## Provenance limitations

- The canonical HNSCC object preserves sample IDs and numeric Leiden labels, but not a direct patient_id, tissue_fraction, HPV, treatment, author cell-type label, or clinical outcome column.
- The GEO-to-case/fraction crosswalk resides in a separate manifest rather than in obs.
- Current code indicates the normalization settings, while the exact run configuration is not fully embedded in the canonical artifact.
- GEO reports 134,606 cells while the local QC-derived object contains 143,441; the exact barcode set difference is not resolved.
- No independent matrix comparison, annotation transfer, inferential differential expression, doublet analysis, histology comparison or human expert review was performed. The new experiment CSVs are locally present but hidden from git status by the existing .gitignore line 58 rule for data/processed/experiments/*; no Git ignore/configuration change was made.
- Literature markers provide biological context; they do not confirm cell identity in this specific object.

## Reproducibility and preservation

The canonical H5AD hash matched the clustering sidecar input hash, and the compressed cluster table hash matched its sidecar output hash. The label table had a one-to-one cell join to all 143,441 canonical observations with exact cluster and sample equality. The current canonical labels remain numeric computational assignments only.

Only new Task 10D.87 documentation and versioned assessment summaries were added. Raw count artifacts, canonical AnnData, feature stores, cluster label table, sidecar, code, databases and Docker resources were not modified.
