# Task 10D.127 — XGBoost Pre-Training Engineering Validation

**Marker:** `SYNTHETIC`  
**Generated (UTC):** `2026-12-07T08:33:21.749479+00:00`  
**Metrics label:** **SYNTHETIC ENGINEERING-TEST RESULTS ONLY - NOT BSPAI BIOLOGICAL PERFORMANCE**

## 1. Scope and Boundary

Engineering-only validation of the existing BSPAI XGBoost pairwise pipeline on an isolated SYNTHETIC fixture. No real biological model was trained and no biological performance is claimed.

This report is engineering evidence only. It does not train on real BSPAI records, does not approve any biological endpoint or label, does not alter canonical feature stores or pairwise labels, and does not change any biological classification. Real repository readiness remains `BLOCKED`.

## 2. Reproducible Commands

```powershell
.\.venv\Scripts\python.exe scripts\task_10d_127\run_validation.py
.\.venv\Scripts\python.exe -m pytest tests/ml/test_task_10d_127.py -q
.\.venv\Scripts\python.exe -m pytest tests/ml -q
.\.venv\Scripts\python.exe -m ml.training.train_pairwise --check-repo-readiness
git diff --check
```

## 3. Environment

- Python: `3.14.4`
- Executable: `C:\Users\Bharadwaja\OneDrive\Desktop\BiSpecPairwise AI main\.venv\Scripts\python.exe`
- Platform: `Windows-11-10.0.26300-SP0`
- `numpy`: `2.5.5`
- `pandas`: `3.1.2`
- `scipy`: `1.18.1`
- `scikit-learn`: `1.9.1`
- `xgboost`: `3.4.1`
- `joblib`: `1.6.0`
- `pydantic`: `2.14.4`
- `pytest`: `9.2.0`

## 4. Synthetic Fixture

| Field | Value |
|---|---|
| Indication | `SYNTH_COHORT_10D127` |
| Dataset ID | `SYNTH_DS_10D127` |
| Endpoint | `synthetic_engineering_efficacy_v1` |
| Endpoint approval reference | `SYNTHETIC-ENGINEERING-ONLY-NOT-BIOLOGICAL` (SYNTHETIC ONLY) |
| Connected components | `16` |
| Accepted comparisons | `16` |
| Oriented rows | `32` |
| Fixture fingerprint (SHA-256) | `f380c201f51bb64dd956f9cb1f8fd688d7ec9ce4aaff8be2bfea68b405876eeb` |
| Assembled dataset fingerprint (SHA-256) | `bf3d998dae988b4dfc90472fd6f58857db409d8448b5f39990b95f1aa809f389` |
| All records marked SYNTHETIC | `True` |

Isolation checks:

- `all_labels_synthetic_indication`: `True`
- `all_labels_synthetic_dataset`: `True`
- `all_labels_marked_in_metadata`: `True`
- `all_comparisons_synthetic_id`: `True`
- `all_comparisons_synthetic_endpoint`: `True`
- `feature_store_synthetic_indication`: `True`
- `feature_store_synthetic_dataset`: `True`
- `all_store_rows_have_synthetic_provenance`: `True`
- `endpoint_is_synthetic_named`: `True`
- `endpoint_approval_is_synthetic_only`: `True`

## 5. Pipeline Contract Checks

- Canonical feature count: `11`
- Canonical order matches fixture store: `True`
- All features finite: `True`
- Mirrored rows sum to zero: `True`
- Reversed target activity swap passed: `True`
- `stage_rank` absent from feature order: `True`
- `stage_rank` rejected as target: `True`

## 6. G1–G10 Readiness Gates (Synthetic Run)

Verdict: **`READY`** — all ten gates pass: `True`

| Gate | Name | Status | Details |
|---|---|---|---|
| G1 | Prediction Unit & Claim Definition | PASS | approved unit reference=SYNTHETIC-UNIT-10D127 |
| G2 | Approved Common EndpointDefinition | PASS | endpoint=synthetic_engineering_efficacy_v1 ref=SYNTHETIC-ENGINEERING-ONLY-NOT-BIOLOGICAL |
| G3 | Positive, Negative, Tie & Inconclusive Curation | PASS | accepted=32 (positive=16, negative=16, ties=0, inconclusive=0) |
| G4 | Label Provenance & Scientific Review | PASS | provenance_valid=32/32 |
| G5 | Validated Non-Tied Pairwise Comparisons | PASS | accepted_comparisons=16 (ties_excluded=0) |
| G6 | Complete & Validated Indication Feature Store | PASS | complete_pairs=32 sha256=in-memory |
| G7 | Multi-Axis Independence Audit | PASS | connected_components=16 axes={'target_pair': 32, 'program_id': 32, 'patient_group_id': 16, 'sample_group_id': 32, 'study_group_id': 16, 'evidence_source': 16, 'comparison_id': 16} |
| G8 | Leakage-Safe Splits & External Holdout | PASS | external_components=2, dev_components=14 |
| G9 | Pipeline Contract & Reproducibility | PASS | canonical 11 features verified, config preset=small_sample_regularized, sha256_entries=1 |
| G10 | Scientific-Owner Training Authorization | PASS | authorization_ref=SYNTHETIC-OWNER-AUTH-10D127 |

These gates were evaluated by the existing `check_training_readiness` implementation. No gate was bypassed; omitting authorization or the external cohort returns `BLOCKED` and refuses training.

## 7. Splitting and Leakage Prevention

- Split leakage free: `True`
- Train rows / validation rows / test rows: `20` / `8` / `4`
- Components disjoint across partitions: `True`
- CV folds: `3`; fold components disjoint: `True`
- Mirrored rows share a component: `True`
- Negative leakage probe detected: `True`

## 8. Synthetic Engineering Metrics

**SYNTHETIC ENGINEERING-TEST RESULTS ONLY - NOT BSPAI BIOLOGICAL PERFORMANCE**

| Metric | Value |
|---|---:|
| Held-out ROC-AUC | 1.000000 |
| Held-out concordance | 1.000000 |
| Held-out Brier score | 0.177506 |
| Held-out log loss | 0.546994 |

These numbers describe a synthetic software fixture only. They are not BSPAI biological performance and must not be reported as such.

## 9. Determinism, Prediction, and Artifact Reload

- Metrics reproducible across two runs: `True`
- Predictions reproducible across two runs: `True`
- Prediction score (run 1): `0.442112`
- Model saved outside `models/`: `True`
- Artifact SHA-256 (run 1): `e7b0b6611de09f6df79e9a9370c4616a54d21cfe0d0f5509bd393b2b5e06c858`
- Artifact SHA-256 (run 2): `e7b0b6611de09f6df79e9a9370c4616a54d21cfe0d0f5509bd393b2b5e06c858`
- Artifact bytes identical across runs: `True`
- Reload prediction matches: `True`

## 10. Failure Handling

- Missing/non-finite feature matrix rejected: raised=`True`, type=`ValueError`
- Incomplete feature store detected: incomplete=`1`, training_ready=`False`
- ACCEPTED label without value rejected: raised=`True`, type=`ValidationError`
- REJECTED label without reason rejected: raised=`True`, type=`ValidationError`
- Invalid comparison direction flagged: accepted=`False`, issues=`1`
- Missing prediction feature rejected: raised=`True`, type=`ValueError`

## 11. Real-Data Safety

- Repository readiness verdict: **`BLOCKED`**
- Training authorized: `False`
- Trained model artifacts reported by readiness: `[]`
- Curated accepted labels: `0`
- Non-null curated label values: `0`
- Canonical data hashes unchanged: `True`
- No synthetic marker in canonical data: `True`
- `models/` contains only `.gitkeep`: `True`
- `models/` unchanged before/after: `True`

Repository blockers (unchanged):

- G3/G4: curated_label_proposal_v1.json has 0/28 accepted labels (pending_review=20, rejected=8, non_null_values=0)
- G2: scientific_endpoint_registry = NONE_APPROVED
- G5: C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise AI main/data/training/nsclc_v2_3/pairwise_comparisons.csv has 0 rows (empty_reason=NO_DEFENSIBLE_PAIRWISE_ENDPOINT)
- G6 (NSCLC): feature store declares training_ready=false
- G6 (HCC): feature store training_readiness blocker: blocked: two eligible HCC target-pair groups have equal phase ranks
- G6 (HNSCC): incomplete feature rows (non-finite or missing features): ['CD274__CTLA4', 'CD274__TNFRSF9', 'CTLA4__PDCD1', 'EGFR__LGR5', 'EGFR__MET', 'ERBB2__ERBB3', 'LAG3__PDCD1', 'PDCD1__TIGIT', 'PDCD1__VEGFA']
- G6 (PDAC): feature store absent at C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise AI main/data/precomputed_features_pdac.json
- G7: independence audit flagged missing patient_group_id in 28/28 records, missing study_group_id in 12/28, and 6 repeated (indication, pair) groups
- G8: zero external outcome-labeled evaluation cohorts staged in repository
- G10: no scientific-owner authorization issued; serving gates fail closed (HTTP 503)

## 12. Acceptance Criteria

| Check | Result |
|---|---|
| `synthetic_pipeline_execution_succeeds` | `True` |
| `all_synthetic_gates_g1_g10_pass` | `True` |
| `train_validation_test_partitions_nonempty` | `True` |
| `cross_validation_executes_with_leakage_free_folds` | `True` |
| `prediction_generation_succeeds` | `True` |
| `metrics_reproducible_across_runs` | `True` |
| `predictions_reproducible_across_runs` | `True` |
| `model_saves_and_reloads` | `True` |
| `missing_features_rejected` | `True` |
| `invalid_labels_rejected` | `True` |
| `leakage_detected_and_prevented` | `True` |
| `gates_cannot_be_bypassed` | `True` |
| `real_data_readiness_remains_blocked` | `True` |
| `models_directory_has_no_real_model` | `True` |
| `canonical_data_unchanged` | `True` |
| `stage_rank_not_used_as_target` | `True` |
| `all_records_marked_synthetic` | `True` |
| `all_acceptance_checks_pass` | `True` |

## 13. Limitations

- The fixture is entirely artificial; feature values and labels have no biological meaning.
- All metrics are SYNTHETIC engineering-test results and must not be cited as BSPAI performance.
- The synthetic endpoint approval reference is an engineering placeholder; it does not approve any real endpoint or label.
- Passing G1-G10 on the synthetic fixture proves gate executability, not that real repository evidence is sufficient.
- Real repository readiness remains BLOCKED; no real biological model was trained, saved, or evaluated.
- The synthetic artifact is written to a temporary directory outside models/ and is not a deployable BSPAI model.
- Determinism is asserted for this fixed seed and software environment; other versions may produce different floating-point results.

## 14. Machine-Readable Evidence

Full hashes, gate details, per-fold records, failure probes, and safety snapshots are in `docs/task_10d_127_validation_results.json`.
