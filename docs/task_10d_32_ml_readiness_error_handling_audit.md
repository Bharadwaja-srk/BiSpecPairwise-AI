# Task 10D.32 — ML Readiness Error Handling and Target Analysis UX Audit

**Audit date:** 2026-12-05  
**Scope:** ML readiness error path, descriptive expression analysis independence, four-indication UX, and focused validation.

## Executive decision

The observed HTTP 503 is produced by an explicit ML ranking request against `GET /api/ranking`. The request reaches the backend readiness gate before the ML service is called. It is expected for HCC while provenance review is required. Opening Expression Analysis does not call the ranking or prediction service; its separate endpoint reads persisted patient-level summaries and does not initialize ML.

The older Target Analysis page was also an ML operation: submitting its form calls `POST /api/analyze` for a model prediction and evidence report. Its title could be mistaken for descriptive biology, so the page now identifies itself as **ML TARGET ANALYSIS** and says descriptive measurements are in Expression Analysis. The Model Evaluation page now explains that ranking is an explicit action. ML errors identify the selected indication, its actual blocker, that no result was generated, and the separate descriptive workflow.

The application has no genuine `models/xgb_pairwise_v1.pkl` artifact. Training and evaluation remain gated for all four indications; no readiness restrictions were changed. The overview’s illustrative model scores and synthetic expression trend were removed and replaced by availability messaging and a link to persisted expression results.

## HTTP 503 request trace

The exact message is constructed in `backend/app/api/routes/ranking.py` in the `GET /ranking` handler when a requested feature record has `readiness_status == "review_required"`. It returns HTTP 503 with code `feature_provenance_review_required` and the message `{indication} feature provenance requires review; no ranking was requested.` This branch occurs before `get_ml_service()` and before `ml.rank_candidates(...)`.

The caller is `frontend/src/pages/ModelEvaluation.tsx`: only submitting its form calls `rankTargetPairs(...)`. `frontend/src/services/api.ts` sends that call to `GET /api/ranking` with candidate pairs and the selected indication. Page load itself does not rank or train. Thus, the 503 is an expected refusal of an explicit ranking request while the selected dataset remains under review; the route correctly produces no ranking.

Target Analysis follows a separate explicit ML path: `frontend/src/pages/TargetAnalysis.tsx` submits to `POST /api/analyze`; `backend/app/api/routes/analysis.py` checks completeness and readiness before calling the analysis service. It is not the descriptive expression endpoint.

Expression Analysis follows `frontend/src/pages/ExpressionAnalysis.tsx` → `analyzeExpression` in `frontend/src/services/api.ts` → `POST /api/expression-analysis` → `backend/app/api/routes/expression_analysis.py` → `get_expression_analysis` in `backend/app/services/expression_analysis.py`. The service reads versioned, persisted artifacts only. It does not call ML, rank candidates, train a model, or calculate a new result from source AnnData. Its response can show descriptive measurements while preserving `review_required` status, or return dataset-specific unavailable records.

## Four-indication behavior

| Indication | Descriptive expression | Co-expression | Tumor/reference | Feature store / scientific state | Explicit ML analysis and ranking | Training/evaluation |
|---|---|---|---|---|---|---|
| **NSCLC — GSE131907** | Available for supported persisted pairs; 11 patient groups, 21 of 22 source specimens used and one excluded. | Available where present in the persisted feature artifact. | Not available as a gene-specific matched-normal contrast in the current artifact; a combined safety proxy is not exposed as a substitute. | 9/9 numerical feature rows; scientific provenance and clinical-label policy still require review. | Blocked by provenance/readiness gates; no prediction or ranking is produced. | Blocked. No genuine model artifact; dataset review remains required. |
| **PDAC — GSE205013** | Unavailable; no patient-level values exposed. | Unavailable. | Unavailable. | No validated feature store. The reviewed sample/tissue/treatment manifest, biological annotations, target-preserving preprocessing validation, and normal reference are lacking. | Blocked; no prediction or ranking is produced. | Blocked. |
| **HNSCC — GSE164690** | Unavailable; no patient-level values exposed. | Unavailable. | Unavailable. | 9 rows but 0 complete: `safety_score` is missing. Expression-scale mismatch, cell annotations, and peripheral-blood exclusion remain unresolved. | Blocked; no prediction or ranking is produced. | Blocked. |
| **HCC — GSE156625** | Available for persisted target pairs; 14 source `patientno` groups, 57 of 58 source specimens used and one excluded. | Unavailable: the artifact stores per-target tissue means, not same-cell joint measurements. | Available for supported source-labeled tumor/adjacent-normal groups. These are transcript contrasts, not a safety or efficacy measure. | 9/9 numerical feature rows; population labels and specimen-to-patient provenance still require review. | Blocked by provenance/readiness gates; no prediction or ranking is produced. | Blocked. |

These counts describe the currently persisted analytical outputs and are not an assertion of training-eligible sample size. The NSCLC/HCC descriptive service preserves scientific-review status rather than upgrading dataset readiness. The ML service independently fails closed for every indication: NSCLC/HCC provenance review required, PDAC feature store unavailable, and HNSCC features incomplete/annotation provenance unresolved.

## UX changes

- ML readiness errors are converted to user-facing selected-indication messages in `frontend/src/services/mlReadiness.ts`. For each indication they state the actual blocker, that no model output was generated, and where descriptive analysis is available. Internal readiness codes and backend details are not displayed as the user-facing explanation.
- `frontend/src/pages/TargetAnalysis.tsx` is labeled as an ML prediction-and-evidence action, makes its readiness gate explicit, and offers Expression Analysis as the separate descriptive workflow.
- `frontend/src/pages/ModelEvaluation.tsx` clarifies that ranking is explicit and gated; it includes a notice that no genuine trained model artifact is available. A blocked submission states that no ranking was generated.
- `frontend/src/components/IndicationAvailability.tsx` distinguishes numerical feature-store completeness from ML readiness and removes the internal endpoint error code from its generic failure presentation.
- `frontend/src/App.tsx` no longer displays illustrative model-comparison scores or a fabricated expression trend. It points to persisted Expression Analysis results and displays model unavailability.
- No backend readiness rules, data, feature stores, manifests, labels, model artifacts, or scientific interpretation were changed.

## Changed files for this audit

- `frontend/src/services/mlReadiness.ts` — new user-facing readiness explanation mapping.
- `frontend/src/components/ModelAvailabilityNotice.tsx` — new no-artifact/no-results notice.
- `frontend/src/pages/TargetAnalysis.tsx` — explicit ML labeling and safe readiness error UX.
- `frontend/src/pages/ModelEvaluation.tsx` — explicit ranking behavior and no-model notice.
- `frontend/src/components/IndicationAvailability.tsx` — feature completeness versus ML readiness wording.
- `frontend/src/App.tsx` — removed illustrative model/expression charts and added accurate availability links.
- `frontend/src/services/api.test.ts` — descriptive endpoint separation and indication-specific readiness-message tests.
- `backend/tests/test_expression_analysis.py` — verifies HCC/NSCLC descriptive route does not initialize ML.
- `frontend/src/pages/ModelEvaluation.render.test.mjs` — verifies no invented model results are rendered initially.
- `docs/task_10d_32_ml_readiness_error_handling_audit.md` — this audit.

The working tree already contained extensive changes and untracked artifacts before this audit. They were preserved. No unrelated files were reset or discarded.

## Validation

- `python -m pytest -q backend/tests/test_expression_analysis.py tests/ml/test_ml_api_validation.py backend/tests/test_feature_store_integration.py` — **51 passed**.
- `npm run test:api` — **25 passed**.
- `node --test src/pages/ExpressionAnalysis.render.test.mjs src/pages/ModelEvaluation.render.test.mjs` — **3 passed**.
- `npm run build` — **passed** (TypeScript and Vite production build; 2,211 modules transformed).
- Focused RAG regression suite from this task’s earlier validation: **43 passed**. No RAG code was changed for this audit.
- Python compilation of `backend/tests/test_expression_analysis.py` — **passed**.
- `git diff --check` — **passed**. Git printed line-ending conversion notices for modified files; no whitespace errors were reported.
- `python -m pytest -q backend/tests/test_feature_store_integration.py backend/tests/test_research_route.py` — **interrupted after stalling** during the broader research-route portion. This combined run is not counted as passing. The feature-store integration tests passed separately and in the 51-test run above.
- `docker compose ps` — **not available**: Docker API access was denied for `npipe:////./pipe/dockerDesktopLinuxEngine`. Therefore the live running-container version and in-container UI behavior were not verified. No service was rebuilt or restarted.

## Remaining limitations and next actions

1. Restore Docker Desktop API access, then inspect the running frontend/backend images and reproduce the HCC ranking refusal through the live application. This is required to verify deployed code matches this checkout.
2. Investigate why the broader `backend/tests/test_research_route.py` run stalled; retain its status as unknown until it completes.
3. Keep all ML operations blocked until the existing scientific gates are satisfied. For NSCLC and HCC, resolve provenance and population/endpoint review; for PDAC, validate sample metadata and annotations; for HNSCC, resolve missing safety inputs and annotation/provenance issues.
4. Add descriptive Target Analysis only if requested as a distinct product workflow; the current Target Analysis form is explicitly ML prediction analysis, while Expression Analysis is the descriptive measurement workflow.

## Integrity statement

No model was trained. No predictions, rankings, metrics, or SHAP explanations were generated. No scientific readiness restriction was weakened. No dataset, feature artifact, manifest, label, checkpoint, model artifact, or database content was modified by this audit. No commit or push was made.
