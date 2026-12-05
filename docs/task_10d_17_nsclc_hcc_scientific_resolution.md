# Task 10D.17 — NSCLC and HCC Scientific Resolution

**Date:** 2026-12-04
**Scope:** read-only review of local source artifacts, feature stores, labels, provenance, preprocessing paths, and primary public records for GSE131907 and GSE156625.
**Decision:** **NSCLC — REVIEW_REQUIRED. HCC — REVIEW_REQUIRED. No model training is justified.**

## Executive decision

This pass resolved several factual questions without changing scientific definitions or data:

- For NSCLC, the current feature-store source is raw integer UMI data. GEO separately describes its normalized supplementary matrix as UMI counts transformed to log2(TPM-like + 1). Local `Sample_Origin` labels make the 11 `tLung` and 11 `nLung` samples separable. The existing feature-store calculations do not select one origin for expression activity, double-positive, and correlation features. The normalized matrix is not the source currently recorded in the store, and neither the local artifacts nor the public record selects the intended feature estimand. The normalized RDS was not parsed in this pass.
- For HCC, primary-study evidence identifies the cohort as 14 HCC patients plus one healthy donor, 57 HCC tissue sectors, and gives biological lineages for the original 29 Louvain clusters. The local 58 specimen labels, 15 `patientno` labels, and 58 library-level `patient_id` values are consistent with that design. The numeric clusters used by the feature store map to named lineages. However, current feature rows pool selected cell clusters across tumor and normal observations, and the old store does not record enough selectors to establish their tissue estimand. The two eligible HCC target-pair groups both have rank 2, so there is no training or validation contrast.
- In both indications, stage-rank labels represent development status rather than a common clinical efficacy endpoint. The NSCLC `PDCD1–CTLA4` group has rank 4 for a discontinued Phase 3 program and rank 2 for a completed Phase 1/2 program; the current pairwise assembly correctly flags and excludes this conflict. HCC has two different target pairs, both rank 2, with evidence from distinct regimens/programs.

The existing readiness gate remains unchanged. No scientific choice was made about expression scale, tumor versus normal estimand, label endpoint, or inclusion policy. No source code, metadata, dataset, feature store, checkpoint, model, or existing report was changed. This report is the only file created.

## Evidence reviewed

### Prior project records

- [Task 10D.14 training readiness gate](task_10d_14_four_dataset_training_readiness_gate.md)
- [Task 10D.15 ML pipeline implementation progress](task_10d_15_ml_pipeline_implementation_progress.md)
- [Task 10D.16 scientific remediation progress](task_10d_16_scientific_remediation_progress.md)
- [Task 10D.13 NSCLC expression methodology audit](nsclc_task_10d_13_expression_methodology_audit.md)
- [Feature manifest](feature_manifest.md)
- [Feature-store integrity report](feature_store_integrity.md)
- Current label file: `docs/target_universe/clinical_four_indication_draft_v3.csv`

Task 10D.10 and 10D.11 reports remain absent as already noted in Task 10D.15/16.

### Primary/public sources

- [NCBI GEO GSE131907](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE131907) reports 58 lung adenocarcinoma specimens from 44 patients and source tissue origins.
- [NCBI GEO GSM3827134](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM3827134) describes the raw UMI matrix and a separate normalized matrix, with the latter described as log2(TPM+1)-scale after log-normalization to TPM-like values.
- [Kim et al., original GSE131907 study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7210975/) is the study linked from GEO.
- [NCBI GEO GSE156625](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE156625) links the HCC data to the original study and lists the human/mouse sample series and submitted expression artifacts.
- [Sharma et al., original HCC study](https://doi.org/10.1016/j.cell.2020.08.040) reports approximately 74,000 cells from 57 HCC sectors, 14 HCC patients, and one healthy donor. It maps its 29 Louvain clusters to major liver lineages and describes tumor-core, periphery, and adjacent-normal distributions.
- [ClinicalTrials.gov NCT04646330](https://clinicaltrials.gov/study/NCT04646330) records the cadonilimab/AK104 plus anlotinib NSCLC Phase Ib/II study as completed, with ORR and safety as primary endpoints and PFS/OS secondary endpoints.
- [COMPASSION-03 cadonilimab study](https://pubmed.ncbi.nlm.nih.gov/37797632/) documents an HCC cohort in a Phase 1b/2 study; [COMPASSION-08](https://pubmed.ncbi.nlm.nih.gov/37942328/) is the first-line advanced-HCC cadonilimab plus lenvatinib study represented by the current HCC label file.
- [KN046 plus lenvatinib Phase II HCC study](https://pmc.ncbi.nlm.nih.gov/articles/PMC11806070/) supports the current HCC label’s Phase II designation.

Public sources establish source-file descriptions, study design, and published cluster definitions. They do not determine the project’s intended feature estimand or convert clinical phase into efficacy labels.

## Repository baseline and preservation

Initial Git state was `main...origin/main`. The working tree already contained modifications to:

- `backend/app/services/dataset_metadata.py`
- `backend/app/services/ml_service.py`
- `backend/tests/test_dataset_metadata.py`
- `backend/tests/test_feature_store_integration.py`
- `frontend/src/App.tsx`
- `frontend/src/services/api.ts`
- `ml/service/app.py`
- `tests/ml/test_ml_api_validation.py`

Existing untracked reports `docs/task_10d_14_four_dataset_training_readiness_gate.md`, `docs/task_10d_15_ml_pipeline_implementation_progress.md`, and `docs/task_10d_16_scientific_remediation_progress.md` were preserved. This pass added only this report. No reset, commit, push, training, feature generation, preprocessing, database change, or Docker operation occurred.

## NSCLC — GSE131907

### Findings by question

| Question | Status | Evidence and consequence |
|---|---|---|
| What scale does the current feature builder use? | **RESOLVED** | `data/precomputed_features_nsclc.json` records `data/processed/nsclc_feat.h5ad`; Task 10D.14/13 inspected it backed read-only as 88,144 × 29,634 `int32` UMI counts. `feature_engineering/build_feature_store.py` reads `adata.X`. It is not the processed `data/processed/nsclc.h5ad` object. |
| What does the separate GEO normalized file claim to contain? | **RESOLVED as a source description; not as a validated replacement** | GEO GSM3827134 describes normalized values as log2(TPM+1) after UMI log-normalization to TPM-like values. This source is distinct from raw UMI counts and from the project Scanpy pipeline’s normalize-total-to-10,000/log1p/scaling route. The deposited file was not parsed or numerically compared in this pass. |
| Which expression estimand should be used? | **UNRESOLVED** | `docs/feature_manifest.md` says log-normalized counts unless stated, but it does not resolve whether features should represent primary tumor (`tLung`), distant normal (`nLung`), an explicit tumor/normal contrast, or another aggregation. GEO describes the deposited representation, not a project-specific biologic estimand. Raw-count per-cell normalization and deposited log2(TPM-like+1) values are not interchangeable. |
| Are tumor and distant-normal samples separable? | **RESOLVED in the local metadata** | `data/processed/nsclc_feat.h5ad` contains 11 `tLung` samples (45,149 cells) and 11 `nLung` samples (42,995 cells), using `Sample_Origin`. The existing store’s expression population selection is by `Cell_type`; its provenance has no origin filter. Thus availability of a split is established, while the correct feature use remains unresolved. |
| Are existing expression features pooled across origins? | **RESOLVED** | The store records a single selected population/cell count per pair. `build_feature_store.py` takes each target’s expression vector from `adata.X`, selects top populations by the configured population column, and calculates expression features from those selected cells. The existing store lacks tumor/normal selectors for these features. Its `normal_split: computed` field does not document the selectors or their application to activity/double-positive/correlation. The feature vectors therefore cannot be represented as documented tumor-only measures. |
| Are annotations and sample origins validated? | **PARTIALLY_RESOLVED** | GEO and local `obs` provide sample-origin and author cell annotations, sufficient to identify the labels used. No independent marker-based validation of the feature-selected cell populations was recorded. `nsclc_feat.h5ad` has sample aliases but no patient ID. The public cohort has 58 specimens from 44 patients; the 22-sample feature subset is not itself 22 independent people. Task 10D.13 directly verified only the `LUNG_T09`/`LUNG_N09` → P0009 relationship from official sample provenance; a complete local alias-to-person crosswalk was not established. |
| Can patient-level grouping be used for the current feature source? | **PARTIALLY_RESOLVED** | Cohort-level count (44 people) and specimen-origin count are known, but the 22 aliases’ complete person mapping and exact patient membership of all feature-selected cells are not available in the local source. No verified independent patient count can be assigned to the current aggregated feature rows. |
| Are clinical labels coherent and comparable? | **UNRESOLVED** | Current file `docs/target_universe/clinical_four_indication_draft_v3.csv` uses `stage_rank` to encode both development phase and discontinued outcome. For `PDCD1–CTLA4`, volrustomig’s discontinued Phase 3 is rank 4 while completed Phase 1/2 cadonilimab plus anlotinib is rank 2. These are different regimens/settings and not a common efficacy endpoint. The current pilot correctly records a rank conflict and excludes the pair. This pass does not choose a label policy. |
| Do repeated program rows add independent target-pair groups? | **RESOLVED for current assembly behavior** | Two `PDCD1–TIGIT` NSCLC records with the same canonical pair and rank are grouped into one candidate-pair group by `ml/evaluation/pilot.py::assemble`; multiple trial rows do not become independent pair groups. Identical target-pair identity alone does not establish comparable patient populations or outcomes. |
| Are independent evaluation folds supported? | **UNRESOLVED / infeasible for reliable evaluation** | Current read-only pilot assembly reports 7 label-consistent attached NSCLC pair groups after excluding the `PDCD1–CTLA4` conflict and 14 unequal-rank pairwise comparisons. The 4-fold plan has only 2 held-out comparisons total; two folds have none. Patient-group folds cannot be certified from the feature store’s aggregate rows. No independent external evaluation set is attached. |
| Are feature attachments complete and reproducible? | **PARTIALLY_RESOLVED** | The current NSCLC store has 9/9 finite 11-feature rows, but its legacy provenance omits matrix hash, expression layer/scale, exact origin selectors, complete patient crosswalk, and per-sample contribution. Numeric completeness does not establish the biological feature definitions. |

### Minimum NSCLC remediation

1. Approve a written estimand before recalculation: tissue origin(s), population inclusion, per-cell transform/threshold, patient weighting, and safety reference. Record the selected source matrix and its checksum.
2. Obtain/verify the complete public sample-to-patient crosswalk for the 22 feature-source aliases, and retain only groups supported by source evidence.
3. Validate the selected population labels against the original annotation and/or marker evidence; record the annotation source and the exact selected sample, tissue, and cell masks.
4. Define a clinical target as a common endpoint or a predeclared development-stage target with discontinuation handled separately. Do not use mixed rank 2/rank 4 labels for the same pair without an approved policy.
5. Estimate how many independent pair groups and patient groups remain under that rule. Current pairwise contrasts and folds are insufficient for reliable held-out evaluation.

## HCC — GSE156625

### Findings by question

| Question | Status | Evidence and consequence |
|---|---|---|
| What do the 58 specimens, 15 `patientno` labels, and 58 `patient_id` labels represent? | **RESOLVED within the staged source object** | `data/processed/hcc_logcounts.h5ad` and the canonical HCC object each have 58 unique `patient_tumorsection`, 15 unique `patientno`, and 58 unique `patient_id` values. A read-only backed cross-tab showed `patientno` groups P1–P11 and P13–P15 (14 groups) plus HN1; each P label covers multiple patient-section labels and library IDs. The raw reconstruction report independently records 15 `patientno` labels and 58 library-level `patient_id` labels. |
| Is `patientno` a defensible patient/group key? | **RESOLVED for within-dataset grouping, with scope limitation** | The original study reports 14 HCC patients plus one healthy donor; local `patientno` has exactly 14 P-groups plus HN1. Its specimens map many-to-one to the corresponding source group and cannot be split as independent people by `patient_id`. `patientno` is therefore the defensible source group field for this AnnData. It is not a cross-study identifier and does not itself make the existing feature rows patient-level. |
| Are major biological annotations supported? | **RESOLVED for the original 29 broad Louvain lineages** | The original paper explicitly maps the 29 numeric Louvain clusters to major cell types. The stored HCC feature rows use cluster IDs that are in that map: 20/25 hepatocytes; 24 bi-potent progenitors; 22 NK/NKT; 4 and 3 CD8 cytotoxic T cells; 12 Tregs; 26 endothelial cells; and 28 mast cells. The mapping is not an inference from cluster numbers. It validates broad lineage identity, not an antibody-target suitability claim or a patient-specific tumor-state label. |
| Can tumor and normal tissue observations be distinguished? | **PARTIALLY_RESOLVED** | Local metadata has `NormalvsTumor` (`T`: 57,254 cells; `N`: 16,335), `PNC`/`PIC`, patient-section labels, and the primary paper describes adjacent normal, tumor core, and periphery. `HN1` contributes 388 N cells. The source supports tissue masks, but the existing feature store does not record a complete tissue selector for the population activity features and pools cells across observations. `normal_split: computed` is not an auditable specification of the feature masks. |
| Are existing feature calculations reproducible and fully attributed? | **PARTIALLY_RESOLVED** | `docs/feature_store_integrity.md` documents 99/99 read-only numeric value reproduction from `data/processed/hcc_logcounts.h5ad` and staged pathway/embedding resources; the HCC store has 9/9 finite rows. The store records selected cluster IDs, population column, cell count and threshold, but lacks artifact hashes, a full sample/tissue/patient selector, and enough detail to establish patient weighting and the intended safety reference. Numerical reproduction is not scientific provenance for the estimator. |
| Are clinical target-pair programs and endpoints comparable? | **PARTIALLY_RESOLVED** | The two eligible rows in `docs/target_universe/clinical_four_indication_draft_v3.csv` are KN046 (`CD274–CTLA4`, Phase II) and cadonilimab (`PDCD1–CTLA4`, Phase Ib/II); both have rank 2. Published HCC trials support their phase labels, but involve different antibodies and trial programs/regimens. The rank is development phase, not a shared efficacy endpoint. Equal ranks yield no pairwise ordering signal. |
| How many independent target-pair groups and patient groups are available? | **RESOLVED as counts; inadequate for model evaluation** | There are 2 attached target-pair groups, both rank 2, and no unequal-rank comparison. The AnnData contains 14 HCC patient groups plus one healthy-donor group, but the stored pair-level features are cohort aggregates, not per-patient feature rows. Patient-group splits cannot be applied to the existing feature rows. No independent external target-pair evaluation set is attached. |
| Are feature attachments complete and reproducible? | **PARTIALLY_RESOLVED** | Both current eligible target pairs attach to complete 11-feature rows. Store-wide completeness is 9/9. However, exact tissue filters, source hashes, and patient weighting are missing; selected source populations include tumor and normal cells. Complete numeric vectors do not pass the provenance or estimand criteria. |

### Minimum HCC remediation

1. Preserve `patientno` as the grouping label and add a sourced specimen-to-patient-group mapping to a future, versioned provenance record; exclude HN1 from tumor-patient grouping while retaining its identity as the healthy-normal donor.
2. Use the original paper’s cluster-to-lineage map with a pinned citation/version. Decide whether broad-lineage aggregation is the intended feature definition, and specify tumor core/periphery/adjacent-normal/healthy-normal inclusion separately.
3. Reproduce future feature candidates from the staged counts using explicitly recorded patient, tissue, cluster, normalization, and safety masks. Keep the existing store until validation passes; this task did not regenerate it.
4. Define a clinically meaningful common outcome for candidate pairs and obtain additional independently supported HCC pair labels with variation on that endpoint. The current two equal phase ranks cannot train or validate a pairwise model.
5. Build any future evaluation at the `patientno` group level; current store rows are cohort-level and cannot support held-out-patient testing.

## Readiness reassessment

| Criterion | NSCLC | HCC |
|---|---|---|
| Expression scale and preprocessing provenance | **REVIEW_REQUIRED** — raw UMI source is verified; alternative GEO normalized representation is described, but the selected estimator and transformation are unapproved/unvalidated. | **REVIEW_REQUIRED** — staged legacy log-counts and canonical preprocessing are documented, but feature store’s exact scale lineage/selectors are incomplete. |
| Tumor/normal population separation | **REVIEW_REQUIRED** — `tLung`/`nLung` masks exist; current activity-related features pool origins. | **REVIEW_REQUIRED** — `T`/`N`/patient-section metadata exist; current feature rows pool tissue groups and omit exact masks. |
| Sample and patient provenance | **REVIEW_REQUIRED** — 58/44 cohort counts known; complete crosswalk for selected 22 specimens is not established. | **REVIEW_REQUIRED** — grouping metadata is resolved (`patientno`: 14 HCC groups plus HN1), but current aggregate features do not retain per-patient measurements. |
| Biological annotation validity | **REVIEW_REQUIRED** — author labels available, independent validation not documented. | **REVIEW_REQUIRED** — original broad cluster lineage mapping is resolved for used IDs; feature suitability and tissue context remain separate questions. |
| Clinical endpoint consistency | **BLOCKED** — same NSCLC pair has rank 4 discontinuation versus rank 2 phase evidence; rank combines outcome and development stage. | **REVIEW_REQUIRED** — two different target pairs both rank 2 by phase; no common response/survival endpoint is encoded. |
| Independent target-pair groups | **REVIEW_REQUIRED** — 7 consistent attached groups after conflict exclusion; 14 comparisons reuse groups and are not independent samples. | **BLOCKED for pairwise learning** — 2 groups, same rank, zero contrasts. |
| Independent evaluation feasibility | **BLOCKED** — only 2 held-out comparisons across the current 4-fold plan; patient membership of feature source is incomplete; no external set. | **BLOCKED** — no unequal-rank comparison; cohort-aggregate feature rows cannot support patient-held-out evaluation. |
| Complete, reproducible feature attachments | **REVIEW_REQUIRED** — 9/9 complete numerically, provenance misses scale, hash, exact masks, and patient-level contribution. | **REVIEW_REQUIRED** — current labels attach to complete rows and integrity report reproduces values; tissue/patient masks and hashes remain insufficient. |
| **Overall indication gate** | **REVIEW_REQUIRED** | **REVIEW_REQUIRED** |

`READY` is not assigned to either indication. HCC evidence resolves patient grouping labels and broad cluster lineage mappings, but the required expression/tissue estimand, comparable labels, independent pairwise signal, patient-level feature rows, and evaluation design remain unsupported. NSCLC still has unresolved expression estimand, selected-origin mixing, patient crosswalk, conflicting labels, and inadequate held-out comparisons.

## Changes made and files affected

- Created: `docs/task_10d_17_nsclc_hcc_scientific_resolution.md`.
- No source code or tests changed; no metadata or readiness gate was weakened.
- No data, feature store, raw input, checkpoint, model, database, Docker volume, or previous report was written or replaced.
- No model or metrics were produced.

## Tests and validation

Executed after inspecting the current tree:

- `python -m pytest backend/tests/test_dataset_metadata.py backend/tests/test_feature_store_integration.py tests/ml/test_ml_api_validation.py tests/ml/test_pilot_reporting.py -q` — **59 passed**.
- `python -m ml.evaluation.pilot` — assembly-only validation. It reports 10 complete attachments overall; NSCLC 8 complete pair attachments, 7 consistent pair groups, 14 unequal-rank comparisons and 1 label conflict; HCC 2 complete pair attachments, 2 pair groups, 0 unequal-rank comparisons. It confirms `model_fitted: false` and `metrics_calculated: false`.
- `npm run test:api` — **19 passed**.
- `npm exec tsc -- --noEmit -p tsconfig.app.json` — passed (no diagnostics).
- `git diff --check` — passed; Git emitted only existing LF-to-CRLF normalization warnings for modified Task 10D.15 files.
- Read-only HCC backed AnnData cross-tab on both legacy and canonical objects confirmed 58 specimen labels, 15 `patientno` groups, and 58 library-level `patient_id` labels without loading expression matrices.

A separate optional Windows CIM memory query was unavailable in this environment. No resource-intensive operation was attempted. Task 10D.16’s prior resource snapshot is recorded there; it is not treated as a measurement from this pass.

## Exact remaining blockers and next task

1. **NSCLC scientific decision:** approve an expression/tissue estimand and population/unit weighting policy, then pin the expression scale and source matrix. Do not alter the existing store until the specification and sample-to-patient crosswalk are verified.
2. **NSCLC labels:** separate development phase, trial outcome, and efficacy evidence into explicit fields/targets; decide whether discontinuation is a label at all. Reconcile `PDCD1–CTLA4` before any pairwise dataset assembly.
3. **HCC feature provenance:** specify patient and tissue masks, use the paper’s pinned broad-cell annotation map, and create a reproducibility plan before any versioned feature generation. Preserve HN1 as a normal donor group, not an HCC patient.
4. **Shared readiness:** obtain additional independently supported target-pair labels with an explicit, comparable clinical outcome; calculate viable pair-group folds only after label-policy review.
5. **Next scientifically justified task:** prepare a short user-reviewable methods decision record for NSCLC’s feature estimand and both indications’ label endpoint, listing alternatives and consequences. After those decisions, perform lightweight source/crosswalk validation and a versioned feature-provenance design review. Training remains gated until each dataset has enough independent, label-consistent pairs and an external or otherwise defensible grouped evaluation design.
