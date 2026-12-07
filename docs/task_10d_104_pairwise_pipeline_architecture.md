# Task 10D.104 — Pairwise Pipeline Architecture

**Document date:** 2026-12-07  
**Project:** BiSpecPairwise AI (BSPAI)  
**Status:** **Architecture Specification Only — NOT READY FOR TRAINING (`NO-GO`)**  
**Baseline Data Finding Preserved ([Task 10D.88A](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_88a_pairwise_training_data_availability_audit.md)):** **Zero (`0`) accepted pairwise labels** and **zero (`0`) validated pairwise comparisons** exist in the repository (`INSUFFICIENT DATA FOR SUPERVISED PAIRWISE TRAINING`). No models are trained, no synthetic labels are created, and `models/` contains no trained model artifact.

---

## 1. Purpose and Scope

This document defines the target end-to-end architecture for supervised pairwise target-combination learning in BSPAI, grounded in existing repository infrastructure (`feature_engineering/`, `ml/`, `backend/`, `rag/`) and the scientific/data constraints established in [Task 10D.88A](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_88a_pairwise_training_data_availability_audit.md) and [Task 10D.38](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_38_pairwise_training_feasibility_report.md).

It distinguishes:
1. **Implemented software scaffolding** (feature extraction, strict label/provenance/comparison validators, pairwise difference-vector builder, baseline estimators, XGBoost wrappers, SHAP/gain attribution, and fail-closed HTTP inference).
2. **Unmet scientific and data prerequisites** that currently block model training across all four tumor indications (`NSCLC`, `HCC`, `HNSCC`, `PDAC`).

---

## 2. Proposed Pairwise-Learning Workflow

The architecture enforces strict separation between biological feature computation, clinical/experimental outcome curation, comparison generation, leakage-safe splitting, model fitting, and serving. Upstream gates must pass before any downstream stage executes.

```mermaid
flowchart TD
    G0["Stage 0: Scientific-Owner Governance & EndpointDefinition Registry<br/>(prediction unit, approved endpoint, direction, population, cutoff)"]
    S1["Stage 1: Indication-Scoped Feature Engineering<br/>(feature_engineering/: 11 canonical features + SHA-256 provenance)"]
    S2["Stage 2: Evidence Ingestion & Label Validation<br/>(ml/labels/adapters.py, schema.py, provenance.py:<br/>positive / negative / tie / inconclusive)"]
    S3["Stage 3: Pairwise Comparison Construction<br/>(ml/labels/comparisons.py + ml/data/pairwise.py:<br/>non-tied comparisons, mirrored diff vectors X_i - X_j)"]
    S4["Stage 4: Connected-Component Leakage Audit & Split Plan<br/>(ml/labels/independence.py:<br/>group on pair, program, study, patient, evidence, comparison_id)"]
    S5["Stage 5: Model Fitting & Grouped Evaluation<br/>(ml/training/baselines.py, train_xgboost.py, train_pairwise.py:<br/>inner-fold reference, AUC, concordance, NDCG, MRR, calibration)"]
    S6["Stage 6: Explainability, Bundle Serialization & Fail-Closed Serving<br/>(ml/explainability/feature_importance.py, ml/service/app.py, rag/)"]

    G0 --> S2
    S1 --> S3
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> S6
```

### Stage-by-Stage Responsibilities

| Stage | Repository Modules | Inputs | Outputs | Blocking / Fail-Closed Behavior |
|---|---|---|---|---|
| **Stage 0: Governance & Endpoint Protocol** | `ml/labels/schema.py` (`EndpointDefinition`) | Scientific-owner protocol, estimand & unit rules | Approved `EndpointDefinition` (`scientifically_approved=True`, `approval_reference`) | Absent today (`scientific_endpoint_registry = NONE_APPROVED`). Blocks Stages 2–6. |
| **Stage 1: Biological Feature Engineering** | `feature_engineering/feature_schema.py`, `feature_builder.py`, `provenance.py`, `biological_features/*.py`, `build_feature_store.py`, `nsclc_v2_pipeline.py`, `hcc_v2_pipeline.py` | Validated scRNA-seq matrices, non-PBL tumor/normal tissue masks, KEGG GMT, Gene2Vec `dim_200_iter_9` | Versioned indication-scoped 11-feature stores + SHA-256 manifests (`training_ready=False` until labels attach) | Rejects PBL/blood safety references (`provenance.py`); keeps `NaN` un-imputed (`feature_schema.py`). |
| **Stage 2: Label Validation & Provenance** | `ml/labels/adapters.py`, `schema.py`, `provenance.py` | Dated primary clinical/experimental records (`LabelRecord`) | Validated labels (`ACCEPTED` positive/negative, `UNCERTAIN` tie/inconclusive, `REJECTED` scope exclusions) | `validate_label_provenance` rejects `UNVERIFIED`, missing ISO dates, `EXPRESSION_DERIVED` origin, or missing owner approval. |
| **Stage 3: Pairwise Comparison Construction** | `ml/labels/comparisons.py`, `ml/data/pairwise.py` (`build_pairwise`, `build_pairwise_df`), `ml/data/nsclc_pairwise_dataset.py` | Accepted non-conflicting labels + complete finite feature rows (same `indication`, same `endpoint_name`) | Directional comparisons (`PairwiseComparisonRecord`) + mirrored feature differences $(X_i - X_j, y)$ and $(X_j - X_i, 1-y)$ | Rejects self-pairs, non-finite features, tied labels for ordered training, cross-indication pairs, and unapproved endpoints. |
| **Stage 4: Leakage Audit & Split Planning** | `ml/labels/independence.py` (`audit_independence`); future connected-component splitter replacing pair-only `group_split` | Comparison graph + `study_group_id`, `patient_group_id`, `target_pair`, `evidence_identifier`, `comparison_id` | Disjoint grouped CV folds + pre-designated external evaluation split | Raises on missing group IDs, overlapping train/test entities, or insufficient group count; never falls back to row-level random splits. |
| **Stage 5: Training & Evaluation** | `ml/training/{baselines,train_xgboost,train_pairwise}.py`, `ml/evaluation/{cross_validation,evaluate,metrics,pilot}.py` | Clean finite training difference vectors + grouped CV folds + held-out external set | Evaluated candidate models + per-fold metric tables + error distributions | Currently blocked (`0` comparisons). Legacy `stage_rank` fitting is prohibited as an efficacy surrogate. |
| **Stage 6: Inference, Attribution & RAG** | `ml/prediction/{predict,ranking}.py`, `ml/explainability/feature_importance.py`, `ml/service/app.py`, `backend/app/api/routes/{analysis,ranking}.py`, `rag/` | Validated model bundle (`models/`) + complete indication-matched 11 features | Ranked candidate scores $P(x > \text{reference})$, feature importances, and citation-checked RAG report | `ml/service/app.py` fails closed (`HTTP 503`) while `models/` is empty and indication biological/provenance gates remain blocked. |

---

## 3. Core Architectural Invariants

1. **Indication-Matched Isolation:** Biological features are computed and modeled per tumor indication (`NSCLC`, `HCC`, `HNSCC`, `PDAC`) rather than silently pooling incompatible single-cell feature spaces across tumor types (`ml/training/train_pairwise.py` enforces single-indication training; `ml/data/pairwise.py` scopes comparisons strictly within `indication`).
2. **Separation of Program/Regimen Identity from Target-Pair Identity:** Multiple drugs/trials targeting the same canonical pair (`target1__target2`, e.g., `CTLA4__PDCD1` for `volrustomig` vs `cadonilimab`) are **not** independent target-pair observations and must not be silently collapsed or arbitrarily deduplicated without an approved program-to-pair mapping rule.
3. **Prohibition of Legacy `stage_rank` Surrogates:** Although `ml/data/clinical_stages.py` maps regulatory/trial stages (`0`–`4`), `Task 10D.20` (`data/training/nsclc_v2_3/endpoint_assessment.json`), `Task 10D.37B`, and `Task 10D.88A` establish that development maturity and futility discontinuation cannot serve as clinical efficacy labels. Future training pipelines must replace `stage_rank` with validated `EndpointDefinition`-backed outcomes.
4. **No Silent Imputation or Label Fabrication:** Feature-builder missing values stay `NaN` (`feature_schema.py`), training/inference fail closed on any non-finite feature (`_clean`, `validate_feature_matrix`, `PredictRequest`), missing outcomes stay `null` / `PENDING_REVIEW`, and LLM/RAG layers never alter ML scores or invent evidence.
5. **Fold-Safe Reference Computation:** In `xgboost_pairwise`, scoring a single candidate $x$ uses $P(x > \text{reference})$ by feeding $(x - r)$ to the classifier (`ml/prediction/predict.py`). During cross-validation and model selection, the reference vector $r$ **must be recomputed strictly inside each training fold** (`train_pairwise.py` baseline best-class centroid on training rows only) and never leaked from validation/test rows.

---

## 4. Baseline Model Candidates

All supervised models operate on identical finite feature matrices (difference vectors $\Delta X_{ij} = X_i - X_j \in \mathbb{R}^{11}$ for pairwise models, or single-row $X_i \in \mathbb{R}^{11}$ for pointwise reference baselines) and strictly preserve canonical `FEATURE_ORDER`.

| Candidate Family | Code / Planned Location | Formulation & Role | Reference Parameters in Codebase | Sample-Size / Complexity Caveats |
|---|---|---|---|---|
| **Null / Prior Baselines (Required Control)** | `ml/evaluation/pilot.py` (constant dummy concept) + endpoint-prior baseline | Predicts training-fold majority/prior class or random pair ordering ($0.5$ concordance). Mandatory sanity floor. | Deterministic training-fold prior (no test labels used) | Required on every fold to verify non-trivial signal above label/arm prevalence. |
| **L2 Logistic Regression (Linear Pairwise Baseline)** | `ml/training/baselines.py` (`logreg`) applied to $\Delta X_{ij}$ | Linear probability model $\sigma(w^\top \Delta X_{ij})$; skew-symmetric without bias when trained on mirrored pairs. | `LogisticRegression(C=10.0, max_iter=1000, random_state=seed)` (tune lower `C`, e.g., $0.01$–$1.0$, on small $N$) | **Recommended primary baseline** for small pilot sample sizes ($N < 50$ pairs) due to low variance and direct coefficient interpretability. |
| **Decision Tree (`tree`)** | `ml/training/baselines.py` (`tree`) | Single shallow rule baseline checking single-feature dominance (e.g., `safety_score` or `double_positive` threshold). | `DecisionTreeClassifier(min_samples_leaf=5, max_depth=10, random_state=seed)` | High variance on small grouped folds; constrain depth (`max_depth <= 3`) if $N$ is small. |
| **Random Forest (`rf`)** | `ml/training/baselines.py` (`rf`) | Non-linear bagged tree ensemble baseline. | `RandomForestClassifier(n_estimators=100, random_state=seed, n_jobs=-1)` | Prone to overfitting if effective independent groups $< 20$. |
| **Gradient Boosted Trees (`gbdt`)** | `ml/training/baselines.py` (`gbdt`) | Scikit-learn GBDT comparator without XGBoost regularization extras. | `GradientBoostingClassifier(learning_rate=0.1, n_estimators=100, random_state=seed)` | Reduce tree count / depth via inner-fold validation when sample count is limited. |
| **Pointwise XGBoost (`xgboost_pointwise`)** | `ml/training/train_xgboost.py` | Direct classification on $X_i$ without pairwise difference transform; benchmark to test whether pairwise differencing actually helps. | `learning_rate=0.1`, `n_estimators=100`, `max_depth=10`, `subsample=0.9`, `colsample_bytree=0.9`, `reg_lambda=1.0` | `max_depth=10` is **excessive for small sample regimes**; must be regularized (`max_depth` $2$–$4$, stronger `reg_lambda` / `min_child_weight`) if pilot groups remain small. |
| **Pairwise XGBoost (`xgboost_pairwise`, Primary Candidate)** | `ml/training/train_pairwise.py` | Classifies mirrored difference vectors $(\Delta X_{ij}, y_{ij})$; infers single candidate $x$ via $P(x > r)$ where $r$ is training-fold reference centroid. | `XGBClassifier` with `DEFAULT_PARAMS` in `train_xgboost.py` | Requires inner-fold tuning of depth/regularization and check of **symmetry consistency** ($P(A>B) + P(B>A) \approx 1$) and **transitivity**. |
| **MLP Baseline (`dnn`)** | `ml/training/baselines.py` (`dnn`) | Multi-layer perceptron comparator (`256-128-64-32`, ReLU). | `MLPClassifier(hidden_layer_sizes=(256, 128, 64, 32), max_iter=500, random_state=seed)` | **Unsuitable for small pilot $N$** (tens of thousands of parameters vs tens of groups); keep disabled unless validated independent training samples scale to hundreds/thousands. |

---

## 5. Evaluation Metrics and Reporting Protocol

Metrics are already partially implemented in `ml/evaluation/metrics.py` and `ml/evaluation/evaluate.py`, and must be extended with calibration and uncertainty reporting prior to training:

1. **Primary Pairwise Ranking Metrics:**
   - **Held-out Pairwise Concordance (C-index / Pairwise Accuracy):** Fraction of valid, non-tied held-out comparison pairs $(A, B)$ where the model assigns strictly higher score to the superior pair ($\hat{s}(A) > \hat{s}(B)$ when $A > B$). Directly matches the pairwise ranking objective.
   - **NDCG@K (`ml/evaluation/metrics.py:ndcg`) & MRR (`mrr`):** Reported when an evaluation partition contains ranked candidate lists of size $\ge 3$ per indication/query.
2. **Secondary Discrimination & Probability Calibration Metrics:**
   - **ROC-AUC (`ml/evaluation/metrics.py:roc_auc_safe`):** Computed per fold with explicit `NaN` handling when a test fold contains only one class (never silently imputed or omitted from the fold table).
   - **Accuracy, Precision, Recall, F1, Confusion Matrix (`classification_report_dict`):** Reported at prespecified threshold ($0.5$ for symmetric pairwise probabilities).
   - **Calibration (Brier Score & Log-Loss):** Required before interpreting `prediction_score` as a calibrated confidence probability.
3. **Pairwise Structural Diagnostics (Required):**
   - **Orientation Symmetry Error:** $|P(A>B) - (1 - P(B>A))|$ across held-out comparisons.
   - **Transitivity Violations:** Count/rate of cyclic triples $(A>B, B>C, C>A)$ in predicted rankings.
   - **Arm-Confounding Sensitivity Check:** Report performance after excluding dominant single-arm hubs (e.g., `PDCD1` or `CD274` dominance) to verify the model is not solely memorizing checkpoint arm prevalence.
4. **Reporting Standard:**
   - Always publish a **per-fold table** (fold ID, held-out group IDs, train/test group counts, class balance, concordance, AUC, Brier/log-loss) plus **mean, standard deviation, and bootstrap/exact confidence intervals** across independent groups — never a single pooled headline number.
   - Distinguish **internal grouped cross-validation** from **external independent cohort evaluation** explicitly.

---

## 6. Reproducibility, Determinism, and Serving Integration

- **Determinism:** Fix `RANDOM_SEED=42` via `ml/config.py:seed_everything()`, pin library versions (`python`, `numpy`, `scipy`, `pandas`, `scikit-learn`, `xgboost`, `anndata`), and record dataset/feature-store SHA-256 checksums alongside training parameters in every candidate model artifact.
- **Artifact Bundle Contract:** Any future saved bundle loaded by `ml/prediction/predict.py:load_bundle` and `ml/service/app.py:bundle` must serialize:
  - `model` (fitted estimator with `n_features_in_ == 11`)
  - `features` (exact ordered `FEATURE_ORDER` list)
  - `kind` (`"xgboost_pairwise"`, `"xgboost_pointwise"`, or baseline identifier)
  - `reference` (finite 11-element centroid derived solely from training-fold reference rows for pairwise models)
  - Recommended metadata additions before production: `bundle_version`, `indication`, `endpoint_name`, `endpoint_definition`, `training_dataset_sha256`, `feature_store_sha256`, `random_seed`, and `cv_evaluation_summary`.
- **Fail-Closed Serving (`ml/service/app.py` & `backend/`):**
  - `ml/service/app.py` currently returns `HTTP 503` via `_require_indication_ready` for all four indications (`NSCLC`, `PDAC`, `HNSCC`, `HCC`) and checks `MODEL_PATH` (`models/xgb_pairwise_v1.pkl`, absent).
  - `backend/app/api/routes/ranking.py` and `analysis.py` block incomplete or `review_required` feature stores with `503`.
  - Serving gates must **remain fail-closed** until a model passes every readiness gate in [task_10d_104_pairwise_training_readiness_checklist.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_104_pairwise_training_readiness_checklist.md).
- **RAG Separation (`rag/`):** `POST /api/research` and evidence-grounded RAG report generation remain independent of ML ranking (`rag/prompts/prompt_builder.py` never alters numerical scores and deterministically validates citations).

---

## 7. Architectural & Data Blockers Identified

1. **Zero Validated Labels & Comparisons ([Task 10D.88A](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_88a_pairwise_training_data_availability_audit.md)):** `curated_label_proposal_v1.json` has `0/28` accepted labels (`28/28` null `label_value`) and `data/training/nsclc_v2_3/pairwise_comparisons.csv` has `0` rows (`NO_DEFENSIBLE_PAIRWISE_ENDPOINT`).
2. **Legacy Label Coupling in `ml/training/train_pairwise.py` & `ml/data/pairwise.py`:** `build_pairwise_df` still defaults to `rank_col="stage_rank"` and `train_pairwise_df` indexes `df["stage_rank"]` directly rather than consuming `EndpointDefinition` + `LabelRecord` + `PairwiseComparisonRecord` outputs from `ml/labels/`.
3. **Insufficient Pair-Only Splitting in `ml/data/pairwise.py:group_split` & `ml/evaluation/cross_validation.py`:** `group_split` groups solely by `canonical_pair_id`, which cannot isolate shared `study_group_id`, `patient_group_id`, `program_id`, or `evidence_source` edges audited by `ml/labels/independence.py`.
4. **Incomplete / Unvalidated Feature Stores & Biological Gates:**
   - **NSCLC:** `NOT BIOLOGICALLY VALIDATED` ([Task 10D.84](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_84_nsclc_final_biological_validation_decision.md); [Task 10D.98](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_98_nsclc_remaining_evidence_gap_assessment.md)); `nsclc_feature_store_v2.json` covers only 8 candidate pairs from 11 tumor / 10 paired-normal patients (`tLung` TME, not malignant-only).
   - **HCC:** `PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING` ([Task 10D.103](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_103_hcc_human_review_readiness_report.md)); `hcc_v2/feature_store.json` flagged `review_required` / `training_readiness: blocked` (eligible pairs tie at phase rank 2).
   - **HNSCC:** `PARTIALLY BIOLOGICALLY SUPPORTED — broad-lineage marker support only` ([Task 10D.96](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_96_hnscc_human_review_package_independent_audit.md)); `precomputed_features_hnscc.json` lacks `safety_score` (`NaN` on 9/9 rows) and has unresolved scale/fraction provenance.
   - **PDAC:** Biological/scientific validation out of scope; no validated feature store exists.
5. **No External Evaluation Cohort:** Zero independent, externally sourced outcome-labeled validation pairs exist to test out-of-cohort generalization.
