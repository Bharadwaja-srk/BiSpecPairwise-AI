# Task 10D.22 — PDAC Scientific Data Remediation and Versioned Feature Generation

**Review date / dataset:** 2026-12-05 · PDAC — GSE205013
**Decision:** PDAC remains **BLOCKED** for feature readiness. The target-loss discrepancy is resolved: four targets were removed by 2,000-HVG subsetting, not absent from the source or full normalized checkpoint. No feature store or replacement AnnData was created because sample-level tissue/treatment curation and usable cell-population annotations are incomplete in the local artifacts.

## Executive decision

The local source archive has 27 complete 10x feature/barcode/matrix triplets. All feature tables agree, each contains 36,601 unique Ensembl IDs, and each of the five clinical target symbols maps to a unique ID. All five corresponding rows also occur in the existing full normalized matrix. Only CTLA4 occurs in the 2,000-HVG checkpoints because ordinary HVG subsetting discarded CD274, ERBB2, ERBB3, and PDCD1. Their absence from that checkpoint does not establish biological non-expression.

The repository already contains a guarded target-preserving preprocessing implementation in `feature_engineering/pdac_preprocessing.py`. It selects the union of HVGs and required target genes and refuses to proceed without a complete sample manifest. New tests verify preservation of all five canonical targets and deterministic normalization behavior on a small synthetic matrix. These checks validate the code path; they are not expression measurements or annotations from the PDAC cohort.

The cohort varies across primary pancreatic tumors and liver metastases, and across pre- and post-chemotherapy collection. The local processed AnnData files have sample IDs but no verified per-cell cell-type or malignant-cell annotations. The original study reports biological cell annotations in its analysis, but those assignments are not included in the project matrices or mapped onto the project’s different 282,767-cell filtered object. The local study inputs also contain no normal-pancreas reference. Tumor-cell expression, normal-reference safety, double-positive fraction, and other population-dependent quantities therefore cannot be responsibly calculated from current local metadata.

**No versioned feature store was created.** No feature values were generated. The correct gate outcome is **BLOCKED**, not `FEATURE_READY` or training-ready.

## Repository state and evidence package

The initial Git status contained pre-existing edits to backend, frontend, and ML service/tests, plus untracked Task 10D.14–10D.21 reports, NSCLC versioned packages, and NSCLC code/tests. Those files were preserved. This task changed only:

- `tests/feature_engineering/test_pdac_preprocessing.py` — three additional regression tests.
- `docs/task_10d_22_pdac_scientific_remediation_report.md` — this report.

Inputs reviewed included:

- `docs/task_10d_14_four_dataset_training_readiness_gate.md` and `docs/task_10d_16_scientific_remediation_progress.md` through `docs/task_10d_21_nsclc_primary_source_adjudication.md`.
- `docs/pdac_readiness.md`, `docs/dataset_inventory.md`, `docs/dataset_integrity.json`, `docs/pca_investigation.md`, `data/pdac_200k_report.json`, PDAC PCA reports/logs, and the clinical curation `docs/target_universe/clinical_four_indication_draft_v3.csv`.
- `feature_engineering/pdac_preprocessing.py`, `feature_engineering/preprocessing/pipeline.py`, `feature_engineering/preprocessing/run_10x_dataset.py`, `scripts/experiments/pdac_downsample_200k.py`, and `tests/feature_engineering/test_pdac_preprocessing.py`.
- The source archive `data/raw/GSE205013_RAW.tar` and existing PDAC AnnData checkpoints.
- Primary public sources: [NCBI GEO GSE205013](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE205013), [Werba et al. (2023)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9925748/), and the [GEO record for GSM6204109 / P01](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM6204109).

The original study reports 27 patients; 10 primary pancreatic specimens collected at resection, 7 primary specimens collected by biopsy, and 10 liver metastases. Seven patients had chemotherapy before collection and 20 were untreated. Its primary-tumor treatment analysis used 11 untreated and 6 treated primary specimens, excluding liver biopsies. GEO identifies P01/GSM6204109 as an untreated liver-metastasis sample. This establishes that sample site and treatment vary. The complete per-GSM tissue/treatment table is not staged locally, so no local manifest was silently reconstructed from sample suffixes or cohort totals.

## Local artifacts and actual preprocessing

| Artifact | Size | Verified content / use |
|---|---:|---|
| `data/raw/GSE205013_RAW.tar` | 2,106,501,120 bytes | GEO supplementary 10x MTX/TSV archive; 27 complete sample triplets. GEO notes that despite “RAW” in the filename, the matrices are filtered CellRanger output. |
| `data/processed/pancreatic_f32_raw.h5ad` | 4,458,043,765 bytes | 308,181 × 36,601 sparse CSR count matrix, stored as float32 after an explicit int64-to-float32 recast. Recasting changed storage dtype, not the count-generating process. |
| `data/processed/pancreatic_f32.stage_normalized.h5ad` | 4,445,367,082 bytes | 282,767 × 32,691 sparse CSR float32 matrix. Existing logs record QC, filtering, total-count normalization, and `log1p`; `uns` has a normalization marker. Its `obs` lacks `sample_id` and patient/tissue/treatment columns. |
| `data/processed/backups/pancreatic_f32.stage_hvg.full_282767_pre_pdac200k.h5ad` | 207,498,639 bytes | Preserved 282,767-cell, 2,000-HVG checkpoint. |
| `data/processed/experiments/pdac_200k.h5ad` | 55,712,327 bytes | Current 200,000 × 2,000-HVG downsample, float32 sparse matrix. Has 27 `sample_id` values and QC/HVG/normalization markers; no `patient_id`, `tissue_origin`, `treatment_status`, or cell-type annotation columns. |
| `data/raw/pdac_200k.h5ad` | 55,712,327 bytes | Another 200,000 × 2,000 checkpoint; not a full-gene source. |

`feature_engineering/preprocessing/pipeline.py::PreprocessConfig` defines `min_genes=200`, `min_cells=3`, mitochondrial fraction `<20`, `target_sum=10,000`, and `n_top_genes=2,000`. `normalize` calls Scanpy total-count normalization and then `log1p`; `highly_variable_genes` subsets to 2,000 features. Logs record 308,181 × 36,601 raw, 282,767 × 32,691 post-filter/normalized, and 282,767 × 2,000 after HVG selection. PCA and clustering markers in the current 200k artifact do not supply cell identities.

Read-only checks of the local 200k checkpoint found 200,000 rows, 2,000 unique variable IDs, 27 non-null unique sample IDs, unique cell names, finite nonnegative stored values, and the expected `P01`–`P27` sample suffixes. The `sample` field has only three values (0/1/2) and is a processing-batch field, not a biological population. GEO and the article identify 27 patient samples in the cohort; the project AnnData has no formal `patient_id` column. The Pxx suffix is a candidate grouping key consistent with those sources but does not supply missing per-sample pathology and treatment labels.

## Target-gene discrepancy and audit

All 27 archived `features.tsv.gz` tables were compared without rewriting them. Their 36,601-row feature maps agree and contain unique Ensembl IDs. Five canonical symbols map as follows:

| Canonical target | Ensembl ID in all 27 source feature tables | Full normalized checkpoint | 2,000-HVG checkpoint |
|---|---|---:|---:|
| CD274 | ENSG00000120217 | Present | Absent |
| CTLA4 | ENSG00000163599 | Present | Present |
| ERBB2 | ENSG00000141736 | Present | Absent |
| ERBB3 | ENSG00000065361 | Present | Absent |
| PDCD1 | ENSG00000188389 | Present | Absent |

The discrepancy is explained by the normal HVG operation: four required features were dropped when the matrix was reduced to 2,000 genes. All five rows remain in the full normalized object, so they passed the across-cell `min_cells=3` gene filter. This does not establish how many cells or which patients express them, nor expression in malignant cells. Symbols were matched exactly; no unverified aliases were substituted.

The existing `feature_engineering/pdac_preprocessing.py` path keeps the union of HVGs and required targets, preserves Ensembl IDs and gene symbols, reports missing/ambiguous mappings, and does not fabricate absent genes. Its CLI requires a complete manifest and a separate output path. This path is appropriate for the HVG discrepancy after the manifest and input annotations are verified; it was not run here.

## Sample, specimen and patient provenance

- GEO and the original study describe 27 patient samples, P01–P27; local IDs have form `GSM6204109_P01` through `GSM6204135_P27`. There are 27 candidate patient-level groups in the cohort, not 200,000 independent units.
- Local AnnData has `sample_id` but no structured `patient_id`, source tissue, treatment status, procedure, histology, or per-patient response. The sample prefix identifies the GEO accession and Pxx alias, but the full per-sample crosswalk remains unstaged.
- Public GEO evidence identifies P01 as untreated liver metastasis. The study reports 10 liver metastases, 17 primary specimens, and pre/post-chemotherapy variation. Pxx numbering cannot be treated as a primary/untreated selection rule.
- No normal-pancreas specimens or verified adjacent-normal samples occur in this GEO cohort. A liver metastasis is tumor, not normal pancreas.
- The original study reports broad and finer cell populations from clustering/markers and used InferCNV to distinguish malignant epithelial cells from normal epithelial cells. Those per-cell labels are absent from the local AnnData files. Local normalized `obs` has QC columns and batch; the 200k checkpoint adds `sample_id`. No author cell labels or cluster-to-author-label crosswalk were found locally.

## Feature design and availability

| Feature(s) | Required scientific input | PDAC finding and decision |
|---|---|---|
| `target_activity_1`, `target_activity_2` | Expression in a defined tumor-cell / malignant-epithelial population with patient/sample-aware aggregation. | **Unavailable.** Counts are present, but no verified malignant-cell mask maps to the local project cells. Do not summarize all cells in a tumor specimen as tumor-cell target expression. |
| `single_ratio_max`, `single_ratio_min`, `double_positive` | Same-cell expression of both targets in a defined population and validated threshold. | **Unavailable.** Population and threshold are not validated for this project matrix. Do not infer co-expression from cluster IDs or HVG membership. |
| `safety_score` | Appropriate normal-pancreas reference with validated cell populations and fixed definition. | **Unavailable.** GSE205013 supplies tumor specimens, including liver metastases, not normal pancreas. No local independent normal-pancreas reference is staged. |
| `pearson_correlation` | Defined population, sample scope, normalization and aggregation unit. | **Unavailable as a tumor-cell feature.** It would vary with malignant, immune, stromal and other cell composition and with site/treatment. |
| `pathway_similarity`, `pathway_shared_count` | Frozen pathway resource and exact canonical symbols. | Local KEGG coverage exists for all five targets, but no PDAC feature rows were generated. Static values would not solve missing expression features or create a complete store. |
| `gene_embedding_similarity`, `gene_embedding_distance` | Frozen embedding resource and exact canonical symbols. | Local Gene2Vec covers the five targets, but no PDAC feature rows were generated. Static values do not establish expression or annotation. |

The expected `data/precomputed_features_pdac.json` does not exist. A complete validated 11-feature store cannot be produced from the present annotation state. Unsupported features remain unavailable rather than set to zero or imputed.

## Clinical and independent-group context

The current clinical curation has two `eligible_training=yes` PDAC programs/pairs: zenocutuzumab (ERBB2__ERBB3, NRG1-fusion-positive approval) and KN046 (CD274__CTLA4, Phase III registry record). Cadonilimab (PDCD1__CTLA4) is an ineligible retrospective observational record. The five target symbols occur across reviewed clinical records, but they are not five independent pair groups. Eligibility and `stage_rank` were not used as expression labels.

The study design supports 27 patient-level groups across the full cohort; the local checkpoint has 27 Pxx sample IDs. The primary untreated subset used in the publication (11 patients) is not identified by an approved local per-sample manifest. The feature store has zero rows, no pairwise feature attachments, and no evaluation groups. No independent external PDAC feature cohort is staged locally.

## Resource limits and run decision

At inspection, Windows reported 15.64 GiB total RAM and 3.64 GiB available (76% in use); C: had 86.84 GiB free. Existing full-cell normalization logs record about 10.4 GB peak RSS. The source archive is 2.11 GB and the normalized matrix is 4.45 GB on disk. Scanpy is not installed in the active Python environment. A full-data preprocessing run was not justified under current headroom and would not resolve the annotation/crosswalk blockers. Existing AnnData objects were inspected in backed read-only mode. The archive audit read only its 27 small feature tables, not the count matrices.

## Changes and validation

Three regression tests were added to `tests/feature_engineering/test_pdac_preprocessing.py`:

1. All five clinical target symbols map uniquely and remain selected when none are HVGs.
2. An unverified alias does not silently map to a canonical target.
3. A tiny synthetic matrix follows total-count normalization plus `log1p` deterministically, preserves sample/GEO/patient metadata, and retains target genes. This is a computational path test, not a biological measurement.

Validation:

- `python -m pytest tests/feature_engineering/test_pdac_preprocessing.py -q` — **14 passed**.
- Read-only archive/checkpoint audit — all 27 feature tables agree; all five target mappings are in the full normalized matrix; four are absent from the 2,000-HVG matrix and CTLA4 remains.
- Read-only checkpoint validation — 200,000 × 2,000; 27 unique non-null sample IDs; unique cell/variable IDs; finite nonnegative sparse values; no `patient_id` or cell-type annotation column.
- `git diff --check` — passed. Git printed line-ending conversion notices for three pre-existing modified files (`backend/app/services/ml_service.py`, `ml/service/app.py`, and `tests/ml/test_ml_api_validation.py`); no whitespace errors were reported.

No XGBoost training, prediction, ranking, SHAP, performance analysis, feature generation, dataset preprocessing, raw-data edits, existing-checkpoint changes, model/artifact overwrites, database changes, Docker operations, commit, or push occurred. No NSCLC artifact was modified.

## Readiness and exact next actions

**PDAC: BLOCKED for feature readiness.** A target-preserving preprocessing path and regression coverage exist, and all five canonical target rows are in the source/full normalized data. The blockers are the absence of a staged, reviewed 27-sample source crosswalk and per-cell biological population labels mapped to the local count matrix. Normal-pancreas safety data are also absent.

1. Stage a source-pinned 27-row crosswalk from GEO sample records and the original study supplement: `sample_id`, GSM, Pxx patient alias, primary versus liver site, pre/post-treatment, procedure, source URL/version, and review status. Resolve disagreements between GEO sample records and the paper; leave uncertain values unresolved. Derive the 11 primary pretreatment sample IDs from the crosswalk, not sample-number assumptions.
2. Obtain the author’s per-cell annotation/CNV classification with barcode/sample keys, or have a qualified reviewer approve a documented annotation workflow and markers. Verify exact mapping to the local CellRanger-filtered cells before using labels.
3. Obtain an appropriate normal-pancreas reference if `safety_score` remains required. Do not substitute liver metastases or encode missing safety as zero.
4. In a monitored Linux/Scanpy environment with memory headroom well beyond the historical 10.4 GB peak, run only reviewed samples into a new `data/processed/pdac_v2/` location. Preserve raw data and checkpoints; record manifest, mapping audit, config, hashes, exclusions and software versions.
5. Generate population-specific feature rows only after annotation and provenance review. Reassess all 11 feature statuses and the feature-store gate. Do not attach clinical ranks as labels or infer pairwise readiness from two PDAC clinical programs.

The status remains **BLOCKED**. A future feature store must not be represented as training-ready without independent scientific and leakage review.
