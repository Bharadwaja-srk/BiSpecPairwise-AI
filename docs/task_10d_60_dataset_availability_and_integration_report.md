# Task 10D.60 — Dataset Availability and Integration Report

## How availability is represented

The backend dataset endpoint checks the indication-specific checkpoint path and its processing metadata. In this checkout, `/api/datasets/{indication}` reports `dataset_file_status=present` and `status=available` for all four datasets. This means the configured checkpoint and metadata are available to the backend; it does not mean the dataset passes every scientific analysis gate.

The feature-store endpoint separately reports numeric row completeness and provenance/readiness. The expression endpoint is stricter and serves only validated persisted analytical artifacts. It does not calculate features on demand.

## Four-indication inventory

| Indication | Source accession / raw artifact | Backend checkpoint | Verified backend metadata | Feature-store state | Descriptive expression state |
|---|---|---|---|---|---|
| NSCLC | GSE131907; `data/raw/GSE131907_Lung_Cancer_normalized_log2TPM_matrix.rds.gz` (865,847,230 bytes) | `data/processed/nsclc.h5ad` (3,482,003,494 bytes); patient-expression source `data/processed/nsclc_v2/nsclc_log1p_norm.h5ad` (348,019,447 bytes; 88,144 × 29,634 in its manifest) | 208,505 cells in dataset metadata; backed sample endpoint returns 58 distinct source sample records | 9/9 numeric rows complete; this is not training readiness | Available for pairs present in the versioned store. Current expression record has 11 patient groups and uses 21/22 crosswalk specimens. Same-cell RNA co-detection is available. Separate gene-specific tumor/reference contrast is unavailable. Readiness remains `review_required`. |
| PDAC | GSE205013; `data/raw/GSE205013_RAW.tar` (2,106,501,120 bytes) | `data/processed/experiments/pdac_200k.h5ad` (55,712,327 bytes; 200,000 × 2,000 checkpoint) | 200,000 cells and 27 sample groups | Unavailable; no validated PDAC feature store | Blocked. No reviewed per-sample tissue/treatment manifest or validated cell-population annotations; no patient-level expression record is exposed. The separate PCA artifact does not supply these missing metadata. |
| HNSCC | GSE164690; `data/raw/GSE164690_RAW.tar` (753,121,280 bytes) | `data/processed/hnscc.h5ad` (2,389,799,522 bytes) | 143,441 cells and 51 sample groups | 9 rows, all incomplete due to missing `safety_score`; provenance/annotation review is also required | Blocked. Expression scale and cell populations remain under review. Peripheral-blood fractions cannot be presented as tumor or normal head-and-neck tissue. |
| HCC | GSE156625; `data/raw/GSE156625_HCCscanpyobj.h5ad.gz` (839,086,794 bytes) | `data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad` (1,206,307,251 bytes); patient-expression artifact under `data/processed/hcc_v2/` | 73,589 cells; backed sample endpoint returns 58 distinct specimen records and 15 source `patientno` labels | 9/9 numeric rows complete, with provenance and population annotation `review_required` | Available for pairs present in the versioned HCC values artifact. 14 matched patient groups use 57/58 source specimens; one healthy-donor specimen is excluded. Tumor/reference means are available. Same-cell co-detection is unavailable. Readiness remains `review_required`. |

Counts above are source records or sample groups unless specifically identified as patient groups. They must not be interpreted as independent patient counts. In particular, the HCC `patientno` value count is not a claim of 15 independent matched patients.

## Artifact integrity and provenance

- NSCLC `data/processed/nsclc_v2/processing_manifest.json` records the versioned matrix hash, output path, dimensions and normalization (library-size scaling to 10,000 followed by natural `log1p`). The current matrix SHA-256 was computed and matches the manifest: `adfd43d6174ea033aec427f2ef5dfae687956ea7e8246f5adc0cac79f56223d1`. The API now enforces that check before returning persisted NSCLC measurements.
- HCC expression reads verify the manifest hashes for `patient_safety_values.csv`, `sample_patient_crosswalk.csv`, and `preprocessing_config.json`; the focused external-artifact tests passed against the current files. The manifest records library-size scaling to 10,000 and natural `log1p`.
- PDAC PCA report/output validation is covered by the existing dataset-metadata tests and service gate. PCA is a separate artifact and is not treated as expression analysis or biological annotation.
- HNSCC and the raw source files were confirmed present by path and file size. Their raw-file hashes were not recomputed during this implementation task.

## Candidate target availability

The UI obtains 64 unique symbols from `docs/target_universe/target_universe_draft_v3.csv`. The new API response sets `scientifically_approved=false`, `approval_status=pending_scientific_approval`, and `gene_coverage_verified=false`. It deliberately does not expose the draft’s rationale or old coverage fields as current evidence. A selected pair returns measurements only if an indication-specific persisted artifact contains that pair; no arbitrary symbol mapping or zero-fill is performed.

Task 10D.59 remains the governing approval record: no target or target-pair approval evidence was found there. The faculty-approved exploratory direction in Task 10D.60 is not represented as target-level or indication-level approval.

## Integration gaps preserved

- No independent cell-type comparison is exposed for these patient-level artifacts.
- NSCLC’s source-labeled `tLung` population is a mixed tumor microenvironment, not a validated malignant-cell subset.
- HCC values use all cells in source tissue groups; clusters are not displayed as cell types.
- PDAC and HNSCC checkpoints are available, but scientific population/sample metadata blocks expression claims.
- A numeric complete feature row and checkpoint presence do not permit model training or clinical ranking.
