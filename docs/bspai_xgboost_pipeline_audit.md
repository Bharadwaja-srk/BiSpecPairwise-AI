# BSPAI XGBoost Pairwise Pipeline Audit and Engineering Implementation Report

**Date:** 2026-12-07  
**Project:** BiSpecPairwise AI (BSPAI)  
**Architecture Baseline:** Task 10D.104 (`docs/task_10d_104_pairwise_pipeline_architecture.md`, `docs/task_10d_104_pairwise_data_contract.md`, `docs/task_10d_104_pairwise_training_readiness_checklist.md`)  
**Training Decision:** **BLOCKED — ZERO REAL MODEL FITTED** (`0` accepted pairwise labels, `0` validated pairwise comparisons, `NONE_APPROVED` endpoint registry; `models/` contains `.gitkeep` only).

---

## 1. Executive Summary

An end-to-end code audit of `ml/`, `feature_engineering/`, `data/training/`, and `docs/target_universe/` against Task 10D.104 established that while low-level feature formulas, Pydantic label schemas, and fail-closed serving checks (`HTTP 503` in `ml/service/app.py`) existed, **critical supervised-training engineering layers were partial or missing**—most notably a canonical `EndpointDefinition` + `PairwiseComparisonRecord` loader without `stage_rank`, multi-axis connected-component leakage prevention and splitting, validated XGBoost small-$N$ hyperparameter configuration, full calibration/symmetry/transitivity/concordance reporting, and an executable G1–G10 training-readiness gate.

All missing engineering components have now been implemented cleanly across `ml/data/`, `ml/labels/`, `ml/evaluation/`, and `ml/training/`, verified against `pytest` (`tests/ml`: `121 passed`), and tested against the live repository via `python -m ml.training.readiness`.

Live readiness verification confirms that **supervised pairwise XGBoost training on BSPAI repository data remains strictly `BLOCKED`**:
- **`docs/target_universe/curated_label_proposal_v1.json`:** `28` candidate records (`NSCLC`: 15, `HCC`: 6, `HNSCC`: 4, `PDAC`: 3) -> **`0` `ACCEPTED`**, `20` `PENDING_REVIEW`, `8` `REJECTED`, `0/28` non-null `label_value`, `0/28` provenance-valid, `0/28` pairwise-eligible.
- **Endpoint registry:** `scientific_endpoint_registry = "NONE_APPROVED"`; `data/training/nsclc_v2_3/endpoint_assessment.json` records `"NO_DEFENSIBLE_PAIRWISE_ENDPOINT"`.
- **Pairwise comparison dataset (`data/training/nsclc_v2_3/pairwise_comparisons.csv`):** **`0` data rows** (`25` schema header columns, `training_ready: false`).
- **Indications & feature stores:** All four indications remain fail-closed (`NSCLC`: `training_ready=false` & `NOT BIOLOGICALLY VALIDATED`; `HCC`: `training_readiness=blocked` / `review_required`; `HNSCC`: `9/9` incomplete `safety_score=NaN`; `PDAC`: `data/precomputed_features_pdac.json` absent & biological validation out of scope).
- **No `stage_rank` usage, no synthetic biological labels, and no fabricated accuracy were used or written.** `models/` remains empty (`.gitkeep` only).

---

## 2. Component-by-Component Audit Classification

Each of the 9 audited components is classified below on **Baseline Pre-Audit State** (actual executable code inspected prior to this task's edits) and **Post-Implementation Engineering State** (reusing existing `ml/` & `feature_engineering/` modules).

| # | Component | Baseline Audit Classification | Inspected Baseline Code & Exact Gaps | Post-Implementation Status & Modules Delivered |
|---|---|---|---|---|
| **1** | **Pairwise dataset loader** | **PARTIAL** | `ml/data/pairwise.py` (`build_pairwise`, `build_pairwise_df`) defaulted to `rank_col="stage_rank"` and coupled comparisons to pair-level integer ranks; `ml/data/nsclc_pairwise_dataset.py` emitted empty `0`-row package (`data/training/nsclc_v2_3/`); `ml/labels/adapters.py` only emitted unlabelled `LabelRecord`s; no loader consumed validated `EndpointDefinition` + `LabelRecord` (positive/negative/tie/inconclusive) + `PairwiseComparisonRecord` objects into finite mirrored `(X_diff, y)` arrays. | **COMPLETE (Engineered & Tested):** Added `ml/data/pairwise_loader.py` (`load_canonical_pairwise_dataset`, `CanonicalPairwiseDataset`, `inspect_versioned_training_package`, `inspect_curated_label_proposal`) and refactored `ml/data/pairwise.py` (`prohibit_stage_rank`, `build_pairwise_df` defaulting to `"outcome_rank"` and failing closed on `"stage_rank"`). Real training data load remains **BLOCKED** by `0` accepted labels/comparisons. |
| **2** | **Feature generation (canonical 11-feature contract)** | **PARTIAL** | `feature_engineering/feature_schema.py` (`FEATURE_ORDER`), `feature_engineering/feature_builder.py` (`build_features`), `feature_engineering/biological_features/*.py`, and `feature_engineering/build_feature_store.py` computed raw 11 features; `ml/data/pairwise.py:validate_feature_matrix` validated finite matrices; order-sensitive target swapping (`_canonical_feature_values`) lived privately inside `ml/evaluation/pilot.py` and no reusable loader parsed heterogeneous feature-store JSON formats (`nsclc_feature_store_v2.json`, `hcc_v2/feature_store.json`, `precomputed_features_*.json`) + provenance/deltas for `ml/training/`. | **COMPLETE (Engineered & Tested):** Added `ml/data/feature_contract.py` (`align_canonical_pair_features`, `generate_canonical_pair_features` delegating to `build_features`, `compute_feature_delta`, `load_feature_store`, `load_feature_store_dict`, `sha256_file`). Real BSPAI feature stores remain blocked by store-level provenance/missingness gates (G6). |
| **3** | **Provenance & feature-independence checks** | **PARTIAL** | `ml/labels/provenance.py` (`validate_label_provenance`), `ml/labels/comparisons.py` (`validate_pairwise_comparison`, `validate_comparison_collection`), `ml/labels/independence.py` (`audit_independence`), and `feature_engineering/provenance.py` existed, but were **never invoked** inside `ml/training/` or `ml/data/pairwise.py`. `audit_independence` omitted `program_id`/`sample_group_id` axes and only checked `"train"` vs `"test"` overlaps (missing `"validation"` overlaps). | **COMPLETE (Engineered & Tested):** Upgraded `ml/labels/independence.py:audit_independence` to audit `program` and `sample_group` tokens across `"train"`, `"validation"`, and `"test"`; wired provenance, comparison, expression-origin, and store-provenance verification into `ml/data/pairwise_loader.py`, `ml/data/feature_contract.py`, and `ml/training/readiness.py`. |
| **4** | **Patient/sample multi-axis leakage prevention** | **MISSING** | Only post-hoc single-split `audit_independence` existed in `ml/labels/independence.py`, while splitting in `ml/data/pairwise.py:group_split` and `ml/evaluation/cross_validation.py` grouped solely on `canonical_pair_id` (`A__B`). Shared `patient_group_id`, `sample_group_id`, `study_group_id`, `program_id`, `evidence_source`, and cross-comparison shared pair vertices were unlinked. | **COMPLETE (Engineered & Tested):** Implemented Union-Find multi-axis graph grouping across all 7 axes (`target_pair`, `program_id`, `patient_group_id`, `sample_group_id`, `study_group_id`, `evidence_source`, `comparison_id`) + `verify_zero_multi_axis_leakage` in `ml/evaluation/splitting.py` and `multi_axis_group_split` in `ml/data/pairwise.py`. |
| **5** | **Connected-component train/validation/test splitting** | **MISSING** | Only single-axis `GroupKFold` (`ml/data/pairwise.py:group_split` and `ml/evaluation/cross_validation.py:cross_validate`) existed. No connected-component train/val/test splitter, external lock-box component holdout planner, or inner-fold pairwise `reference` recomputation existed. | **COMPLETE (Engineered & Tested):** Implemented `ml/evaluation/splitting.py` (`assign_connected_components`, `connected_component_train_val_test_split`, `connected_component_cv_splits`, `ComponentSplitPlan`) and `ml/evaluation/cross_validation.py:cross_validate_pairwise_dataset` + `compute_fold_reference_vector` (strictly training-fold-only reference calculation). |
| **6** | **XGBoost trainer** | **PARTIAL** | `ml/training/train_xgboost.py` (`make_model`, `train`) wrapped `XGBClassifier` without `stage_rank` checks or config validation; `ml/training/train_pairwise.py` (`train_pairwise_df`) hardcoded `df["stage_rank"]`, bypassed all readiness/leakage gates, computed `reference` only un-folded, and emitted minimal bundles without dataset/store SHA-256 or baseline comparison. | **COMPLETE (Engineered & Tested; Live Training BLOCKED):** Refactored `ml/training/train_xgboost.py` and `ml/training/train_pairwise.py` (`train_pairwise_xgboost`, guarded `train_pairwise_df` rejecting `"stage_rank"` and protected indications `NSCLC`/`HCC`/`HNSCC`/`PDAC`), fitting XGBoost alongside Null Prior and L2 Logistic Regression controls with full bundle provenance. |
| **7** | **Hyperparameter configuration** | **MISSING** | Only an unvalidated dict `DEFAULT_PARAMS` in `ml/training/train_xgboost.py` (`max_depth=10`, `n_jobs=-1`) existed—unsafe for small pilot sample sizes per Task 10D.104 §4 and lacking parameter validation or preset management. | **COMPLETE (Engineered & Tested):** Created `ml/training/config.py` (`XGBoostHyperparameters` with `small_sample_regularized` `max_depth=3, reg_lambda=5.0`, `paper_default` `max_depth=10`, strict domain bounds validation, `check_sample_size_suitability` overfitting warnings, and bundle serialization), wired into `ml/training/train_xgboost.py`. |
| **8** | **Evaluation metrics & reporting** | **PARTIAL** | `ml/evaluation/metrics.py` (`roc_auc_safe`, `classification_report_dict`, `dcg`, `ndcg`, `mrr`) and `ml/evaluation/evaluate.py:evaluate_proba` lacked pairwise concordance, probability calibration (`brier_score`, `log_loss`), orientation symmetry error, transitivity cycle violations, arm-confounding hub sensitivity, null-prior baselines, bootstrap CIs, and structured JSON/Markdown reporting. | **COMPLETE (Engineered & Tested):** Extended `ml/evaluation/metrics.py` (`pairwise_concordance`, `brier_score_safe`, `log_loss_safe`, `orientation_symmetry_error`, `transitivity_violation_rate`, `arm_confounding_sensitivity`, `null_prior_baseline_probs`, `bootstrap_confidence_interval`), updated `ml/evaluation/evaluate.py` (`evaluate_pairwise_predictions`), and created `ml/evaluation/reporting.py` (`summarize_fold_metrics`, `build_pairwise_evaluation_report`, `render_evaluation_markdown`). |
| **9** | **Training-readiness gates** | **BLOCKED / MISSING** | `ml/service/app.py:_require_indication_ready` and `backend/app/api/routes/ranking.py` enforced serving-time `HTTP 503` blocks, and Task 10D.104 documented G1–G10 on paper, but **zero executable training-readiness gate** existed inside `ml/training/` to block model fitting on unready/unapproved BSPAI data. | **COMPLETE (Gate Implemented; Live Verdict BLOCKED):** Implemented `ml/training/readiness.py` (`check_training_readiness` enforcing G1–G10, `TrainingReadinessError`, and live audit CLI `evaluate_repository_readiness` / `python -m ml.training.readiness`). |

---

## 3. Exact Label, Endpoint, and Feature-Store Readiness Audit (Live Repository)

Executed via `python -m ml.training.readiness`:

1. **Overall Repository Verdict:** `BLOCKED` (`training_authorized = false`, `trained_model_artifacts = []`).
2. **Pairwise Label Counts (`docs/target_universe/curated_label_proposal_v1.json`, SHA-256 `6ac5a1f6...`):**
   - `status`: `PROPOSAL_ONLY_NO_ACCEPTED_LABELS`
   - `scientific_endpoint_registry`: `NONE_APPROVED`
   - `candidate_count`: `28` (`NSCLC`: 15, `HCC`: 6, `HNSCC`: 4, `PDAC`: 3)
   - `accepted_count`: **`0`** (`provenance_valid_count = 0`, `pairwise_eligible_count = 0`, `non_null_value_count = 0`)
   - `pending_review_count`: `20`
   - `uncertain_count`: `0`
   - `rejected_count`: `8` (curation scope exclusions, not negative clinical outcomes)
   - Missing linkage IDs: `patient_group_id` null in `28/28`, `study_group_id` missing in `12/28`, `6` repeated `(indication, target_pair)` candidate groups.
3. **NSCLC Versioned Training Package (`data/training/nsclc_v2_3`):**
   - `pairwise_comparisons.csv`: **`0` rows** (`empty_reason = "NO_DEFENSIBLE_PAIRWISE_ENDPOINT"`, `endpoint_decision = "NO_DEFENSIBLE_PAIRWISE_ENDPOINT"`, `training_ready = false`).
4. **Per-Indication Feature Stores & Preserved Biological Statuses:**
   - **NSCLC (`data/features/nsclc_v2/nsclc_feature_store_v2.json`):** `8` pairs numerically complete, `training_ready = false`; biological status preserved as `NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — HUMAN REVIEW PENDING` (Task 10D.84).
   - **HCC (`data/processed/hcc_v2/feature_store.json`):** `9` pairs numerically complete, `feature_readiness = "review_required: patient-level population coverage varies by pair; exclusions are explicit"`, `training_readiness = "blocked: two eligible HCC target-pair groups have equal phase ranks"`; biological status preserved as `PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING` (Task 10D.76 / 10D.103).
   - **HNSCC (`data/precomputed_features_hnscc.json`):** `0/9` complete (`9/9` missing `safety_score` = `NaN`); biological status preserved as `PARTIALLY BIOLOGICALLY SUPPORTED — BROAD-LINEAGE ONLY — HUMAN REVIEW PENDING` (Task 10D.87 / 10D.109).
   - **PDAC (`data/precomputed_features_pdac.json`):** Feature store file **absent**; biological validation out of scope (Task 10D.66).
5. **External Evaluation Cohort & Scientific Sign-Off:** `0` external outcome-labeled evaluation cohorts staged (`G8`); `0` scientific-owner training authorizations issued (`G10`).

---

## 4. Modified and Created Files

- **New ML modules:**
  - `ml/data/feature_contract.py`
  - `ml/data/pairwise_loader.py`
  - `ml/evaluation/splitting.py`
  - `ml/evaluation/reporting.py`
  - `ml/training/config.py`
  - `ml/training/readiness.py`
- **Updated ML modules:**
  - `ml/labels/independence.py`
  - `ml/data/pairwise.py`
  - `ml/evaluation/metrics.py`
  - `ml/evaluation/evaluate.py`
  - `ml/evaluation/cross_validation.py`
  - `ml/training/train_xgboost.py`
  - `ml/training/train_pairwise.py`
- **Updated / New Tests:**
  - `tests/ml/test_ml.py` (replaced synthetic `_synth_df` `stage_rank` usage with `outcome_rank` + explicit rejection test for `stage_rank`)
  - `tests/ml/test_xgboost_pairwise_pipeline.py` (10 unit & live-readiness tests covering all 9 components)
- **Audit Report:**
  - `docs/bspai_xgboost_pipeline_audit.md`

---

## 5. Verification Summary

- `python -m ml.training.readiness`: returned `verdict = "BLOCKED"`, exit code `0`, confirming all active repository blockers (`G2`, `G3`, `G4`, `G5`, `G6`, `G7`, `G8`, `G10`).
- `python -m pytest -v tests/ml`: **`121 passed, 3 warnings in 60.01s`** (includes all 10 new pipeline tests in `tests/ml/test_xgboost_pairwise_pipeline.py` plus all 111 existing `tests/ml/` regression, API validation, label/provenance, and preprocessing tests).
- `python -m pytest -q tests/feature_engineering`: **`51 passed, 5 deselected, 6 warnings in 57.38s`** (`5 deselected` per default `pytest.ini` `addopts = -m "not external_artifact"`).
- `git diff --check`: passed (exit code `0`); pre-existing worktree files (`frontend/src/App.css`, `frontend/src/App.tsx`, prior task files) preserved without commits or pushes.
