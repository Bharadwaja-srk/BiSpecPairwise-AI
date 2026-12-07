# Task 10D.116 — XGBoost Pipeline Audit Evidence (machine-generated)

**Verdict:** `BLOCKED — NO MODEL TRAINED — NO METRICS AVAILABLE`  
**Trained model artifacts in `models/`:** `[]`

## Canonical 11-feature contract

| Indication | Store | Declared order canonical | Rows | Complete | Incomplete | training_ready |
|---|---|---|---|---|---|---|
| NSCLC | `data/features/nsclc_v2/nsclc_feature_store_v2.json` | True | 8 | 8 | 0 | False |
| HCC | `data/processed/hcc_v2/feature_store.json` | True | 9 | 9 | 0 | False |
| HNSCC | `data/precomputed_features_hnscc.json` | True | 9 | 0 | 9 | False |
| PDAC | `data/precomputed_features_pdac.json` | False | 0 | 0 | 0 | None |

## Labels and endpoints

- Candidates: 28
- Accepted: **0**
- Pending review: 20
- Rejected: 8
- Non-null label values: 0
- Endpoint registry: `NONE_APPROVED`

## Patient-level leakage-safe splitting (real 58/44 crosswalk)

- Samples: 58
- Patients: 44
- Connected components: 44
- Components equal patients: True
- CV folds all leakage-free: True
- Train/val/test leakage-free: True
- Patient overlaps across partitions: {'train__validation': [], 'train__test': [], 'validation__test': []}

## Real-artifact training attempt

- Model trained: **False**
- Metrics computed: **False**
- Blocked by: `TrainingReadinessError`
  - G1 (Prediction Unit & Claim Definition): missing scientific-owner prediction unit / regimen attribution rule
  - G2 (Approved Common EndpointDefinition): no scientifically approved EndpointDefinition registered
  - G3 (Positive, Negative, Tie & Inconclusive Curation): requires accepted positive AND negative labels (accepted=0, positive=0, negative=0)
  - G4 (Label Provenance & Scientific Review): label provenance incomplete or unreviewed (provenance_valid=0, accepted=0)
  - G5 (Validated Non-Tied Pairwise Comparisons): comparisons=0; issues=['no EndpointDefinition entries supplied']
  - G6 (Complete & Validated Indication Feature Store): feature store declares training_ready=false; biological validation status blocks training: NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — HUMAN REVIEW PENDING
  - G7 (Multi-Axis Independence Audit): independence_issues=[]; missing_patient_or_study_group=[]; components=0 (< 4)
  - G8 (Leakage-Safe Splits & External Holdout): no independent external evaluation cohort (external_component_ids) designated
  - G10 (Scientific-Owner Training Authorization): written scientific-owner sign-off required before fitting
