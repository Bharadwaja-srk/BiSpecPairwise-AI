# Task 10D.60 — Functional Prototype Implementation Report

## Decision

The existing BSPAI application was extended into a descriptive molecular target-pair prototype. The target-pair page now reads persisted expression measurements and does not call the ML prediction or ranking endpoints. Dataset and feature readiness remain separate in the UI. The implementation and focused tests pass; live browser end-to-end verification remains incomplete.

The approved project direction is treated as exploratory scope only. Task 10D.59’s target and pair approval blockers remain in effect: the displayed 64-gene draft is explicitly unapproved, and indication-specific gene coverage is marked unverified.

## Implemented behavior

- Moved **Target Pair Explorer** into the Workspace navigation and removed its former ML-analysis request. Its two selectors load the 64 unique symbols recorded in `docs/target_universe/target_universe_draft_v3.csv` through `GET /api/target-candidates`.
- The selector and API response state that the universe is pending scientific approval and gene coverage is unverified. Selection is not pair approval. The page calls only `POST /api/expression-analysis`; unsupported pairs and blocked indications retain explicit backend reasons.
- Added patient-group mean-expression charts and, where persisted measurements support it, same-cell RNA co-detection charts. The charts use response records only. Missing values stay absent; no values are filled with zero. These are patient-group summaries, not per-cell distributions or cell-type comparisons.
- The result page shows accession, expression units, group and specimen counts, source artifact provenance, available analyses, and limitations. It distinguishes RNA co-detection from protein co-expression and clinical efficacy or safety.
- The Overview sample metric now uses the backed sample-metadata endpoint for NSCLC and HCC. It calls these source records, not independent patients; HCC records are labelled specimens.
- NSCLC expression output is now served only after checking that the versioned expression matrix’s actual SHA-256 matches its manifest. Read failures return a clear unavailable response; mismatches return a provenance error.
- The legacy `/api/targets` and `/api/targets/{symbol}` routes now read the same draft source and preserve the unapproved status instead of falling back to the development placeholder catalogue or unqualified database entries.
- `backend/Dockerfile` copies the draft CSV into the image because the backend image does not otherwise contain `docs/`; this makes the candidate route available after a backend image rebuild.

## Dataset behavior in the prototype

Backend metadata reports the selected processed checkpoint present for all four indications. Descriptive expression is available only for persisted supported pairs in NSCLC and HCC. PDAC and HNSCC return an unavailable result with their existing scientific blockers; neither gets substituted values. See the [availability and integration report](task_10d_60_dataset_availability_and_integration_report.md) for exact artifacts and counts.

The default target universe remains a draft. No current UI status should be read as clinical ranking, target approval, predicted efficacy, therapeutic preference, protein abundance, or safety.

## Files changed

Backend:

- `backend/app/api/routes/targets.py` — candidate catalogue API and removal of unqualified target fallbacks.
- `backend/app/services/expression_analysis.py` — NSCLC matrix hash/readability validation.
- `backend/Dockerfile` — package the draft catalogue for the backend container.
- `backend/tests/test_target_candidates.py` — candidate source, approval status, missing-source, and compatibility-route tests.
- `backend/tests/test_expression_analysis.py` — matrix hash success, mismatch and unreadable-file cases.

Frontend:

- `frontend/src/App.tsx` — workspace navigation, exploratory descriptions, and source-record metric.
- `frontend/src/App.css` — candidate selector and responsive chart styles.
- `frontend/src/pages/TargetAnalysis.tsx` — route to descriptive pair exploration, with no ML call.
- `frontend/src/pages/ExpressionAnalysis.tsx` — candidate selectors, status, measurements, and charts.
- `frontend/src/services/expressionCharts.ts` — patient-group chart data mapping that preserves missing values.
- `frontend/src/services/api.ts` and `frontend/src/services/api.test.ts` — draft candidate API contract.
- `frontend/src/pages/ExpressionAnalysis.render.test.mjs` — missing-value chart, unavailable-state, and target explorer regressions.

Documentation:

- `docs/task_10d_60_functional_prototype_implementation_report.md`
- `docs/task_10d_60_dataset_availability_and_integration_report.md`
- `docs/task_10d_60_frontend_backend_verification_report.md`
- `docs/task_10d_60_remaining_blockers.md`

## Validation summary

- Frontend build: passed; Vite reported a 747 kB minified JavaScript chunk warning.
- Frontend lint: passed.
- Frontend API tests: 27 passed.
- Frontend rendered UI tests: 6 passed.
- Focused backend dataset, expression, candidate-route and provenance tests: 53 passed.
- `git diff --check`: passed; Git emitted only line-ending conversion warnings.
- The versioned NSCLC expression matrix SHA-256 matched its manifest: `adfd43d6174ea033aec427f2ef5dfae687956ea7e8246f5adc0cac79f56223d1`.

Live browser interaction and the built Docker backend were not verified. The Vite dev server reported ready, but the isolated command runner could not reach its loopback port. A desktop browser check was started and then stopped by the physical Escape key; no further UI actions were taken. The backend image was not rebuilt, and no Docker Compose or database state was changed. Full details are in the [verification report](task_10d_60_frontend_backend_verification_report.md).

## Preservation

No datasets, feature stores, labels, models, database contents, Docker volumes, or scientific artifacts were modified. No model was trained. No commit or push was made. The pre-existing untracked file `tash show --stat --include-untracked stash@{1}` was preserved.
