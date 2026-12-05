# Task 10D.16 — Four-Dataset Scientific Remediation Progress

**Date:** 2026-12-04  
**Scope:** repository/data integrity, read-only AnnData and source-metadata
validation, HCC patient-group metadata correction, and leakage/readiness review.

## Executive status

This pass made two data-backed corrections/progress steps without generating
features:

1. HCC AnnData has 58 specimen labels and 58 library-level `patient_id` values,
   but also preserves 15 source patient/group labels in `patientno`. The HCC
   backend sample endpoint now uses `patientno` and the React view describes
   these as source patient/group labels. The reconstruction report independently
   records that `patient_id` is library-level and that `patientno` contains the
   15 patient labels.
2. The PDAC raw archive was inspected without extraction. All 27 10x feature
   tables were read and joined to the active checkpoint's Ensembl gene IDs.
   Each of the five clinical target symbols maps uniquely in the source tables;
   only CTLA4 is present in the active 2,000-HVG checkpoint.

The current gates remain **NSCLC REVIEW_REQUIRED, PDAC BLOCKED, HNSCC BLOCKED,
HCC REVIEW_REQUIRED**. No indication has defensible feature-backed training
contrasts plus independent validation. No preprocessing, feature generation,
model fitting, metric calculation, Docker operation, or database operation was
performed.

## Baseline and integrity

Initial Git state was `main...origin/main`. Existing working-tree changes were
preserved:

- Modified from Task 10D.15: `backend/app/services/ml_service.py`,
  `ml/service/app.py`, and `tests/ml/test_ml_api_validation.py`.
- Pre-existing untracked report: `docs/task_10d_14_four_dataset_training_readiness_gate.md`.
- Pre-existing Task 10D.15 report:
  `docs/task_10d_15_ml_pipeline_implementation_progress.md`.

The Task 10D.10 and Task 10D.11 report files are absent. The requested Task
10D.14, Task 10D.15, and NSCLC Task 10D.13 reports were read. The existing
Task 10D.14 report was not edited.

`models/xgb_pairwise_v1.pkl` and `data/precomputed_features_pdac.json` remain
absent. Three existing JSON feature stores remain in place.

## Stage decisions

| Stage | Status | Work completed / gate |
|---|---|---|
| 1 — Baseline and integrity | **COMPLETE** | Git state, prior work, artifact presence/sizes, backed metadata, available memory/disk, clinical labels, and local input gaps were checked. |
| 2 — NSCLC | **REVIEW_REQUIRED** | Verified `tLung`/`nLung` separability and counts; scale, estimand, threshold, patient crosswalk, and normalized-RDS access remain unresolved. Existing feature store preserved. |
| 3 — HCC | **PARTIAL; REVIEW_REQUIRED** | Found and surfaced the 15-label `patientno` grouping field; cell identity mapping, source accession validation, and unequal-rank clinical pairs remain unresolved. |
| 4 — PDAC | **PARTIAL; BLOCKED** | Validated source target-symbol mappings and checkpoint retention; sample manifest, biological annotation, and normal-pancreas reference are absent. Versioned preprocessing was not run. |
| 5 — HNSCC | **BLOCKED** | Current inputs lack validated biological populations, sample-fraction/PBL exclusions, and a suitable tissue-normal source for `safety_score`. |
| 6 — Shared pipeline | **REVIEW_REQUIRED** | The common 11-feature order is present, but measurement scales/definitions are not sufficiently comparable. Clinical conflicts and independent-group limits remain. |
| 7 — Training preparation | **BLOCKED** | Current evidence yields 14 feature-backed contrasts, all NSCLC, across seven label-consistent pair groups; folds have only two held-out contrasts total and no external evaluation set exists. No training table/model was produced. |

## Dataset artifact inventory

Sizes below are local file sizes in bytes. The listed NSCLC raw/feature/processed,
HNSCC raw/Leiden, HCC legacy/canonical, and PDAC active AnnData objects were
opened one at a time in backed read-only mode for shape, dtype,
observation/variable metadata, and processing-marker inspection. Other files
in the inventory were size-checked only.

| Dataset | Raw/source artifacts | Processed artifacts | Verified dimensions / notes |
|---|---|---|---|
| NSCLC — GSE131907 | UMI matrix 408,736,818; normalized log2TPM RDS archive 865,847,230; annotation 1,886,187 | `nsclc_raw.h5ad` 2,680,903,530; `nsclc_feat.h5ad` 1,154,341,104; `nsclc.h5ad` 3,482,003,494 | 208,506×29,634 raw; 88,144×29,634 feature input; 208,505×2,000 processed object. `Sample_Origin` records 11 `tLung` samples (45,149 cells) and 11 `nLung` samples (42,995 cells). |
| PDAC — GSE205013 | 10x TAR 2,106,501,120 | Active `pdac_200k.h5ad` 55,712,327; preserved 282,767-cell checkpoint 207,498,639 | Active checkpoint 200,000×2,000, 27 sample IDs. Archive contains 27 barcode/feature/matrix triplets; all feature tables contain 36,601 rows. |
| HNSCC — GSE164690 | 10x TAR 753,121,280 | `hnscc_raw.h5ad` 1,558,650,256; `hnscc_leiden.h5ad` 1,539,554,794; `hnscc.h5ad` 2,389,799,522 | Raw 151,680×33,545; Leiden 143,441×33,545, 51 sample IDs and 27 numeric clusters. Current `obs` in the Leiden object contains only `sample` and `leiden`. |
| HCC — GSE156625 | source H5AD gzip 839,086,794 | `hcc.h5ad` 1,232,076,715; legacy `hcc_logcounts.h5ad` 405,610,707; canonical `hcc_bspai_2000hvg_pca50.h5ad` 1,206,307,251; raw reconstruction 121,907,574 | Legacy 73,589×19,852; canonical 73,589×2,000. The canonical and legacy objects preserve 58 specimen labels and 15 `patientno` labels. |

An initial Windows CIM query was unavailable. A read-only Windows memory API and
disk query reported **15.64 GiB total RAM, 3.08 GiB available (80% used)** and
**87.22 GiB free of 475.77 GiB on C:** at the inventory snapshot. Peak task
memory was not measured. This headroom is insufficient to justify parsing the
large NSCLC normalized RDS or rerunning multi-gigabyte preprocessing. No raw
matrix was loaded into memory.

## Dataset remediation findings

### NSCLC

- The local raw AnnData declares integer `X` (`int32`), has 58 sample aliases,
  seven `Sample_Origin` values, author-provided broad/refined/subtype annotation
  columns, and no patient ID. `nsclc_feat.h5ad` is 88,144×29,634 integer UMI
  counts with only `tLung` and `nLung`; its 22 samples and cell counts match the
  11+11 origin split. The current selected feature populations mix those
  origins. The origin column supports separating them computationally, but
  does not decide the intended feature estimand or make distant normal lung a
  healthy-donor reference.
- The separate `nsclc.h5ad` is 208,505×2,000, with normalize/log1p/HVG/PCA
  markers and a scaled matrix; it is not a direct substitute for raw counts or
  log2(TPM+1). It has one fewer cell and no raw/layer copy.
- The normalized RDS archive is present, but it is double-gzipped RDS. No
  `Rscript` executable or `pyreadr` module is available locally. It was not
  decompressed or parsed. Consequently the intended normalization/scale,
  weighting, threshold, tumor-only versus split estimands, and patient
  crosswalk are still unresolved. No replacement feature settings were
  selected and the existing store was left unchanged.

### HCC

- The canonical AnnData keeps `patient_tumorsection`, `patient_id`,
  `patientno`, and `NormalvsTumor`. Read-only values show 58 specimen labels,
  58 distinct `patient_id` library labels, and 15 distinct `patientno` source
  patient/group labels. The reconstruction report says the 15 labels are
  preserved in `patientno`; the local labels include 14 `P*` groups and `HN1`,
  which the QC report identifies as healthy-normal cells. This supplies a
  candidate patient-level grouping field, subject to maintaining the source
  label provenance. It does not create 15 independent training rows: current
  feature rows are cohort-level aggregates.
- `data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_reconstruction_report.json`
  explicitly distinguishes the 58 library-level `patient_id` values from the
  15 labels in `patientno`; `data/processed/qc_hcc.json` records HN1 as the
  healthy-normal group.
- Existing feature lineage was previously numerically reproduced at 99/99
  values from the legacy matrix and resources. The store uses 29 numeric
  `louvain` clusters without a verified cell-population mapping. The canonical
  artifact has no `louvain` column. No cluster-to-cell mapping or independent
  marker validation was found.
- Clinical labels attach two target-pair groups and both have rank 2. There are
  zero unequal-rank comparisons. Patient-group metadata therefore does not
  resolve the label or pair-count limitation.
- `backend/app/services/dataset_metadata.py` now maps each specimen to
  `patientno` instead of presenting 58 library IDs as patient IDs. The actual
  read-only endpoint returns 58 specimens, 15 source labels, and zero missing
  metadata. The frontend now labels this count as patient/group labels.

### PDAC

- The 2.1 GB raw TAR contains 27 10x sample triplets. I read only the 27 small
  feature tables, without extracting matrix files. Each table has 36,601 rows;
  the five distinct clinical targets map uniquely to source gene IDs.
- Joining those IDs against `pdac_200k.h5ad`'s Ensembl `var_names` shows CTLA4
  retained and CD274, ERBB2, ERBB3, and PDCD1 absent. Absence from the HVG
  checkpoint is not treated as biological absence; source count values were not
  scanned.
- The current checkpoint contains 27 `sample_id` values but lacks a reviewed
  sample-to-patient/tissue/treatment manifest and verified biological cell
  annotation. No normal-pancreas reference is staged. Existing
  `feature_engineering/pdac_preprocessing.py` contains a target-preserving,
  manifest-gated, versioned path, but it was not run because its input gates
  are not met. No feature store was generated.

### HNSCC

- The local raw/processed AnnData contains sample IDs and numeric `leiden`
  clusters, not verified cell-type or fraction labels. The dataset inventory
  records 51 GSM samples from 18 HNSCC cases with matched PBL/CD45 fractions;
  the current AnnData does not preserve a verified PBL-exclusion mapping.
- All 9 current feature rows remain without `safety_score`. PBL is blood, not a
  head-and-neck tissue-normal reference. No valid tissue-normal reference or
  cell-type mapping was found locally. Safety remains unavailable and the store
  was not changed.

## Shared schema, labels, and model feasibility

`feature_engineering/feature_schema.py` defines 11 canonical features. This
common order does not establish common measurement units: expression activity
and safety depend on assay scale and population selection; ratios and Pearson
correlation are dimensionless but still depend on sample/cell composition;
pathway and embedding features use separate resources. A shared model is not
justified by the current evidence.

The read-only `python -m ml.evaluation.pilot` assembly returned 18 eligible
clinical records, 14 representative pair/scope groups, 10 complete feature
attachments, 4 incomplete attachments, and 14 unequal-rank comparisons, all
NSCLC. NSCLC has 7 label-consistent pair groups and one conflicting group; its
four-fold plan has only two held-out comparisons total. PDAC has no complete
feature attachments; HNSCC has two incomplete attachments and one conflict;
HCC has two complete pair groups but zero unequal-rank comparisons. The
mirrored pair rows are not independent observations, and no independent
external evaluation data are staged. The existing API gates continue to block
inference for all four indications.

No leakage-safe training table was emitted: the current feature/label evidence
fails readiness, and patient-level feature rows do not exist. No shared versus
indication-specific model comparison, XGBoost training, SHAP, metrics, or
predictions were attempted.

## Changes and artifacts

Task 10D.16 changes:

- `backend/app/services/dataset_metadata.py` — HCC specimen-to-source-group
  metadata now uses `patientno` and labels the field transparently.
- `frontend/src/App.tsx` and `frontend/src/services/api.ts` — display/document
  the HCC count as source patient/group labels.
- `backend/tests/test_dataset_metadata.py` — verify specimen-to-`patientno`
  grouping and ensure library-level `patient_id` values do not inflate counts.
- `backend/tests/test_feature_store_integration.py` — update NSCLC integration
  expectations to the Task 10D.15 readiness gate: provenance review blocks the
  request before ML or RAG calls.
- This report.

No AnnData, raw source, feature-store, checkpoint, model, database, Docker, or
build artifact was created or modified. `frontend/dist` already existed and
was not overwritten. No commit or push was made. Task 10D.15's uncommitted
service gates and the pre-existing untracked Task 10D.14 report were preserved.

## Validation and resource use

- Read-only backed AnnData inspection covered the NSCLC raw/feature/processed,
  HNSCC raw/Leiden, HCC legacy/canonical, and PDAC active checkpoint objects;
  matrix values were not loaded.
- PDAC TAR inspection read member headers and feature tables only; no matrix was
  extracted and no counts were scanned.
- Read-only HCC sample endpoint check: 58 specimens, 15 `patientno` labels,
  zero missing metadata.
- `python -m ml.evaluation.pilot` — assembly only; no fit and no metrics.
- `python -m pytest tests/ml tests/feature_engineering backend/tests/test_dataset_metadata.py backend/tests/test_feature_store_integration.py -q` — **140 passed, 1 skipped**, 2 warnings (single-class confusion-matrix labels; AnnData index coercion).
- `npm run test:api` — **19 passed**.
- `npm exec tsc -- --noEmit -p tsconfig.app.json` — passed.
- Backend/API checks did not invoke databases or Docker. No expensive preprocessing
  or training process ran. Peak memory was not measured.

## Remaining blockers and exact next steps

1. **NSCLC scientific decision:** specify whether features use tumor-only
   `tLung`, separate tumor/normal summaries, or another estimand; approve an
   expression representation and threshold; define specimen/patient weighting
   and the role of distant normal; obtain and verify complete sample-to-patient
   provenance. Then create a separately versioned feature artifact only after
   those choices pass review.
2. **HCC provenance/annotation:** document the `patientno` to source-accession
   mapping; validate cell populations using an annotation or marker-based
   evidence; retain `patientno` as the candidate patient split key. Separately
   curate enough distinct, nonconflicting target-pair labels to create actual
   rank contrasts.
3. **PDAC inputs:** prepare and independently review the required per-sample
   accession, patient, tissue-origin, treatment-status, and metadata-source
   manifest; validate biological cell annotations and a legitimate
   normal-pancreas reference. Only then run the existing versioned target-
   preserving preprocessing path.
4. **HNSCC inputs:** acquire or verify cell-population and sample-fraction/PBL
   annotation and an appropriate tissue-normal source. Do not substitute PBL
   for normal head-and-neck tissue or infer biology from `leiden` numbers.
5. **Shared labels/evaluation:** define an endpoint separating development
   phase from discontinuation/outcome; resolve or exclude conflicting labels
   under a documented policy; obtain independent validation evidence and
   prespecify group keys and fold counts.
6. Re-run the readiness audit. Keep the all-indication serving gate active.
   Training requires a documented `READY` result and explicit authorization;
   current counts do not support either shared or four separate XGBoost models.
