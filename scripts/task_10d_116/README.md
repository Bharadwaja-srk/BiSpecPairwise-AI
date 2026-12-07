# Task 10D.116 — XGBoost pipeline audit

Read-only scientific-readiness audit of the Task 10D.104 pairwise XGBoost pipeline.
Nothing here creates labels, imputes missing biology, trains on real data, or writes
`models/`.

## Run

```powershell
$env:PYTHONPATH='.'
python scripts/task_10d_116/audit_xgboost_pipeline.py
```

Outputs:

- `docs/task_10d_116_xgboost_pipeline_audit.json` — machine-readable evidence.
- `docs/task_10d_116_audit_evidence.md` — generated summary.
- Console — captured `TrainingReadinessError` gate report.

## What it checks

1. Module inventory and hashes for the pipeline and isolated legacy modules.
2. Canonical 11-feature contract for NSCLC, HCC, HNSCC, and PDAC stores.
3. Accepted labels, pending/rejected counts, and endpoint registry state.
4. Executable G1–G10 repository readiness gates.
5. Patient-level, multi-axis leakage-safe splitting on the real Task 10D.114
   58-sample / 44-patient NSCLC crosswalk (4-fold CV + train/val/test).
6. A real-artifact training attempt that must be refused by `TrainingReadinessError`.

The generated verdict is `BLOCKED — NO MODEL TRAINED — NO METRICS AVAILABLE` as long
as accepted labels, an approved endpoint, valid feature stores, an external holdout,
and scientific-owner authorization are absent.
