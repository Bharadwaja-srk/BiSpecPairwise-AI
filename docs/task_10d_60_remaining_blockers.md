# Task 10D.60 — Remaining Blockers

## Product/runtime blockers

1. **Live browser verification is still required.** The production build, lint, API contract tests, and rendered tests pass, but a browser session did not complete. Recheck navigation, target selects, loading/errors, charts, and indication switching with the backend running. The desktop browser check stopped on Escape and was not resumed.
2. **Rebuild the backend image before using the new candidate API in Docker.** The backend image now copies `docs/target_universe/target_universe_draft_v3.csv`, but no Docker build or Compose run was performed. The repo’s Compose setup requires its configured `.env` values and supporting services.
3. **No live end-to-end API request passed in this task.** Direct backend handlers, route registration, API contract tests and artifact tests passed. Uvicorn/loopback verification was unavailable in the command runner; a FastAPI `TestClient` attempt stalled. Verify a real HTTP path when the local runtime is accessible.

## Scientific/data blockers

1. **Target registry and pair approvals remain absent.** Task 10D.59 recorded no scientific-owner, indication-specific reviewer, or target-pair approval evidence. Task 10D.60’s approved exploratory direction does not approve each target or pair. The interface explicitly labels all 64 draft symbols as proposed and leaves coverage unverified.
2. **Fresh gene-coverage verification is still needed** for an approved target set against exact versioned artifacts. Do not infer coverage from the draft CSV or legacy feature rows.
3. **NSCLC remains `REVIEW_REQUIRED`.** Available values summarize the broad source-labeled `tLung` population, not a validated malignant-cell subset. The patient artifact does not expose separate gene-specific matched-normal means; its combined safety proxy is not reused. RNA co-detection is not protein co-expression.
4. **HCC remains `REVIEW_REQUIRED`.** The persisted results use source tissue groups without validated lineage annotations. Same-cell co-detection is unavailable. Adjacent-normal contrasts do not establish safety or therapeutic window.
5. **PDAC remains blocked for expression analysis.** The 200,000 × 2,000 checkpoint and PCA result do not resolve specimen origin, patient linkage, treatment metadata, or cell annotations. No PDAC feature store or normal-pancreas reference is available.
6. **HNSCC remains blocked for expression analysis.** The active feature store is missing `safety_score`; expression scale, cell annotations, and PBL-versus-head-and-neck tissue distinctions remain unresolved.
7. **Cell-type comparisons and per-cell expression distributions are not available in the returned patient-level artifacts.** Charts therefore show persisted patient-group means and supported co-detection fractions only. They do not invent cell-type or per-cell data.
8. **No trained model is available.** No predictions, clinical rankings, performance metrics, SHAP values, or training behavior were added.

## Recommended next steps

1. Rebuild and run the backend with the existing Docker configuration, then start the frontend with `VITE_BACKEND_ORIGIN` pointing to that backend. Check actual HTTP responses and interact with the page in a browser.
2. Obtain and record scientific-owner and indication-specific reviewer decisions for targets and pairs. Only then create an approved versioned registry and run exact-artifact gene-coverage verification.
3. Continue descriptive analyses only for the indications and persisted measures that pass their own scientific review. Resolve PDAC/HNSCC source and annotation gaps separately; do not promote them based on checkpoint presence.

## Worktree preservation

No datasets, feature stores, labels, model artifacts, databases, or Docker volumes were modified. No commit or push was made. The pre-existing untracked file `tash show --stat --include-untracked stash@{1}` remains untouched.
