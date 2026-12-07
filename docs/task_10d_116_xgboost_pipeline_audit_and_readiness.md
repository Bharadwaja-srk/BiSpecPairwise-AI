# Task 10D.116 — XGBoost Pipeline Audit and Scientific Readiness

**Document date:** 2026-12-07  
**Project:** BiSpecPairwise AI (BSPAI)  
**Status:** **PIPELINE IMPLEMENTED AND TESTED — REAL TRAINING BLOCKED — NO MODEL TRAINED — NO METRICS EXIST**  
**Architecture reused:** [Task 10D.104](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_104_pairwise_pipeline_architecture.md) (not recreated)  
**Machine evidence:** [`task_10d_116_audit_evidence.md`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_116_audit_evidence.md) · [`task_10d_116_xgboost_pipeline_audit.json`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_116_xgboost_pipeline_audit.json)

> [!IMPORTANT]
> No biological labels were created, no missing biological values were imputed, no model was fitted on real data, and no metrics are reported. `models/` contains only `.gitkeep`. Every number below was produced by executing code against repository artifacts; none is hardcoded.

---

## 1. Scope and Method

The workstream audited the existing executable code before modifying anything, then completed the missing engineering pieces:

1. Inventoried dataset loaders, feature generation, pairwise training, evaluation, and readiness modules.
2. Verified the canonical 11-feature contract against every real feature store.
3. Counted accepted pairwise labels and approved endpoints from the real proposal/registry.
4. Verified the XGBoost training and evaluation components and their fail-closed guards.
5. Implemented and tested patient-level, multi-axis, leakage-safe splitting on the real Task 10D.114 crosswalk (58 samples → 44 patients).
6. Isolated the legacy `stage_rank` target behind explicit legacy-only markers and import guardrails.
7. Re-ran the executable G1–G10 readiness gates and attempted real training, capturing the exact refusal.

No Task 10D.104 artifact or architecture was recreated. Existing worktree changes were preserved; nothing was committed or pushed.

---

## 2. Executable Module Inventory

| Layer | Modules | Status |
|---|---|---|
| Feature schema/builder | `feature_engineering/feature_schema.py`, `feature_engineering/feature_builder.py` | Present; canonical order enforced |
| Data contract / loaders | `ml/data/pairwise.py`, `ml/data/feature_contract.py`, `ml/data/pairwise_loader.py`, `ml/data/datasets.py` | Present; strict validation, no imputation |
| Label governance | `ml/labels/schema.py`, `ml/labels/provenance.py`, `ml/labels/comparisons.py`, `ml/labels/independence.py` | Present; validation-only |
| Leakage/splitting | `ml/evaluation/splitting.py` | Present; 7-axis connected components |
| Evaluation | `ml/evaluation/cross_validation.py`, `ml/evaluation/evaluate.py`, `ml/evaluation/metrics.py`, `ml/evaluation/reporting.py` | Present; grouped CV only |
| Training | `ml/training/config.py`, `ml/training/readiness.py`, `ml/training/train_pairwise.py`, `ml/training/train_xgboost.py` | Present; G1–G10 enforced |
| Prediction | `ml/prediction/predict.py` | Present; no hardcoded scores |
| Legacy analysis (isolated) | `ml/evaluation/pilot.py`, `ml/data/clinical_stages.py`, `ml/data/nsclc_pairwise_dataset.py` | Marked legacy-only; excluded from training imports |

The XGBoost trainer is `train_pairwise_xgboost`, which calls `check_training_readiness` **before** any split or fit, then uses connected-component train/validation/test splitting, grouped cross-validation, held-out evaluation, and a logistic-regression baseline.

---

## 3. Canonical 11-Feature Contract Verification

Canonical order:

`target_activity_1`, `target_activity_2`, `single_ratio_max`, `single_ratio_min`, `double_positive`, `safety_score`, `pathway_similarity`, `pathway_shared_count`, `gene_embedding_similarity`, `gene_embedding_distance`, `pearson_correlation`

| Indication | Store | Declared order canonical | Rows | Complete | Incomplete | `training_ready` |
|---|---|---|---|---|---|---|
| NSCLC | `data/features/nsclc_v2/nsclc_feature_store_v2.json` | **Yes** | 8 | 8 | 0 | `false` |
| HCC | `data/processed/hcc_v2/feature_store.json` | **Yes** | 9 | 9 | 0 | `false` |
| HNSCC | `data/precomputed_features_hnscc.json` | **Yes** | 9 | 0 | 9 | `false` |
| PDAC | `data/precomputed_features_pdac.json` | n/a — store absent | 0 | 0 | 0 | n/a |

Result: **all three existing stores declare the exact canonical 11-feature order**, and NSCLC/HCC rows carry finite values for all 11 features. HNSCC has 9 rows but **0 complete**: every row is missing `safety_score`. PDAC has no feature store at all.

Store-specific blockers reported by `load_feature_store`:

- **NSCLC:** `training_ready=false`; `clinical_labels_attached=false`; biological status **NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — HUMAN REVIEW PENDING**.
- **HCC:** `feature_readiness=review_required` (patient-level population coverage varies by pair) and `training_readiness=blocked: two eligible HCC target-pair groups have equal phase ranks`.
- **HNSCC:** 9/9 rows incomplete due to missing `safety_score`; broad-lineage evidence only.
- **PDAC:** no store; out of scope for biological validation.

---

## 4. Accepted Pairwise Labels and Approved Endpoints

From `docs/target_universe/curated_label_proposal_v1.json` (SHA-256 `6ac5a1f6…c5785bcc5`):

| Metric | Count |
|---|---|
| Candidate labels | 28 |
| **Accepted** | **0** |
| Pending review | 20 |
| Uncertain | 0 |
| Rejected | 8 |
| Non-null label values | **0** |
| Provenance-valid | 0 |
| Pairwise-eligible | 0 |
| Missing `patient_group_id` | 28 / 28 |
| Missing `study_group_id` | 12 / 28 |

Candidate indications: NSCLC 15, HCC 6, HNSCC 4, PDAC 3. The proposal status is `PROPOSAL_ONLY_NO_ACCEPTED_LABELS`; the endpoint registry is **`NONE_APPROVED`**.

The versioned NSCLC package `data/training/nsclc_v2_3` has **0 comparison rows**, `empty_reason=NO_DEFENSIBLE_PAIRWISE_ENDPOINT`, `endpoint_decision=NO_DEFENSIBLE_PAIRWISE_ENDPOINT`, and `training_ready=false`.

---

## 5. Patient-Level, Multi-Axis Leakage-Safe Splitting

Demonstrated on the real Task 10D.114 crosswalk (`docs/task_10d_114_nsclc_patient_crosswalk.csv`, SHA-256 verified):

| Property | Result |
|---|---|
| Samples | 58 |
| Unique patients | 44 |
| Connected components (patient axis) | **44** |
| Components equal patients | **Yes** |
| Patients contributing 2 samples | 14 |
| 4-fold grouped CV patient overlap | **0 in every fold** |
| Train/validation/test patient overlap | **0 across all three pairs** |
| CV partitions (train/test samples) | 43/15, 43/15, 44/14, 44/14 |
| Train/validation/test samples | 37 / 11 / 10 |
| Zero multi-axis leakage verifier | **Passed** |

Additional negative control: attaching the shared study token `GSE131907` to every sample correctly collapses the cohort to **1 component**, proving the multi-axis union genuinely treats shared evidence sources as leakage edges rather than silently splitting rows.

Implementation guarantees:

- Splits are made only over connected components across `target_pair`, `program_id`, `patient_group_id`, `sample_group_id`, `study_group_id`, `evidence_source`, and `comparison_id`.
- `connected_component_cv_splits` raises on fewer than 2 components, on a fold count exceeding components, and on a single-class training fold; it never falls back to row-level splits.
- `connected_component_train_val_test_split` raises rather than producing an empty or leakage-bearing partition.

---

## 6. Legacy `stage_rank` Isolation

`stage_rank` is retained only for historical pilot analysis. It is now explicitly marked:

- `ml/evaluation/pilot.py` and `ml/data/clinical_stages.py` carry `LEGACY_STAGE_RANK_TARGET = True` plus a legacy-only warning in the module docstring.
- `prohibit_stage_rank` rejects `stage_rank` (case/whitespace-insensitive) as a training or evaluation target.
- A new test proves that every training/readiness/splitting/evaluation module imports neither `pilot` nor `clinical_stages`, and that legitimate targets such as `label_value` remain accepted.
- `train_pairwise_df` continues to reject protected indications (`NSCLC`, `HCC`, `HNSCC`, `PDAC`) from direct dataframe fitting.

---

## 7. Real-Artifact Training Attempt

The audit built a dataset exclusively from real artifacts: the 28 curated label records (filtered to the 15 NSCLC records by the loader), **no** `EndpointDefinition` (registry `NONE_APPROVED`), **no** comparisons, and the real NSCLC feature store. It then called `train_pairwise_xgboost`.

| Outcome | Value |
|---|---|
| Labels loaded (NSCLC) | 15 |
| Accepted labels | **0** |
| Accepted comparisons | **0** |
| Oriented training rows | **0** |
| Model trained | **False** |
| Metrics computed | **False** |
| Exception | **`TrainingReadinessError`** |
| Readiness verdict | **BLOCKED** |

Gate outcome:

| Gate | Status | Reason |
|---|---|---|
| G1 Prediction Unit & Claim | **BLOCKED** | No scientific-owner prediction unit / regimen attribution rule |
| G2 Approved EndpointDefinition | **BLOCKED** | No scientifically approved endpoint registered |
| G3 Positive/Negative/Tie Curation | **BLOCKED** | Accepted=0, positive=0, negative=0 |
| G4 Label Provenance & Review | **BLOCKED** | Provenance-valid=0, accepted=0 |
| G5 Validated Comparisons | **BLOCKED** | 0 comparisons; no endpoint definitions supplied |
| G6 Validated Feature Store | **BLOCKED** | `training_ready=false` + biological status blocks training |
| G7 Multi-Axis Independence | **BLOCKED** | 0 connected components (< 4 required) |
| G8 Leakage-Safe Splits & External Holdout | **BLOCKED** | No independent external evaluation cohort designated |
| G9 Pipeline Contract & Reproducibility | **PASS** | Canonical 11 features verified; seed/config recorded |
| G10 Scientific-Owner Authorization | **BLOCKED** | Written sign-off required before fitting |

Only **G9** passes. The trainer correctly refuses to fit, so there is no held-out score, no cross-validated score, no baseline comparison, and no model artifact.

---

## 8. Exact Remaining Blockers

Training cannot proceed until all of the following are resolved with auditable artifacts:

1. **G1 — Prediction unit and claim:** scientific owner must define the prediction unit, regimen attribution rule, and claim language.
2. **G2 — Endpoint:** a common `EndpointDefinition` must be registered with `scientifically_approved=true` and an approval reference.
3. **G3 — Labels:** at least one accepted positive and one accepted negative label must exist (currently 0 accepted of 28 candidates; 0 non-null values).
4. **G4 — Provenance/review:** every accepted label must pass provenance validation and qualified human scientific review.
5. **G5 — Comparisons:** validated non-tied pairwise comparisons must be produced (currently 0 rows).
6. **G6 — Feature store:** the indication store must declare `training_ready=true`, carry no provenance issues, and have an approved biological-validation status. NSCLC remains **NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — HUMAN REVIEW PENDING**; HCC remains phase-rank-tied and review-required; HNSCC is missing `safety_score` on all 9 rows; PDAC has no store.
7. **G7 — Independence:** accepted labels need `patient_group_id` and `study_group_id` (currently 28/28 and 12/28 missing), and at least four independent connected components must exist.
8. **G8 — External holdout:** a pre-designated, independent, outcome-labeled external cohort must be licensed and staged.
9. **G10 — Authorization:** written scientific-owner training authorization must be issued.

Authoritative scientific decisions are preserved: NSCLC **NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED**; HCC/HNSCC **PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING**; qualified human review remains **HUMAN SCIENTIFIC REVIEW PENDING**.

---

## 9. Verification Evidence

| Check | Result |
|---|---|
| `python -m pytest tests/ml -q` | **143 passed** (80.46 s) |
| New patient-level splitting tests | **included and passing** |
| New `stage_rank` isolation tests | **included and passing** |
| `git diff --check` | clean (exit 0) |
| `models/` contents | only `.gitkeep` |
| Repository readiness verdict | `BLOCKED`, `training_authorized=false`, `trained_model_artifacts=[]` |

### Files added in Task 10D.116

- `scripts/task_10d_116/audit_xgboost_pipeline.py` — reproducible audit/evidence run.
- `tests/ml/test_patient_level_splitting.py` — real 58/44 patient-level multi-axis split proof.
- `tests/ml/test_stage_rank_isolation.py` — legacy target isolation and import guardrails.
- `docs/task_10d_116_xgboost_pipeline_audit.json` — machine-readable evidence.
- `docs/task_10d_116_audit_evidence.md` — machine-generated evidence summary.
- `docs/task_10d_116_xgboost_pipeline_audit_and_readiness.md` — this report.

All changes remain uncommitted. No model artifact was written.

---

## 10. Conclusion

The pairwise XGBoost pipeline is **implemented, guarded, and tested**, including patient-level leakage-safe splitting proven on the real 58-sample/44-patient crosswalk. Real training is **strictly blocked by missing biological labels, an unapproved endpoint, incomplete provenance/independence metadata, biologically unvalidated feature stores, no external holdout, and no scientific-owner authorization**.

**No model was trained. No metrics exist. No accuracy is claimed.**
