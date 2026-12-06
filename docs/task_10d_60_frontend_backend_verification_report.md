# Task 10D.60 — Frontend/Backend Verification Report

## Completed automated checks

| Check | Command | Result |
|---|---|---|
| Frontend production build | `cd frontend && npm run build` | Passed. Vite emitted a bundle-size warning: the minified JavaScript chunk is about 747 kB, over its 500 kB notice threshold. |
| Frontend lint | `cd frontend && npm run lint` | Passed. |
| Frontend API tests | `cd frontend && npm run test:api` | 27 passed, 0 failed. Candidate catalogue status, indication-specific metadata, expression endpoint payload, and error states are covered. |
| Rendered UI tests | `cd frontend && npm run test:ui` | 6 passed, 0 failed. Includes unavailable states, draft-unapproved labels, descriptive target-pair flow, and chart rows preserving missing values. |
| Backend focused tests | `cd backend && python -m pytest -q -m "external_artifact or not external_artifact" tests/test_target_candidates.py tests/test_expression_analysis.py tests/test_dataset_metadata.py` | 53 passed, 0 failed. Includes current external artifacts, four-indication dataset metadata, candidate-route registration/status, NSCLC hash match/mismatch/unreadable behavior, and HCC provenance. |
| Diff whitespace check | `git diff --check` | Passed; Git printed only working-tree LF/CRLF conversion warnings. |

The rendered tests use synthetic response fixtures only to check rendering and missing-value handling. They do not create or persist scientific measurements. The backend external-artifact tests read the existing versioned records; they do not write or regenerate them.

## Data/API checks performed

- Called the dataset metadata service for NSCLC, PDAC, HNSCC and HCC. Each configured checkpoint was `present` and the dataset metadata status was `available`; feature-store readiness remained separately reported.
- Read sample metadata through the existing backed AnnData service for NSCLC and HCC: 58 distinct NSCLC sample IDs and 58 HCC specimen IDs, with 15 distinct source `patientno` labels. These counts are not independent-patient counts.
- Verified the actual NSCLC versioned matrix hash against its processing manifest.
- Existing expression tests verified NSCLC’s 11 patient-group records/21 used of 22 crosswalk specimens and HCC’s 14 matched patient-group records/57 of 58 source specimens. PDAC and HNSCC returned their explicit blocked responses.
- The candidate symbols API’s file reader and FastAPI route registration are covered. The route reports the draft source as unapproved and coverage-unverified; it does not use `DEV_TARGETS`.

## Runtime checks not completed

- `npm run dev` reported Vite ready at `http://127.0.0.1:5174/`, but a separate command-runner `curl` could not connect to the loopback server. A local Uvicorn attempt likewise did not become reachable from the runner. The cause was not established.
- A FastAPI `TestClient` HTTP smoke attempt stalled and was stopped; it is not counted as a pass. Handler tests and OpenAPI route-registration tests passed instead.
- The desktop browser verification was interrupted when the physical Escape key stopped Computer Use. Per the tool instruction, no further browser actions were attempted. Browser console, network panel, responsive layout, and actual button interaction therefore remain unverified.
- Docker Compose was not started and the modified backend image was not rebuilt. The `backend/Dockerfile` copy of the draft catalogue is statically reviewed but not container-runtime verified. Existing `.env` and database startup requirements were not exercised.

The repository’s Vite proxy points `/api` to `VITE_BACKEND_ORIGIN` (default `http://127.0.0.1:8000`). Running the frontend by itself without the backend will show the API connection error; it does not create biological data locally.

## Dataset-state observations

The local backend metadata response reported: NSCLC `208505` cells; PDAC `200000` cells and `27` sample groups; HNSCC `143441` cells and `51` sample groups; HCC `73589` cells. Feature stores were NSCLC `9/9` numerically complete, PDAC unavailable, HNSCC `0/9` complete due to `safety_score`, and HCC `9/9` numerically complete but `review_required` for provenance/population annotations.

These are local artifact/readiness observations, not training eligibility or clinical validation.
