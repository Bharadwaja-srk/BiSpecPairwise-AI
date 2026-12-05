# Task 10D.14 — Four-Dataset Training Readiness and Validation Gate

**Audit date:** 2026-12-04  
**Scope:** read-only review of the four indication pipelines, existing feature
stores and clinical labels, independent groups, and pairwise evaluation.  
**Decision:** **NO INDICATION IS READY for exploratory or submission-grade
XGBoost fitting.** NSCLC is the best first *remediation candidate*, not an
approved training candidate.

## Executive decision

The training gate fails for four different reasons:

- **NSCLC — REVIEW_REQUIRED:** all 9 store rows are numerically complete, but
  the source is raw UMI counts while the manifest says log-normalized input;
  selected expression features pool tumor and distant-normal cells; the
  legacy provenance does not record scale or safety selectors; and current
  clinical labels contain one conflicting pair. The current assembly yields
  only 7 label-consistent target-pair groups and 14 unequal-rank comparisons.
- **PDAC — BLOCKED:** no genuine indication-specific feature store exists.
  The active 2,000-HVG checkpoint omits four of the five clinical target
  symbols. The full-gene source archive exists, but no reviewed sample/tissue/
  treatment manifest or target-preserving expression artifact is available;
  annotation and a normal-pancreas reference are also absent.
- **HNSCC — BLOCKED:** every existing store row lacks `safety_score`. The
  selected `leiden` values are cluster IDs without a verified biological
  mapping, and no verified sample-fraction/PBL exclusion was applied. The
  current clinical assembly has a conflicting pair and no complete feature
  attachments.
- **HCC — REVIEW_REQUIRED:** all 9 store rows are finite and 2 eligible pairs
  attach, but both labels are rank 2, so there are no unequal-rank
  comparisons. The feature store uses legacy numeric `louvain` clusters whose
  biological meaning is not verified. Local `patient_id` values are unique
  per specimen and cannot serve as patient-level leakage groups.

No indication has enough verified feature provenance, label consistency,
independent groups, and testable contrasts to justify fitting. The XGBoost
artifact `models/xgb_pairwise_v1.pkl` is absent. No model or performance metric
was generated in this audit.

### Status meanings

- **READY:** evidence supports fitting and a leakage-aware evaluation under
  the stated use case.
- **BLOCKED:** a required feature source or required feature is unavailable.
- **REVIEW_REQUIRED:** data exist, but scientific, label, provenance, or
  evaluation questions prevent a responsible training decision.

The indication rows below report the gate status; individual input subsystems
can have different statuses.

## Dataset-by-dataset readiness

| Indication | Clinical label rows / representative pairs | Feature store and completeness | Current complete attachments | Usable unique pair groups / unequal-rank contrasts | Gate |
|---|---:|---|---:|---:|---|
| NSCLC — GSE131907 | 10 / 8 | Store has 9/9 complete rows; canonical 11 features | 8, including one conflicting label group | 7 label-consistent groups / 14 contrasts (28 mirrored training rows by construction) | **REVIEW_REQUIRED** |
| PDAC — GSE205013 | 2 / 2 | No store; all 11 features unavailable for both pairs | 0 | 0 attached; one possible label contrast cannot be formed without features | **BLOCKED** |
| HNSCC — GSE164690 | 4 / 2 | Store has 9 rows, all missing `safety_score` | 0 | 0; conflicting PDCD1–CTLA4 ranks are excluded and EGFR–LGR5 programs have equal rank | **BLOCKED** |
| HCC — GSE156625 | 2 / 2 | Store has 9/9 complete rows; canonical 11 features | 2 | 2 groups / 0 unequal-rank contrasts (both rank 2) | **REVIEW_REQUIRED** |

Counts are from the current read-only run of `python -m
ml.evaluation.pilot` and direct inspection of the v3 label file and feature
stores. That command performs assembly and fold-plan checks only; its result
states `model_fitted: false` and `metrics_calculated: false`.

## Current feature schema

`feature_engineering/feature_schema.py::FEATURE_ORDER` defines exactly 11
features in this order:

1. `target_activity_1`
2. `target_activity_2`
3. `single_ratio_max`
4. `single_ratio_min`
5. `double_positive`
6. `safety_score`
7. `pathway_similarity`
8. `pathway_shared_count`
9. `gene_embedding_similarity`
10. `gene_embedding_distance`
11. `pearson_correlation`

`ml/data/pairwise.py::build_pairwise_df` requires this exact order. Training
validation rejects missing, nonnumeric, and non-finite values; it does not
impute them. Pathway zero values are only scientifically interpretable when a
pathway source was actually loaded, as documented by the feature schema and
store provenance.

## Actual preprocessing and expression inputs

| Indication | Local source and observed dimensions | Processing evidence | Input actually recorded/used by feature store | Readiness consequence |
|---|---|---|---|---|
| NSCLC | `data/processed/nsclc_raw.h5ad`: 208,506 × 29,634, int32 UMI counts; `data/processed/nsclc_feat.h5ad`: 88,144 × 29,634, int32, 22 `tLung`/`nLung` samples; `data/processed/nsclc.h5ad`: 208,505 × 2,000, float64 | `feature_engineering/preprocessing/pipeline.py` applies total-count normalization (`target_sum=1e4`), `log1p`, 2,000 HVGs, then scaling (`max_value=10`) for PCA. The resulting `nsclc.h5ad` has no raw/layer copy in the inspected file and is not the store's recorded input. | `data/precomputed_features_nsclc.json` identifies `data/processed/nsclc_feat.h5ad`; that object's `uns` identifies X as raw UMI counts. The builder reads `adata.X`. | **REVIEW_REQUIRED:** current store scale conflicts with `docs/feature_manifest.md`'s log-normalized description. Per-row selected expression features combine `tLung` and `nLung`; patient weighting and source selectors are not recorded. See Task 10D.13 report. |
| PDAC | Raw archive `data/raw/GSE205013_RAW.tar`: 27 10x sample triplets; `data/processed/experiments/pdac_200k.h5ad`: 200,000 × 2,000, 27 `sample_id`s; preserved full-cell HVG checkpoint: 282,767 × 2,000 | Active checkpoint markers show QC, filtering, normalization, and HVG; no PCA or clustering marker. `feature_engineering/pdac_preprocessing.py` contains an opt-in target-preserving path that selects samples from a complete manifest, normalizes and `log1p`s, computes HVGs without subsetting, then keeps HVGs plus required target genes. It has not been run. | No `data/precomputed_features_pdac.json` exists. No full-gene target-preserving processed AnnData exists. | **BLOCKED:** active HVG matrix retains only CTLA4 among the five distinct clinical-pair target symbols (CD274, CTLA4, ERBB2, ERBB3, PDCD1). The archive's feature tables map audited symbols, but expression values have not been built into a verified indication-specific feature source. |
| HNSCC | `data/processed/hnscc_raw.h5ad`: 151,680 × 33,545, 51 samples; `data/processed/hnscc_leiden.h5ad`: 143,441 × 33,545, float32, 51 sample IDs and 27 Leiden clusters; `data/processed/hnscc.h5ad`: 143,441 × 2,000 | `hnscc_leiden.h5ad` records a QC-filtered cell-map join in `uns['bspai_leiden_join']`; it has only `sample` and `leiden` obs columns and no verified cell-type or fraction labels. Its `uns` does not establish the expression normalization scale. Float32 dtype alone does not establish scale. | `data/precomputed_features_hnscc.json` uses `data/processed/hnscc_leiden.h5ad`, `leiden` as populations, and `normal_split: unavailable`. Every store row is missing `safety_score`. | **BLOCKED:** safety cannot be supplied by peripheral blood lymphocyte (PBL) samples; no verified tissue-normal reference or safe PBL exclusion is recorded. Cluster IDs are not validated cell types. |
| HCC | `data/processed/hcc_logcounts.h5ad`: 73,589 × 19,852; 58 `patient_tumorsection` specimens and `NormalvsTumor` labels; canonical artifact `data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad`: 73,589 × 2,000 | Canonical-run metadata records raw UMI reconstruction, min-gene/mitochondrial QC, total-count normalization to 10,000, `log1p`, 2,000 HVGs, scaling (max 10), and PCA. | The existing store uses legacy `data/processed/hcc_logcounts.h5ad`, not the canonical artifact. Its metadata says X came from the author's raw slot on a nonnegative log scale; rows use numeric `louvain` populations. `docs/feature_store_integrity.md` records a read-only 99/99 numeric reproduction using that legacy source and KEGG/Gene2Vec inputs. | **REVIEW_REQUIRED:** complete numbers do not validate the biological meaning of cluster labels. Current clinical pairs have equal ranks and provide no pairwise learning signal. The canonical artifact is not a feature-store replacement. |

For HNSCC, `docs/dataset_inventory.md` identifies 51 GSM/sample records from
18 HNSCC cases with matched PBL and CD45 fractions. The feature-store
provenance does not document a validated fraction filter. The sample field is
not a cell-type label, and excluding PBL cannot be inferred from a cluster
number.

For NSCLC, the cohort source describes 58 specimens across 44 patients, but
local `nsclc_feat.h5ad` has sample aliases and no patient ID. Its 22 included
specimens are therefore not 22 verified independent patients. For HCC, the
local legacy file has 58 unique specimen IDs and 58 unique numeric `patient_id`
values; that numeric field is one-to-one with specimen in this file and is not
a defensible patient grouping key. The `patient_tumorsection` aliases indicate
repeated sections, but a verified specimen-to-person crosswalk is needed
before using those as split groups. For PDAC, 27 sample IDs are available but
no reviewed patient/tissue/treatment manifest is staged. Sample counts must
not be treated as independent patient counts for any of these pipelines.

## Feature-store provenance and completeness

| Indication | Store rows | Finite 11-feature rows | Specific missing/quality issue | Provenance assessment |
|---|---:|---:|---|---|
| NSCLC | 9 | 9 | None numerically; source scale and tumor/normal mixing unresolved | Legacy v1.0 records matrix, selected populations, threshold, embedding and pathway paths, but not hashes, expression scale/layer, patient weighting, per-origin cell counts or exact safety selectors. |
| PDAC | 0 | 0 | Genuine store absent | The opt-in pipeline enforces a manifest and target-preserving output, but no validated manifest/output exists. No values are filled or inferred in this audit. |
| HNSCC | 9 | 0 | All 9 omit `safety_score`; other columns can be finite | Store rows record selected cluster IDs but no verified cell mapping, PBL filter, tissue-normal source, or expression scale. Current store status remains incomplete. |
| HCC | 9 | 9 | Numeric completeness only; cluster semantics unresolved | Legacy matrix and resources reproduce numbers, but `louvain` clusters have no verified cell-type map. Current canonical preprocessing is a distinct artifact. |

All three JSON stores declare the same canonical feature order and 9 pair rows.
PDAC's store file is absent. Numerical completeness is a shape/value check,
not proof that a feature measures the intended biology. In particular,
loaded KEGG overlap and Gene2Vec distance are computational features, not
clinical efficacy evidence. The two pathway columns must not be accepted as
observed zeros if their source was unavailable.

Exact sources and code paths:

- Schema and vector construction: `feature_engineering/feature_schema.py`,
  `feature_engineering/feature_builder.py`.
- Store-generation behavior: `feature_engineering/build_feature_store.py`
  reads `adata.X`, selects top-expression populations from the configured
  obs column, and calls the feature builder. Normal/tumor masks are separate
  for safety only when explicit valid selectors are supplied.
- Per-feature methods: `feature_engineering/biological_features/target_activity.py`,
  `double_positive.py`, `safety.py`, `correlation.py`, `pathway.py`, and
  `gene_embedding.py`.
- Store files: `data/precomputed_features_nsclc.json`,
  `data/precomputed_features_hnscc.json`,
  `data/precomputed_features_hcc.json`; the expected
  `data/precomputed_features_pdac.json` is absent.
- Existing detailed integrity evidence: `docs/feature_store_integrity.md`,
  `docs/pdac_readiness.md`, and
  `docs/nsclc_task_10d_13_expression_methodology_audit.md`.

## Clinical labels and target-pair comparison quality

`docs/target_universe/clinical_four_indication_draft_v3.csv` contains 28
records, 18 marked `eligible_training=yes`. In-scope eligible record counts
are 10 NSCLC, 2 PDAC, 4 HNSCC, and 2 HCC. `ml/evaluation/pilot.py::assemble`
groups by canonical target pair **and** indication scope, retains same-rank
program records in one pair group, and marks different ranks for the same
pair/scope as a conflict. Conflicting groups are retained for review and
excluded from pairwise comparisons. Clinical evidence records have mixed
`verification_status` values; inclusion as eligible does not itself mean every
source has been independently reverified in this audit.

| Indication | Label reconciliation | Current feature-backed comparisons | Interpretation |
|---|---|---:|---|
| NSCLC | 10 source records → 8 pair/scope groups. `PDCD1–TIGIT` has two rank-1 trials and remains one pair group. `PDCD1–CTLA4` has rank 4 (discontinued Phase 3 volrustomig) and rank 2 (completed Phase 1/2 cadonilimab + anlotinib); both source records are preserved and the pair is excluded as conflicting. | 14 unique unequal-rank candidate-pair comparisons among 7 label-consistent groups; pairwise expansion mirrors them to 28 rows, 14 labels in each direction by construction. | Only seven independent target-pair groups for the current label target. The ordinal rank mixes development status/phase and discontinued outcomes and clinical programs span different subgroups/lines. It is not a uniform efficacy outcome. |
| PDAC | Two eligible records, two distinct pairs: ERBB2–ERBB3 rank 0 and CD274–CTLA4 rank 1. | 0: no feature attachments. One label-only unequal-rank contrast is possible, but cannot be used for fitting. | Different programs and molecular subgroups do not become a validated biological comparison just because ranks differ. |
| HNSCC | Four source records → two pair groups. EGFR–LGR5 has two rank-1 programs. PDCD1–CTLA4 has rank 1 vs rank 2 in different HNSCC settings and is flagged conflicting. | 0: both consistent group attachments lack `safety_score`; conflicting group excluded. | No feature-backed comparisons. Do not select a preferred rank for the same target pair without a pre-specified label policy. |
| HCC | Two eligible records, two distinct pairs; both rank 2. | 0: equal ranks. | No ordering signal to train on, even though both pairs have complete feature vectors. |

The current pairwise builder does not compare rows across indications. It
excludes equal ranks and duplicate pair identity, and emits both orientations
of each eligible contrast. Mirrored rows are mathematically dependent and do
not double the independent sample size. Multiple comparisons also reuse the
same target-pair groups, so 14 contrasts are not 14 independent observations.

## Current assembly and evaluation feasibility

The current `python -m ml.evaluation.pilot` completed with exit code 0 and
reported assembly only:

| Assembly result | Current result |
|---|---:|
| Eligible clinical records | 18 |
| Representative pair/scope groups | 14 |
| Complete feature attachments | 10 |
| Incomplete attachments | 4 (2 PDAC store missing, 2 HNSCC missing safety) |
| Conflicting label groups | 2 (one NSCLC, one HNSCC) |
| Current unequal-rank feature-backed comparisons | 14, all NSCLC |
| Current model fitting / metric calculation | Not performed |
| NSCLC 4-fold pair grouping | 7 label-consistent groups; split planner emits 4 folds, but only 2 held-out comparisons total; two folds have zero held-out comparisons |
| HCC 4-fold plan | Not estimable; only 2 attached pair groups, and they have equal rank |
| HNSCC and PDAC | Not estimable; no complete attachments |

The current source output conflicts with counts retained in
`docs/pilot_readiness.md` and `docs/pilot_v3_reconciliation.md`, which state
20 current comparisons and 8 NSCLC groups. The present code and v3 labels
produce 14 comparisons and 7 usable NSCLC groups after excluding the
conflicting PDCD1–CTLA4 pair. Treat those saved counts as stale until their
source is reconciled. The historical metrics in `docs/pilot_v3_lopo.json`
(pairwise XGB concordance 0.823; pointwise 0.813) are unreproduced and not
current results. `docs/pilot_v3_reconciliation.md` documents historical
imputation of missing features and mixed feature-space training; those scores
must not be represented as valid current model performance.

## Pairwise training, splitting, leakage, and evaluation

### Training contract

- `ml/training/train_pairwise.py::train_pairwise_df` accepts a DataFrame with
  canonical 11 feature columns, `stage_rank`, pair IDs or `target1`/`target2`,
  and one indication scope. It rejects multi-indication fitting.
- `ml/data/pairwise.py::build_pairwise_df` checks exact feature order;
  `build_pairwise` rejects duplicate pair groups, missing/non-finite
  features, and non-integer/non-finite ranks. It generates `Xi-Xj`
  difference vectors only for distinct pairs within the same indication and
  unequal ranks, then appends the mirrored orientation.
- `ml/training/train_xgboost.py::DEFAULT_PARAMS` uses learning rate 0.1,
  100 estimators, max depth 10, subsample 0.9, column subsample 0.9, and
  lambda 1.0. These defaults are much more complex than the available seven
  usable NSCLC pair groups can support without severe overfitting risk.
- Training serialization writes the bundle to `MODEL_PATH`, defaulting to
  `models/xgb_pairwise_v1.pkl` (`ml/config.py`). That artifact is absent.

### Leakage controls and gaps

- `ml/data/pairwise.py::group_split` requires canonical pair groups and
  refuses more folds than groups. `ml/evaluation/pilot.py::grouped_evaluation_folds`
  holds out candidate target-pair groups; its training/test split is
  indication-specific and compares pair groups only after splitting.
- This prevents a candidate pair from appearing on both sides of a
  pair-grouped fold. It does **not** establish external cohort generalization:
  every feature row for an indication is calculated from the same source
  cohort, and the split is over target pairs, not patients or specimens.
- `patient_id`, specimen, and clinical-program/trial identifiers are not the
  fold groups. Local NSCLC and PDAC processing lacks a verified patient
  crosswalk; HCC's numeric `patient_id` is one-to-one with specimens; HNSCC
  rows are aggregated across samples. Patient/sample/program leakage therefore
  cannot be ruled out by the current target-pair grouping alone.
- Program IDs/source URLs are retained as metadata by current assembly, but
  different programs for one pair are collapsed when ranks match and excluded
  when ranks conflict. Different target pairs can still share contextual
  factors (drug format, sponsor, line of treatment, molecular subgroup,
  combination therapy) that the current pair grouping does not model.
- `ml/evaluation/cross_validation.py::cross_validate` requires explicit
  groups and uses `GroupKFold`, but that generic helper cannot create
  independent groups that are missing from the input. Current fold-plan
  feasibility is not evidence of reliable performance. NSCLC has only two
  held-out contrasts across the planned four folds; HCC has no rank contrast.

No independent feature/label dataset is staged for a locked external test.
The four indication datasets do not provide independent evaluation for a
pooled model: target-pair clinical labels are indication-specific, and the
current feature spaces use different assays, sample selection, normalization,
annotations, and reference availability. Cross-indication validation would
not fix those differences.

## Final gate and first candidate

| Indication | Feature readiness | Label/comparison readiness | Independent validation readiness | Overall gate |
|---|---|---|---|---|
| NSCLC | REVIEW_REQUIRED | REVIEW_REQUIRED | BLOCKED | **REVIEW_REQUIRED — not authorized** |
| PDAC | BLOCKED | REVIEW_REQUIRED | BLOCKED | **BLOCKED** |
| HNSCC | BLOCKED | REVIEW_REQUIRED | BLOCKED | **BLOCKED** |
| HCC | REVIEW_REQUIRED | BLOCKED (zero unequal-rank contrasts) | BLOCKED | **REVIEW_REQUIRED — not authorized** |

**Recommended first training candidate: none qualifies.** NSCLC is the most
useful first remediation candidate because it is the only indication with
current feature-backed unequal-rank comparisons, but the evidence does not
support exploratory fitting yet. HCC has finite features but no contrast;
the remaining indications are blocked by feature availability/completeness.

## Minimum remediation gate before any model fitting

1. **NSCLC expression decision:** approve the expression scale, cell-population
   selector, tumor/normal handling, positivity threshold, and specimen/patient
   weighting. Reconcile the declared manifest with the actual raw-UMI source.
   Verify complete sample-to-patient metadata rather than inferring from
   sample-name suffixes. Record all selectors, counts, matrix/layer, source
   hashes, and resource versions in new provenance.
2. **Clinical label target:** define whether rank represents phase attained,
   approval, treatment/program outcome, or another endpoint. Resolve or
   explicitly exclude conflicting pairs without selecting best/worst stage by
   convenience. Curate indication/subgroup/line, drug/program ID, outcome,
   date, source evidence, and verification grade consistently. Do not count
   repeated same-pair programs as independent target-pair groups.
3. **HNSCC feature gate:** obtain a scientifically acceptable normal-tissue
   reference if safety is required; never substitute PBL. Validate cell
   annotation and fraction metadata, document PBL exclusions, and preserve
   safety as missing until valid evidence exists.
4. **PDAC feature gate:** complete and review a sample manifest with patient,
   GEO accession, tissue origin, and treatment status; choose an authorized
   sample scope; generate a new target-preserving full-gene expression
   artifact only after approval; validate annotation and reference data; then
   produce a genuine feature store with full provenance. Do not use the
   current 2,000-HVG checkpoint as if omitted targets were zero or absent
   biologically.
5. **HCC feature/label gate:** verify cluster-to-cell identity mapping and
   specimen-to-patient crosswalk; reconcile legacy store scale/provenance with
   canonical preprocessing; curate enough independent labeled target-pair
   groups to create unequal-rank comparisons.
6. **Evaluation design:** acquire or reserve independent evidence for a
   locked validation set. Define group keys for target pair plus relevant
   patient/specimen and program/trial where applicable. Split before tuning;
   report per-fold comparison counts, class counts, uncertainty, baselines,
   and all exclusions. Do not interpret mirrored rows or repeated pair
   comparisons as independent samples.
7. **Readiness recheck:** rerun read-only completeness, label, provenance,
   group-count, and fold-feasibility audits. Model fitting should begin only
   after a separate explicit authorization and a written GO decision.

## Evidence files inspected

- `docs/target_universe/clinical_four_indication_draft_v3.csv`
- `data/precomputed_features_nsclc.json`
- `data/precomputed_features_hnscc.json`
- `data/precomputed_features_hcc.json`
- `data/precomputed_features_pdac.json` (confirmed absent)
- `data/processed/nsclc_raw.h5ad`, `data/processed/nsclc_feat.h5ad`,
  `data/processed/nsclc.h5ad`
- `data/processed/hnscc_raw.h5ad`, `data/processed/hnscc_leiden.h5ad`,
  `data/processed/hnscc.h5ad`
- `data/processed/hcc_logcounts.h5ad`, `data/processed/hcc.h5ad`,
  `data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad`,
  `data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad`
- `data/raw/GSE205013_RAW.tar`,
  `data/processed/experiments/pdac_200k.h5ad`,
  `data/processed/backups/pancreatic_f32.stage_hvg.full_282767_pre_pdac200k.h5ad`,
  `data/processed/experiments/pdac_200k_pca_test.h5ad`
- `feature_engineering/feature_schema.py`, `feature_engineering/feature_builder.py`,
  `feature_engineering/build_feature_store.py`,
  `feature_engineering/preprocessing/pipeline.py`,
  `feature_engineering/pdac_preprocessing.py`,
  `feature_engineering/provenance.py`
- `ml/data/pairwise.py`, `ml/data/clinical_stages.py`,
  `ml/evaluation/pilot.py`, `ml/evaluation/cross_validation.py`,
  `ml/training/train_pairwise.py`, `ml/training/train_xgboost.py`,
  `ml/config.py`
- `docs/dataset_inventory.md`, `docs/pilot_readiness.md`,
  `docs/pilot_v3_reconciliation.md`, `docs/feature_store_integrity.md`,
  `docs/pdac_readiness.md`,
  `docs/nsclc_task_10d_13_expression_methodology_audit.md`

## Safety confirmation

This audit did not train a model, generate features, run preprocessing, modify
datasets, feature stores, labels, source code, checkpoints, databases, or
Docker volumes. Existing AnnData files were opened backed/read-only for
metadata inspection. The pilot assembly command was run only to inspect
current attachments and fold feasibility; it did not fit a model or calculate
performance metrics. The only file created by this task is this report.
