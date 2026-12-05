# Task 10D.15 — Four-Dataset ML Pipeline Implementation Progress

**Date:** 2026-12-04  
**Scope:** begin implementation from the current repository state while enforcing
the scientific readiness gate in `docs/task_10d_14_four_dataset_training_readiness_gate.md`.

## Executive status

The existing pairwise, feature, ML-service, backend, and React paths were
inspected. A direct-call safety gap was fixed: the ML service previously blocked
PDAC and HNSCC but allowed NSCLC and HCC even though Task 10D.14 marks those
indications `REVIEW_REQUIRED`. The ML service and backend client now fail closed
for all four indications until each passes its current scientific gate.

No data pipeline was run, no feature store was generated, and no model was
trained. The four-indication application remains without a valid production
model. This implementation pass does not authorize training.

## Baseline and repository state

- Repository: `C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise AI main`
- Initial Git state: branch `main` tracking `origin/main`; the sole pre-existing
  working-tree item was untracked
  `docs/task_10d_14_four_dataset_training_readiness_gate.md`. It was preserved.
- Task 10D.10 and Task 10D.11 report files were not present in the repository.
  Available Task 10D.12, 10D.13, and 10D.14 documentation was reviewed.
- `models/xgb_pairwise_v1.pkl` is absent.
- `data/precomputed_features_pdac.json` is absent. Existing NSCLC, HCC, and
  HNSCC stores remain unchanged.
- The current ML service uses strict 11-feature request validation and returns
  structured errors for missing artifacts and incomplete features. The backend
  feature routes already block incomplete or provenance-review-required stores.
- The React overview labels its illustrative charts as demo/illustrative data;
  the model evaluation workflow calls the backend rather than displaying those
  demo charts as evaluation metrics.

## Stage status

| Stage | Status | Findings |
|---|---|---|
| A — Repository and pipeline inspection | **COMPLETE** | Reviewed repository status, documentation, data/feature readiness, pairwise code, model service, backend routing, frontend ML view, and relevant tests. |
| B — Four-dataset preprocessing | **BLOCKED pending scientific inputs** | Existing artifacts were inspected; preprocessing was not rerun. See Task 10D.14 for each dataset's source scale, metadata, annotations, and missing inputs. |
| C — Biological feature engineering | **BLOCKED pending validated inputs** | Existing 11-feature schema and provenance code were inspected. No replacement or new features were generated. NSCLC scale/tissue selectors, HNSCC safety, PDAC input/annotation, and HCC cluster interpretation remain unresolved. |
| D — Pairwise training data | **REVIEW_REQUIRED** | Existing canonical pair ordering, duplicate handling, conflicts, and mirrored comparisons were inspected. Current clinical labels yield only 14 unequal-rank feature-backed comparisons, all NSCLC, and seven consistent pair groups; the NSCLC conflict is excluded. |
| E — Model architecture comparison | **NOT ESTIMABLE** | No indication has validated inputs and independent evaluation groups. Cross-indication pooling is not justified by the current feature/label differences. |
| F — XGBoost training | **NOT RUN** | Task 10D.14 has no `READY` indication. No performance claims or model artifacts were created. |
| G — Evaluation and interpretation | **NOT RUN** | No current model exists; no metrics or SHAP values were calculated. Historical metrics remain unreproduced and are not current results. |
| H — FastAPI integration | **IMPLEMENTED SAFETY FIX** | Direct ML-service and backend-client gates now reject all four indications with dataset-specific 503 codes/messages until readiness is reviewed. Missing models still return `model_unavailable` when the readiness check is isolated. |
| I — React integration | **REVIEWED; NO CODE CHANGE** | Existing evaluation requests use the backend and surface errors. Dashboard demonstration charts are explicitly labeled illustrative. No model is available to display. |
| J — Testing and validation | **PARTIAL** | Focused ML API validation tests pass. Broader backend tests did not finish in the execution window and were interrupted; no result is claimed for them. |

## Changes made

- `ml/service/app.py` — block direct prediction and ranking calls for NSCLC
  and HCC with `feature_provenance_review_required`, and provide dataset-specific
  blockers for all four indications.
- `backend/app/services/ml_service.py` — make the backend ML client enforce the
  same four-indication readiness gate.
- `tests/ml/test_ml_api_validation.py` — cover prediction and ranking blocks for
  all four indications, plus missing-artifact behavior independent of readiness.

No dataset artifacts, feature stores, checkpoints, model files, database state,
Docker volumes, or frontend files were changed. The pre-existing untracked Task
10D.14 report was not edited.

## Validation executed

- `python -m pytest tests/ml/test_ml_api_validation.py -q` — **25 passed**.
- `python -m pytest tests/ml -q` — **81 passed, 1 skipped**; two pre-existing
  warnings (single-class confusion-matrix labels and AnnData index coercion).
- `python -m pytest tests/feature_engineering -q` — **27 passed**.
- `npm run test:api` — **19 passed**.
- Combined focused rerun
  `python -m pytest tests/ml/test_ml_api_validation.py tests/ml/test_pilot_reporting.py -q`
  — **27 passed**.
- `python -m ml.evaluation.pilot` — assembly-only check completed; 18 eligible
  label rows, 10 complete feature attachments, 14 NSCLC unequal-rank
  comparisons, no fitting, and no metrics.
- `git diff --check` — passed (Git emitted only line-ending normalization
  warnings for the three edited files).
- `python -m pytest backend/tests/test_ml_client.py
  backend/tests/test_feature_store_integration.py -q` and then the isolated
  `backend/tests/test_ml_client.py` run — no test output was produced after
  30 seconds in either run; both were interrupted. Their status is **unknown**,
  not passed.

## Dataset gates and remaining work

- **NSCLC — REVIEW_REQUIRED:** settle expression scale, tumor/distant-normal
  handling, population selectors, patient/specimen mapping, feature provenance,
  and the clinical label endpoint before replacing features.
- **PDAC — BLOCKED:** validate sample/tissue/treatment manifest and annotations;
  preserve clinical target genes in a reviewed full-gene expression artifact;
  assess an appropriate normal-pancreas reference before feature generation.
- **HNSCC — BLOCKED:** validate population and sample-fraction annotations and
  PBL exclusions; do not derive `safety_score` from PBL.
- **HCC — REVIEW_REQUIRED:** validate cluster-to-cell identity and the
  specimen-to-patient crosswalk; reconcile the legacy feature lineage.
- **Shared:** define a consistent clinical outcome target and handle conflicts;
  obtain independent evaluation data and design group keys before any model
  selection or training.

The current model artifact remains absent. There are no valid current metrics,
SHAP explanations, or scientific predictions. Do not train until the readiness
report is updated with a `READY` decision and training is explicitly approved.

## Exact next task

Complete scientific curation and provenance remediation against the Task 10D.14
minimum gate. Re-run the read-only readiness audit after those decisions and
artifacts are independently validated. Then request approval for model fitting
only if at least one indication has enough valid independent groups and a
defensible evaluation design.
