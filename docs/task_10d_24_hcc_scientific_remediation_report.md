# Task 10D.24 — HCC Scientific Remediation and Feature Readiness Assessment

**Assessment date:** 2026-12-05  
**Scope:** HCC (GSE156625) source, provenance, annotation, expression, candidate features, clinical labels, and training readiness.  
**Decision:** **BLOCKED for training.** A separate versioned HCC feature-candidate package was generated and validated, but it remains **REVIEW_REQUIRED** because selected biological populations do not meet the per-patient coverage rule for every pair and the available clinical labels provide no unequal-rank comparison. This report does not authorize training.

## Executive decision

The evidence supports a reproducible, tumor-tissue-separated candidate feature package using raw counts, the study’s sample-level patientno grouping, the study’s tumor/adjacent-normal flag, and author-provided cluster annotations mapped through the primary article. It does **not** support treating all clusters as malignant cells or treating 58 library/specimen records as 58 independent patients.

The generated versioned package contains nine candidate pair rows with all 11 schema values finite, plus patient-level and provenance files. Ten patient-pair expression exclusions are explicitly recorded because selected source-defined populations had fewer than three cells for those patient-pair combinations; values were not imputed. Consequently, feature readiness remains REVIEW_REQUIRED. The current eligible HCC clinical records yield two distinct program/pair groups, both stage_rank 2. There are no unequal-rank pairwise comparisons, so HCC is **BLOCKED for training and evaluation** regardless of numeric feature completeness.

No model was trained, no predictions or model-performance measures were produced, and clinical labels were not attached to the feature store.

## Readiness decisions

| Gate | Status | Evidence and reason |
|---|---|---|
| Source input and reproducibility | REVIEW_REQUIRED | GEO provides raw 10x data and processed log-normalized data; local raw-count reconstruction is hash-identified and cell aligned to the legacy annotated object. |
| Sample/patient provenance | REVIEW_REQUIRED | 58 section/library identifiers map to 15 source patientno groups: 14 HCC patients and one separate healthy donor. patientno is the defensible grouping field in local source metadata; patient_id is unique per section and must not be used as a patient split key. |
| Tissue separation | REVIEW_REQUIRED | Source NormalvsTumor distinguishes tumor sectors (T), matched adjacent normal (N), and separate healthy donor HN1. V2 uses tumor for expression and matched adjacent normal only for the safety candidate; HN1 is not pooled. T is a tissue label, not proof that every cell is malignant. |
| Biological annotation | REVIEW_REQUIRED | Original study supplies 29 Louvain lineages and a source-supported cluster map. These are broad lineages, not proof of malignant identity or antigen accessibility. |
| Feature package | REVIEW_REQUIRED | Nine rows have all 11 finite values. Ten patient-pair exclusions are listed rather than imputed; pair coverage varies (one pair has 7/14 patient expression groups; three affected rows have 13/14). |
| Clinical label comparisons | BLOCKED | Two eligible distinct HCC pair groups, both rank 2; no unequal-rank contrast exists. |
| Training and independent evaluation | BLOCKED | No eligible HCC pairwise training contrast and no independent external HCC feature/label evaluation set is staged. |

**Overall HCC status: BLOCKED for training.** The candidate feature package status is REVIEW_REQUIRED, not FEATURE_READY or training-ready.

## Evidence reviewed

### Repository and prior decisions

Reviewed the four-dataset readiness gate and prior HCC resolution, including:

- docs/task_10d_14_four_dataset_training_readiness_gate.md
- docs/task_10d_17_nsclc_hcc_scientific_resolution.md
- docs/feature_store_integrity.md
- docs/dataset_inventory.md
- docs/target_universe/clinical_four_indication_draft_v3.csv
- Existing HCC source objects, raw-count reconstruction report, canonical preprocessing checkpoint, legacy HCC feature store, pathway and embedding sources, and the new v2 pipeline/artifacts.

### Public primary sources

- [NCBI GEO GSE156625](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE156625) describes the deposited source data, sample records, raw count files, and processed expression data.
- [Sharma et al., Cell 2020, DOI 10.1016/j.cell.2020.08.040](https://doi.org/10.1016/j.cell.2020.08.040) reports single-cell profiling of 57 sectors from 14 HCC patients and one healthy donor, and defines the 29 Louvain lineage annotations.
- [GSM4735139](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM4735139) is an example GEO sample record for adjacent normal tissue. Local specimen labels and metadata were checked directly rather than generalized from this example.

The primary article’s cluster map used by the package is:

| Broad source-defined lineage | Louvain IDs |
|---|---|
| Fibroblast | 13 |
| Bi-potent progenitor | 24 |
| B | 18 |
| Mast | 28 |
| Treg | 12 |
| CD8 cytotoxic T | 3, 4 |
| CD4 T-helper | 0, 5, 23 |
| Myeloid | 8, 10, 19 |
| NK/NKT | 1, 9, 15, 22 |
| Endothelial | 2, 6, 17, 26, 27 |
| Hepatocyte | 7, 11, 14, 16, 20, 21, 25 |

These are source-derived broad lineage annotations, not identities inferred from cluster numbers alone.

## Source data, provenance, and independent groups

The local objects contain 73,589 cells. The sample/specimen field patient_tumorsection has 58 unique values, and patient_id also has 58 unique values. The source patientno field contains 15 grouping labels: P1–P11, P13–P15 (14 HCC patients), and HN1 (one separate healthy donor). The 58 section-level records therefore do not represent 58 independent patients.

The tissue counts in audited metadata are:

- 43 tumor sectors; 57,254 cells marked NormalvsTumor=T.
- 14 matched adjacent-normal samples; 15,947 cells marked NormalvsTumor=N among the 14 HCC patient groups.
- A separate HN1 healthy sample contributes 388 cells also marked N; it is excluded from matched-normal safety calculation.
- Each of the 14 HCC patient groups has tumor and matched adjacent-normal tissue. HN1 has normal tissue only.

Local cell IDs are unique. Raw reconstruction cell ordering was validated against the legacy annotated source before using its source louvain values. The raw-count reconstruction has dimensions 73,589 × 33,694 and SHA-256 f3c34033738ff94b967323dfa41d00a3cf63d076c6a81265a65902dcbfc38e50. Its reconstruction record is data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_reconstruction_report.json. The author-supplied annotated log-expression input is data/processed/hcc_logcounts.h5ad.

The canonical preprocessing checkpoint data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad records per-cell total normalization to 10,000, natural log1p, HVG selection, scaling, and PCA. That 2,000-HVG representation retains only ERBB3 and VEGFA among the 12 legacy candidate-store targets and none of the six unique clinical target genes. V2 instead uses all-gene raw counts and explicitly applies per-cell total normalization to 10,000 followed by natural log1p; required measured targets are preserved without relying on HVG inclusion.

The full raw reconstruction contains one symbol match each for all 13 audited candidate/clinical target symbols. The union includes 12 legacy candidate-store symbols plus IL2. The six distinct genes in eligible HCC clinical labels (CD274, CTLA4, PDCD1, TIGIT, TNFRSF9, IL2) occur once in raw counts; zero of six are retained in the canonical 2,000-HVG checkpoint. Presence establishes measurable source expression, not that labels are learnable.

Patient-level splitting, if later justified, must use patientno and keep HN1 outside HCC case folds. patient_id, cell barcode, and section/sample identifiers are not independent patient groups. Fourteen HCC patients are available for within-cohort grouping, but this does not create valid target-pair labels or an external test cohort. No treatment-status field was found in the inspected local cell-level metadata; treatment-naïve status must not be assumed.

## Feature generation and validation

### Generated versioned package

The versioned package is under the ignored data-output path data/processed/hcc_v2/. It does not overwrite the raw source, legacy feature store, or canonical checkpoint.

| Artifact | Purpose |
|---|---|
| feature_store.json | Nine HCC target-pair feature candidates; 11-feature schema; no clinical labels |
| patient_level_feature_values.csv | Patient-level tumor-expression feature values |
| patient_safety_values.csv | Matched adjacent-normal safety candidate values for 14 patients × 9 pairs |
| patient_exclusions.csv | Ten patient-pair records excluded for insufficient selected-population cells |
| sample_patient_crosswalk.csv | 58 sample/section records with source patient and tissue fields |
| cluster_lineage_map.csv | 29 source cluster-to-lineage mappings |
| target_gene_coverage.csv | Raw/canonical target-symbol coverage audit |
| preprocessing_config.json | Input choices, masks, normalization, aggregation, and thresholds |
| missingness.csv | Aggregate feature missingness record |
| artifact_manifest.json | Input/output hashes, sizes, counts, generator and readiness reasons |

Generator and tests: feature_engineering/hcc_v2_pipeline.py and tests/feature_engineering/test_hcc_v2_pipeline.py.

### Feature definitions and interpretation limits

The generator retains the project’s existing 11-feature schema and feature-builder formulas, then makes the population and grouping rules explicit:

1. Tumor expression mask is NormalvsTumor == T; HN1 is not used.
2. For each target, the source-defined broad lineage clusters selected by established feature logic are selected using tumor cells only. The two target populations are unioned within each patient for pair-level feature calculations.
3. Counts are normalized per cell to total 10,000 and natural-log transformed. Aggregation is performed at patient level, then patient feature values are arithmetically averaged; there is no patient imputation.
4. Safety candidate uses each HCC patient’s matched adjacent-normal cells (NormalvsTumor == N, same patientno). HN1 is excluded. The same normalized expression units are used for tumor and adjacent-normal calculations.
5. The package retains selected lineage names and IDs in feature provenance. A minimum selected-population cell threshold is enforced at patient-pair level; failures are explicit exclusions, not zero values.

safety_score remains a project-defined expression contrast candidate, not a validated clinical toxicity endpoint. Target activity, double-positive fraction and other computational features do not establish therapeutic efficacy, antigen accessibility, or clinical response. Study annotations do not prove each selected broad lineage is appropriate for a given target or that every tumor-labeled cell is malignant.

### Coverage and integrity

- Nine pair rows have exactly the canonical 11 feature names and all values finite.
- 116 patient-pair feature rows and 126 matched-normal safety records.
- Ten patient-pair population coverage exclusions; no imputation.
- Four candidate pair rows have reduced patient coverage: ERBB2–ERBB3 has 7/14 tumor-expression groups; three other affected pair rows have 13/14. The other five rows have full 14/14 tumor-expression group coverage.
- All 14 HCC patients have matched-normal safety records for all nine pair candidates.
- 58 sample crosswalk rows, 15 source group labels, and 29 cluster-lineage entries.
- Thirteen target symbols have exactly one raw matrix mapping. All six clinical target symbols occur in raw counts; zero of six are retained in the canonical 2,000-HVG checkpoint.
- Recorded output hashes were rechecked against the manifest. The manifest hashes inputs and outputs; it does not self-hash.

Key input hashes from artifact_manifest.json:

| Input | SHA-256 |
|---|---|
| Raw-count reconstruction | f3c34033738ff94b967323dfa41d00a3cf63d076c6a81265a65902dcbfc38e50 |
| Annotated log-expression object | 45e3b0e85d8c77e77344a50678b8c373c24be271dd1fb0854daaecb9212b7062 |
| Legacy HCC feature candidates | 01c1c7659d9add9a36e40f3970a84b13747706b96632e634e19324e297e77878 |
| Gene embedding | 3441d642d4b153e4366dac02d930b3d941b3002d5484a8b3b1b85974d4feeb61 |
| KEGG GMT | 423c3b6798e7b7d3171ca29e591b7b6f2c7f147a3552b7c2912d639f19bbaab4 |
| Clinical source table | e4947426fcd9304fae983426868d903a9bf466b7f77bb3402e923a83cbf16228 |

The package provenance records matrix, normalization, selectors, selected source clusters/lineages, patient groups, cell counts, pathway/embedding sources, and patient coverage. Exact per-pair values appear in data/processed/hcc_v2/feature_store.json and the manifest.

## Clinical endpoint and label feasibility

Eligible HCC label rows in docs/target_universe/clinical_four_indication_draft_v3.csv are:

| Program | Target pair | Study/setting | Eligible rank | Source status |
|---|---|---|---:|---|
| KN046 | CD274–CTLA4 | NCT04542837, advanced first-line HCC with lenvatinib | 2 | Published Phase 2 |
| Cadonilimab | PDCD1–CTLA4 | COMPASSION-08, HCC Phase 1b/2 | 2 | Published Phase 1b/2 |

Primary clinical evidence includes [the KN046 HCC Phase 2 report](https://pubmed.ncbi.nlm.nih.gov/39920148/) and [the COMPASSION-08 HCC trial report](https://pubmed.ncbi.nlm.nih.gov/37942328/).

These records support a development-phase description for two distinct programs; they do not define a common efficacy endpoint or a difference in efficacy. Program identity is preserved. They must not be collapsed because both pairs share CTLA4, and rank must not be inferred from drug approval outside HCC or another indication. Both ranks equal 2, so there are zero eligible unequal-rank comparisons. Other HCC records in the draft table are ineligible due to source or phase uncertainty; they cannot be promoted without source adjudication.

The current ordinal label is development stage only, not clinical efficacy. It produces no training contrast for HCC. A common efficacy outcome would require pre-specified comparable trial endpoints, populations, treatment lines, combination regimens, and follow-up; those are not supplied consistently by current label records.

## Changes made

Task-scoped files added:

- feature_engineering/hcc_v2_pipeline.py — versioned, non-destructive HCC feature-candidate generation.
- tests/feature_engineering/test_hcc_v2_pipeline.py — focused checks for mapping, provenance, sample/patient identity, tissue separation, normalization, missingness/exclusions, output integrity, and reproducibility.
- data/processed/hcc_v2/ — versioned candidate feature artifacts described above. This is ignored by the existing repository data policy, but the artifacts are present locally.

No existing HCC input, feature store, canonical checkpoint, clinical label table, other indication artifacts, database, or model artifact was overwritten. Existing working-tree changes from earlier tasks were preserved. No commit or push was made.

## Validation performed

- python -m pytest -q tests/feature_engineering/test_hcc_v2_pipeline.py tests/feature_engineering/test_integrity_provenance.py tests/ml/test_evaluation.py backend/tests/test_feature_store_integration.py — **52 passed, 1 warning**. The warning is scikit-learn’s single-class confusion-matrix test-fixture warning; the test passed.
- python -m compileall -q feature_engineering/hcc_v2_pipeline.py tests/feature_engineering/test_hcc_v2_pipeline.py — completed successfully.
- Custom artifact integrity validation — passed: output/input hashes; schema/order and finite values; 58 specimen crosswalk rows; 15 source group labels; 14 HCC patient groups; 29 source lineages; 13 unique target mappings; 126 safety records; 10 exclusions; and two eligible HCC label groups with equal rank.
- git diff --check — passed. Git emitted line-ending notices for pre-existing modified files backend/app/services/ml_service.py, ml/service/app.py, and tests/ml/test_ml_api_validation.py; no whitespace errors were reported.
- The first generation attempt stopped at an insufficient-population case (ERBB2–ERBB3/P4). The generator was adjusted to record patient-pair exclusions and continue without imputation; final generation and validations succeeded.
- An initial ad hoc artifact-check snippet had an erroneous placeholder assertion and exited nonzero; the corrected final validator passed. These were validation-script errors, not data or pipeline failures.
- No frontend checks were applicable because no frontend code changed.

## Blockers and exact next steps

1. Scientific review of selected populations and feature meaning: decide whether target-specific source-defined lineages and the current safety contrast represent the intended pair biology. Confirm broad lineage expression is an acceptable candidate estimand; do not call it malignant-cell expression.
2. Resolve variable patient coverage: pre-specify a scientifically justified acceptable patient coverage rule for pair-level features. Do not change exclusions or impute without that decision.
3. Clinical endpoint policy: determine whether development phase is an acceptable label. If the intended target is efficacy, assemble comparable evidence under a pre-specified endpoint while retaining program identity. Current eligible rows yield no HCC pairwise contrast.
4. Independent evaluation plan: identify an independent HCC cohort with compatible assay, tissue definitions, target coverage, and outcome records, or document why only exploratory development is possible. Fourteen patient groups in this one cohort are not an external test set.
5. After these decisions, reassess readiness and only then construct a leakage-safe training table. Model training is a later, separately approved task.

Until these items are resolved, keep HCC **BLOCKED for training** and the v2 candidate feature package **REVIEW_REQUIRED**. The versioned package is a scientific review artifact, not evidence of predictive utility.

