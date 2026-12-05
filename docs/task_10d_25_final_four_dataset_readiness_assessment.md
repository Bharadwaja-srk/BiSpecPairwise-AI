# Task 10D.25 — Final Four-Dataset Scientific Readiness Assessment

**Assessment date:** 2026-12-05
**Decision scope:** whether current indication-specific artifacts can support scientifically defensible pairwise XGBoost training and evaluation.
**Final decision:** **No dataset is READY_FOR_TRAINING. Keep XGBoost training paused.** The current model artifact is absent. Feature generation, clinical comparison readiness, model-training readiness, and independent evaluation are distinct gates; none of the four indications passes all essential gates.

## Executive decision

The current artifacts do not support pairwise model fitting:

- **NSCLC — BLOCKED.** A reproducible v2 expression matrix and eight-row candidate feature store exist. The latest NSCLC v2.3 adjudication deliberately assigns no ordinal or binary labels because development phase/disposition is not a common efficacy endpoint and program records cannot be treated as independent target-pair examples. Its pairwise comparison table has zero rows; zero independent comparison groups and grouped folds are feasible.
- **PDAC — BLOCKED.** The 27-sample data and target-symbol mapping are present, and an opt-in target-preserving preprocessing path exists. There is no PDAC feature store, the reviewed sample/tissue/treatment manifest and cell-population annotations are missing, and no locally staged normal-pancreas reference supports the safety feature.
- **HNSCC — BLOCKED.** The legacy store has nine rows, all missing safety_score. The expression builder used raw UMI counts against a log-expression interpretation, Leiden values have not been validated as biological populations, and the PBL/tissue-fraction filter and suitable normal-tissue reference are absent. No defensible feature-backed pair comparison exists.
- **HCC — BLOCKED.** A reproducible, separately versioned v2 feature-candidate package exists with nine numerically complete rows and explicit patient-pair exclusions. It remains REVIEW_REQUIRED for feature coverage/interpretation. The only two eligible clinical pair groups both have stage_rank 2; there are zero unequal-rank comparisons and no external evaluation set.

These are final **training-readiness** statuses. The candidate feature-generation status for NSCLC and HCC is more advanced than the label and evaluation status, but numeric completeness does not create a training target.

## Final dataset decision

| Indication | Feature-generation readiness | Label/comparison readiness | Independent evaluation readiness | Final status |
|---|---|---|---|---|
| NSCLC — GSE131907 | Versioned candidate features generated; scientific review remains | **BLOCKED:** no approved endpoint; v2.3 has zero labels/comparisons | **BLOCKED:** no valid comparison groups or independent external set; patient-derived feature rows share one cohort | **BLOCKED** |
| PDAC — GSE205013 | **BLOCKED:** no indication-specific feature store; target-preserving preprocessing is not a validated feature package | **REVIEW_REQUIRED / BLOCKED for fitting:** two source-eligible pairs have different maturity ranks, not an approved common efficacy endpoint | **BLOCKED:** no feature attachments; two target-pair groups cannot support evaluation | **BLOCKED** |
| HNSCC — GSE164690 | **BLOCKED:** legacy rows have unvalidated scale/populations and all lack safety_score | **BLOCKED:** one same-pair rank conflict; other eligible pair programs are equal rank | **BLOCKED:** no valid feature-backed comparison or case-level evaluation table | **BLOCKED** |
| HCC — GSE156625 | Versioned candidate features generated; **REVIEW_REQUIRED** for variable per-pair patient coverage and feature interpretation | **BLOCKED:** two distinct pairs, both rank 2; zero unequal-rank contrasts | **BLOCKED:** pair features are cohort summaries; no valid label groups or external set | **BLOCKED** |

### Current artifact counts

Counts below were checked against current files, not copied solely from older readiness summaries.

| Indication | Current feature artifact | Eligible clinical records / distinct pair groups | Current valid pairwise comparisons |
|---|---|---:|---:|
| NSCLC | Legacy store: 9 rows; v2 store: 8 rows, 11 finite features per row, no labels; v2.3 training schema: 0 rows | 10 / 8 | **0 in current v2.3** |
| PDAC | No precomputed PDAC feature store; no processed PDAC v2 output | 2 / 2 | 0 feature-attached |
| HNSCC | Legacy store: 9 rows; all 9 missing safety_score | 4 / 2 | 0 valid feature-backed; one pair has conflicting ranks and the other has equal rank |
| HCC | Legacy store: 9 rows; v2 candidate store: 9 rows, 11 finite values each, ten patient-pair exclusions | 2 / 2 | **0**; both ranks equal 2 |

The older Task 10D.14 assembly count of 14 NSCLC contrasts came from the earlier mixed stage_rank construction. It is superseded for training decisions by Task 10D.21 and the current data/training/nsclc_v2_3 artifacts: endpoint assessment says no labels assigned, dataset_schema.json has row_count 0 and empty_reason NO_DEFENSIBLE_PAIRWISE_ENDPOINT, and pairwise_comparisons.csv is empty. The older count is not a current validated efficacy-comparison count.

## Shared readiness criteria

Status meanings: **PASS** means the criterion is supported for the proposed feature/training use; **REVIEW_REQUIRED** means useful evidence exists but a material scientific or provenance decision remains; **FAIL** means the current training gate cannot be met from the staged artifacts. Each cell includes the reason.

| Criterion | NSCLC | PDAC | HNSCC | HCC |
|---|---|---|---|---|
| 1. Verified biological sample and patient provenance | **PASS for feature subset provenance.** V2 crosswalk maps 22 specimens to 12 people: ten matched tumor/normal pairs, one normal-only, one tumor-only. Patient grouping is recorded. | **REVIEW_REQUIRED.** 27 P01–P27 sample IDs are present and the study identifies cohort cases, but local per-sample tissue, treatment, GEO/sample and patient crosswalk is not reviewed/persisted. | **REVIEW_REQUIRED.** Primary-source audit resolves 51 GSMs to 18 cases and tissue fractions, but existing feature rows do not apply or persist validated case/fraction selection. | **PASS for source grouping.** Crosswalk contains 58 section/specimen records mapping to 14 HCC patient groups plus separate healthy donor HN1; use patientno, not section-level patient_id. |
| 2. Validated cell-population annotations | **REVIEW_REQUIRED.** V2 avoids treating unvalidated cell labels as selected populations and measures the tLung microenvironment; cell identities were not independently marker-validated. | **FAIL.** Local checkpoint has sample/QC metadata, not verified biological cell-type labels. Sample IDs are not cell annotations. | **FAIL.** The 27 Leiden IDs have no verified biological cell mapping; cluster-join alignment does not validate identity. | **REVIEW_REQUIRED.** The 29 author-defined Louvain-to-lineage mappings are traceable to the study; suitability of selected lineages for pair features and malignant-cell identity are not established. |
| 3. Reproducible expression preprocessing | **PASS for v2 artifact.** Raw UMI input was transformed per cell to total 10,000 then natural log1p in a new versioned matrix; IDs, checksums and recovery checks are recorded. | **REVIEW_REQUIRED.** A reproducible target-preserving preprocessing path exists and 200k/HVG experiments have manifests, but no reviewed manifest-gated PDAC feature input was generated. | **FAIL.** Existing feature input is raw-count scale although the feature definition expects log expression; no verified normalized full-gene feature source is used by its store. | **PASS for v2 candidate.** Raw counts are normalized per cell to 10,000 then natural log1p with input/output hashes/configuration. |
| 4. Appropriate tumor and reference separation | **PASS for candidate estimator, with scope limit.** Tumor features use tLung only; matched distant-normal lung is used separately for a normal-expression safety proxy, not pooled into tumor features. It is not a healthy-donor toxicity estimate. | **FAIL.** No reviewed tumor/normal/treatment selection is encoded; source cohort includes different specimen contexts, and no normal-pancreas reference is staged. | **FAIL.** The current store does not apply a verified tumor-versus-PBL/tissue fraction mask; PBL is not a normal head-and-neck safety reference. | **REVIEW_REQUIRED.** Tumor T and matched adjacent-normal N are separated; HN1 is excluded from matched safety. Adjacent tissue is not a healthy-donor reference, and the safety proxy is not clinically validated. |
| 5. Complete target-gene coverage | **PASS for v2 feature targets.** All 11 target symbols required by its candidate feature pairs are present in the full-gene input and the v2 manifest records them. | **FAIL for current feature matrix.** All five clinical target symbols map in raw/archive feature tables, but the active 2,000-HVG object retains only CTLA4; target-preserving preprocessing has not yielded a validated store. | **REVIEW_REQUIRED.** The source target universe and store pairs are present, but scale, tissue and population invalidity prevents accepting current feature attachments as valid measurements. | **PASS for v2 raw-count candidates.** All 13 audited symbols map uniquely in raw counts, including all six genes from eligible clinical label records. The canonical 2,000-HVG checkpoint retains none of those six; v2 uses full genes. |
| 6. Defensible clinical endpoint and label provenance | **FAIL for pairwise training.** Latest v2.3 preserves program evidence but no endpoint labels: phase/disposition is not a harmonized efficacy outcome and no program-maturity target has been approved. | **REVIEW_REQUIRED.** Two source-eligible records describe different target pairs with stage ranks 0 and 1. That is a program-maturity contrast, not a harmonized efficacy endpoint; no endpoint policy has been approved. | **FAIL.** The eligible source records yield a same-pair PDCD1–CTLA4 rank conflict and duplicate EGFR–LGR5 records at equal rank; no consistent endpoint/pair label policy yields valid groups. | **FAIL for pairwise training.** Two eligible programs have equal phase ranks, and ranks describe development stage rather than comparative HCC efficacy. |
| 7. Non-conflicting pairwise comparisons | **FAIL.** v2.3 clinical artifact records 15 programs and 8 eligible canonical pairs but zero ordinal/binary labels, zero valid unequal-label comparisons, and an empty pairwise CSV. | **FAIL.** Two eligible pairs do not have feature attachments; any phase difference alone is not an approved training comparison. | **FAIL.** One of two eligible pair groups conflicts; the other has equal ranks; legacy feature rows are also incomplete/invalid. | **FAIL.** Two eligible groups both have rank 2; zero unequal-rank comparisons. |
| 8. Sufficient independent target-pair groups | **FAIL.** Eight feature pair vectors are not eight supervised groups: there are zero labeled comparison groups. Repeated programs sharing a pair are not independent pairs. | **FAIL.** Two label records/pairs and zero feature attachments are insufficient for grouped model assessment. | **FAIL.** Two pair groups, one conflict and one tie; no valid comparison. Repeated trials are not independent pair groups. | **FAIL.** Two pair groups and zero label contrasts; repeated specimens do not increase pair count. |
| 9. Feasible grouped validation without leakage | **FAIL.** v2.3 reports grouped_folds_feasible=false and zero independent comparison groups. The feature rows derive from one cohort; external expression/label evaluation is absent. | **FAIL.** 27 patient groups may support sample-level splits only after source curation, but current pair features/labels are absent and only two candidate pair groups exist. | **FAIL.** 18 case groups are identifiable, but no validated case-level feature table or eligible pair contrasts exist. | **FAIL.** Fourteen HCC patient groups can be identified, but final pair-level features aggregate those patients; two clinical groups have no contrast and no external set exists. |
| 10. Reproducible feature artifacts and provenance | **PASS for candidate generation only.** V2 store, normalized matrix, crosswalk and processing metadata are versioned; clinical labels are not attached and training readiness is false. | **FAIL.** No feature store or versioned PDAC feature-generation package exists. | **FAIL.** Only the legacy store exists; no validated versioned replacement or complete provenance for accepted features exists. | **REVIEW_REQUIRED.** V2 manifest hashes inputs/outputs, records schema, config, crosswalk and exclusions; patient-pair coverage varies and feature meaning requires review. |

Passing feature-level items does not override a failed label, group-count, or evaluation requirement.

## Pairwise implementation and train/evaluation design

The current pairwise builder in ml/data/pairwise.py validates finite feature values and canonical schema, rejects duplicate canonical pair rows, compares only unequal ranks within one indication, and emits both orientations of each comparison. The training entry point in ml/training/train_pairwise.py rejects multi-indication fitting and errors when the generated table has zero comparisons.

These controls prevent some invalid comparisons, but they do not make the present data evaluable:

- Mirrored orientations are dependent transformations of the same comparison and do not double the independent sample size.
- Pair-group splits prevent one candidate pair from crossing train/test, but cannot repair an invalid endpoint or create independent clinical observations.
- NSCLC patient-derived features share the same cohort; current cohort aggregate rows do not permit patient-held-out re-computation from the stored training table.
- HCC patient features are available as audit artifacts, but target-pair clinical contrasts are absent; a patient split cannot manufacture labels.
- PDAC/HNSCC lack complete indication-specific feature/label tables.
- No independent external feature-and-label evaluation cohort is staged for any indication.
- Cross-indication pooling is not justified by the current indication-specific data, assays, tissue rules and clinical programs.

**Training recommendation:** do not run XGBoost for any indication. The pairwise model implementation can represent rank-difference comparisons in principle, but the current NSCLC v2.3 endpoint policy produces no labels, and the other indications do not supply valid feature-backed independent comparisons. No valid evaluation design is presently possible.

The artifact models/xgb_pairwise_v1.pkl is absent. No XGBoost fitting, predictions, rankings, metrics or SHAP results were generated in this assessment.

## Existing application impact and discrepancies

### Dataset readiness and feature provenance

- The backend dataset metadata endpoint reports dataset availability and legacy feature-store row completeness. It does not expose a unified final training-readiness status, the NSCLC v2.3 zero-comparison decision, or the full HCC v2 patient-coverage review.
- Current data/processed/hcc_v2 and data/features/nsclc_v2 packages are not the legacy precomputed JSON stores summarized by the current store metadata. The feature-store UI can therefore show numeric completeness from the legacy HCC store while the v2 package correctly says REVIEW_REQUIRED and training is BLOCKED.
- The UI’s feature-engineering view presents generic feature categories as “Planned” and reports only complete-row counts/missing feature names; it does not display matrix scale, tissue masks, patient aggregation, evidence provenance, exclusions, or clinical-label feasibility.

### Model availability and error handling

- The model health endpoint reports model availability based on whether the configured artifact path exists, not whether it has loaded successfully or passed scientific readiness. The current default artifact does not exist, so current model availability is unavailable.
- Both direct ML service and backend client readiness enforcement fail closed for all four indications with indication-specific errors. Ranking and target-analysis pages preserve and display backend error codes/messages. That is consistent with the training decision, though the UI does not summarize the complete scientific reason before a user submits a request.
- The overview contains an illustrative model-comparison chart with an XGBoost bar. It is labeled “Illustrative values — not project results”; it must continue to be clearly distinguished from actual model evaluation.
- Saved RAG research reports and persisted ML-analysis reports are separate workflows. Research reports show source links and citation-validation information, and the UI distinguishes test fixtures. They do not constitute model validation or alter dataset readiness; older saved ML reports should not be presented as current readiness evidence.

### Required follow-up application work

1. Publish one indication-level readiness payload that separates dataset availability, feature-generation status, clinical-label/comparison status, training status, and independent-evaluation status.
2. Make store summaries resolve the versioned artifact and its manifest rather than implying the legacy numeric store is current.
3. Surface the actual blocker explanation in the dataset and model-evaluation views, including zero valid NSCLC comparisons and zero HCC contrasts.
4. Keep illustrative dashboard charts visibly labeled and prevent any fixture or historical analysis report from being mistaken for current scientific model output.
5. Add feature provenance summaries for matrix, normalization, tissue masks, group unit, exclusions, and artifact version when a feature store is shown.

No application behavior or UI was changed in this task.

## Prior reports reviewed

All eleven requested reports were present and read:

- docs/task_10d_14_four_dataset_training_readiness_gate.md
- docs/task_10d_15_ml_pipeline_implementation_progress.md
- docs/task_10d_16_scientific_remediation_progress.md
- docs/task_10d_17_nsclc_hcc_scientific_resolution.md
- docs/task_10d_18_nsclc_estimand_endpoint_decision.md
- docs/task_10d_19_nsclc_feature_generation_report.md
- docs/task_10d_20_nsclc_pairwise_training_dataset_report.md
- docs/task_10d_21_nsclc_primary_source_adjudication.md
- docs/task_10d_22_pdac_scientific_remediation_report.md
- docs/task_10d_23_hnscc_scientific_remediation_report.md
- docs/task_10d_24_hcc_scientific_remediation_report.md

No requested prior report was missing. Later source adjudications and current files were used where earlier reports conflict.

## Evidence and exact current paths

Important current artifacts and code inspected:

- NSCLC normalized matrix and crosswalk: data/processed/nsclc_v2/nsclc_log1p_norm.h5ad; data/processed/nsclc_v2/processing_manifest.json; data/processed/nsclc_v2/specimen_patient_crosswalk.csv.
- NSCLC v2 features and latest comparison package: data/features/nsclc_v2/nsclc_feature_store_v2.json; data/training/nsclc_v2_3/endpoint_assessment.json; data/training/nsclc_v2_3/dataset_schema.json; data/training/nsclc_v2_3/pairwise_comparisons.csv; data/training/nsclc_v2_3/reproducibility.json; data/training/nsclc_v2_3/clinical_program_evidence.csv; data/training/nsclc_v2_3/program_exclusions.csv.
- PDAC artifacts: data/raw/pdac_200k.h5ad; data/processed/experiments/pdac_200k.h5ad; data/processed/experiments/pdac_200k_pca_test.h5ad; data/pdac_200k_report.json; backend/app/services/dataset_metadata.py. No data/precomputed_features_pdac.json, data/processed/pdac_v2/, or PDAC feature store exists.
- HNSCC artifacts: data/processed/hnscc_raw.h5ad; data/processed/hnscc_leiden.h5ad; data/processed/hnscc_leiden_map.csv; data/precomputed_features_hnscc.json. No data/processed/hnscc_v2/ exists.
- HCC artifacts: data/processed/hcc_logcounts.h5ad; data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad; data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad; data/processed/hcc_v2/feature_store.json; data/processed/hcc_v2/artifact_manifest.json; data/processed/hcc_v2/sample_patient_crosswalk.csv; data/processed/hcc_v2/patient_exclusions.csv.
- Clinical records: docs/target_universe/clinical_four_indication_draft_v3.csv.
- Pairwise/training code: ml/data/pairwise.py; ml/training/train_pairwise.py; ml/evaluation/pilot.py.
- Readiness enforcement and application: ml/service/app.py; backend/app/services/ml_service.py; backend/app/services/dataset_metadata.py; backend/app/api/routes/ranking.py; backend/app/api/routes/analysis.py; frontend/src/App.tsx; frontend/src/components/IndicationAvailability.tsx; frontend/src/pages/ModelEvaluation.tsx; frontend/src/pages/TargetAnalysis.tsx; frontend/src/pages/ResearchReports.tsx; frontend/src/services/api.ts.

## Tests and validation

Commands completed during this assessment:

- python -m pytest -q tests/ml/test_ml_api_validation.py tests/ml/test_evaluation.py backend/tests/test_dataset_metadata.py backend/tests/test_feature_store_integration.py — **80 passed, 1 warning**. The warning is scikit-learn’s single-class confusion-matrix test-fixture warning; the test itself passed. No tests were skipped or interrupted in this command.
- npm run test:api — **19 passed**, 0 failed, 0 skipped.
- git diff --check — **passed**. Git printed LF-to-CRLF conversion notices for pre-existing modified files backend/app/services/ml_service.py, ml/service/app.py, and tests/ml/test_ml_api_validation.py; no whitespace errors were reported.
- Current artifact inspection confirmed: NSCLC v2.3 comparison CSV has 0 rows; PDAC feature store is absent; all 9 HNSCC legacy rows miss safety_score; HCC v2 has 9 finite feature rows, 10 explicit patient-pair exclusions, and readiness metadata feature=REVIEW_REQUIRED/training=BLOCKED.
- Model artifact check: models/xgb_pairwise_v1.pkl is absent.

No source code, raw/processed dataset, feature store, checkpoint, clinical label file, model artifact, database, or Docker volume was modified. Only this assessment report was added. Existing uncommitted changes were preserved; no commit or push was made.

## Recommended next task

Before any training discussion, complete a **clinical-endpoint and readiness-contract decision task**:

1. Have the scientific owner choose a prediction unit and endpoint (target-pair efficacy, program maturity, or another explicitly defined estimand) and approve its evidence/cutoff rules. Do not convert phase, approval, or discontinuation into efficacy labels.
2. Reconcile indication-specific eligible program records under that single policy while retaining program identity and repeated-pair structure.
3. Reassess independent comparison-group counts and define group-safe evaluation at the same prediction unit; identify external data if the goal includes generalization.
4. Resolve feature-level review items: NSCLC cell-annotation/normal-proxy interpretation, HCC patient-coverage rule and candidate feature meanings, PDAC sample manifest/annotations/reference, and HNSCC population annotations/safety reference.
5. Update backend/UI readiness metadata from those reviewed artifacts. Only if at least one indication then passes every essential criterion should a separate training task be considered.

Until those decisions and evidence exist, **no indication is scientifically ready for pairwise XGBoost training**.

