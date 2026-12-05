# PDAC PCA Pending Status Investigation

**Investigation date:** 2026-12-05

**Scope:** Explain why the application shows PCA and clustering as pending after the reported `PDAC_200K_PCA` execution on 2026-12-01. Read-only investigation; no source or scientific artifact was changed.

**Implementation follow-up:** The evidence-based PCA status integration was
subsequently implemented in `backend/app/services/dataset_metadata.py`. The
application now reports PCA as completed only after verifying the recorded
experiment, active-input hash, local output hash, report validations, and HDF5
embedding/variance metadata. Clustering remains pending. This follow-up does
not promote or replace the canonical checkpoint and does not change PDAC ML
readiness.

## Executive finding

At the time of the investigation, the UI status was stale because the backend's PDAC-specific status builder did not consult the PCA execution report or its output artifact. It read the older downsampling report, then hard-coded PCA and clustering as `pending`. The metadata response named `docs/dataset_inventory.md` as the processing status source; that inventory was last updated 2026-11-30 and still said PCA and clustering were pending.

The 2026-12-01 evidence is locally verifiable: `data/processed/experiments/pdac_200k_pca_report.json` records a successful run, its input hash matches the active 200k checkpoint, its output hash matches the local PCA test artifact, and HDF5 inspection confirms `obsm/X_pca` has shape `(200000, 50)`. The test output is a separate artifact and was not promoted over the active checkpoint. It contains PCA output but no clustering output. At investigation time, the application did not distinguish this verified test execution from canonical-checkpoint status because the report/output were not integrated into its stage-status logic.

**Decision:** PCA was successfully executed and can be represented as a verified PCA result for this specific input/output pair. That does not establish that the PCA test artifact is the canonical promoted dataset checkpoint, does not complete clustering, does not validate PDAC biological annotations, and does not change PDAC ML training readiness. No status was changed in this investigation.

## Request and status flow

1. `frontend/src/App.tsx` calls `getDatasetMetadata` when the selected indication changes. Its `Preprocessing` component renders every name in `PROCESSING_LABELS`; missing statuses default to `unverified`. `overviewPipeline` also reads the same `processing_stages` response.
2. `frontend/src/services/api.ts::getDatasetMetadata` requests `/datasets/{indication}`; `backend/app/main.py` mounts the datasets router under `/api`.
3. `backend/app/api/routes/datasets.py::dataset_metadata` calls `backend/app/services/dataset_metadata.py::get_dataset_metadata`.
4. `get_dataset_metadata` reads the file configured in `DATASETS["PDAC"]["metadata_file"]`, currently `data/pdac_200k_report.json`, and calls `_processing_stages("PDAC", metadata)`.
5. At investigation time, `_processing_stages` first checked a `markers` dictionary. The downsampling report had no current PCA result markers, so the function entered its PDAC fallback. That fallback set `hvg_selection` to `completed` when `hvgs_preserved` was nonzero, but unconditionally set `pca` and `clustering` to `pending`. It did not read a separate stage report, examine an AnnData file, or verify artifact hashes.
6. The metadata response then set `processing_status_source` to `docs/dataset_inventory.md` for PDAC. That document explicitly stated its status was as of 2026-11-30 and reported PCA/clustering pending. The frontend displayed that source beside each stage status. The implementation follow-up now reports the PCA report and verified output as sources.

### Relevant files and functions

- `backend/app/services/dataset_metadata.py`
  - `DATASETS["PDAC"]`: identifies the checkpoint and metadata file.
  - `_processing_stages`: maps generic `bspai_*` markers and contains the hard-coded PDAC fallback.
  - `get_dataset_metadata`: selects metadata and returns `processing_stages` and `processing_status_source`.
- `backend/app/api/routes/datasets.py::dataset_metadata`: serves the metadata response.
- `backend/app/main.py`: mounts the route at `/api/datasets/{indication}`.
- `frontend/src/services/api.ts::getDatasetMetadata`: requests the route.
- `frontend/src/App.tsx::Preprocessing` and `overviewPipeline`: render the status/source values.
- `data/pdac_200k_report.json`: downsampling/HVG checkpoint report, created 2026-11-30; its warning says no PCA or clustering had run at that time.
- `docs/dataset_inventory.md`: at investigation time, status was explicitly current as of 2026-11-30 and said PDAC PCA and clustering were pending; it now records the separate verified PCA output and pending clustering.
- `docs/pca_investigation.md`: 2026-11-30 checkpoint status and prepared-but-not-run instructions, also predating the new execution.
- `data/processed/experiments/pdac_200k_pca_report.json`: separate report for the later PCA execution; currently not read by the backend metadata service.

## Expected versus actual artifacts

| Role | Path | Observed state |
|---|---|---|
| Active 200k input checkpoint | `data/processed/experiments/pdac_200k.h5ad` | Exists, 55,712,327 bytes. SHA-256 `0754ff5c2b68fd344740494f31d1d1e4e10b35d5d498c5323e01027fcb137edf`, matching the PCA report's input hash. |
| Backend's PDAC dataset checkpoint | `data/processed/experiments/pdac_200k.h5ad` | This is the same HVG input checkpoint, not the separate PCA result. `DATASETS["PDAC"]["dataset_file"]` points here. |
| Backend's processing metadata | `data/pdac_200k_report.json` | Downsampling/HVG report, not the later PCA report. It records `hvgs_preserved: 2000` and predates PCA. |
| PCA execution report | `data/processed/experiments/pdac_200k_pca_report.json` | Exists. `status: success`; experiment `PDAC_200K_PCA`; timestamp `2026-12-01T17:52:23.998663+00:00`; input 200000×2000; reported output 200000×50; 27 biological samples; 2,000 HVGs; variance-ratio sum `0.34773669252391665` (34.773669%). All seven recorded validation fields are true, including readback. |
| Output path stored in execution report | `/content/drive/MyDrive/BSPAI/output/pdac_200k_pca_test.h5ad` | This is the execution environment's Drive path. That exact path is not present on the local application filesystem. |
| Local PCA output artifact | `data/processed/experiments/pdac_200k_pca_test.h5ad` | Exists, 271,933,342 bytes. Its SHA-256 is `a7ef4c1539207e958fce87d094d800142f43a89162b68a1c77bf76bfb9310e59`, exactly matching the execution report's output hash. HDF5 inspection confirms `obsm/X_pca` shape `(200000, 50)`, `uns/pca`, and 50 variance and variance-ratio entries. |
| Repository-relative `BSPAI/output` path | `BSPAI/output/pdac_200k_pca_test.h5ad` | Does not exist under the repository root. The local processed artifact above is content-identical to the output identified by the recorded SHA-256, but its location differs from the report's remote path. |

The local test output retains `bspai_qc`, `bspai_filtered`, `bspai_normalized`, and `bspai_hvg` entries in `uns`, along with `X_pca`. It does **not** contain a `bspai_pca` marker, `bspai_clustered`, a Leiden field in `obs`, a neighbor graph in `obsp`, or any clustering evidence. The generic metadata marker mapping would look for `bspai_pca`, but the actual PDAC fallback does not inspect the output at all.

## Why the UI remains pending

This is primarily an **incomplete status integration with stale source metadata**, with a path/model distinction contributing:

- Status source is the 2026-11-30 downsampling report/inventory, not the 2026-12-01 PCA report.
- `_processing_stages` originally hard-coded PDAC PCA as pending when metadata lacked a marker map, even if a later PCA report and output existed; this was replaced with the evidence checks described above.
- The separately generated output is named `pdac_200k_pca_test.h5ad`; the configured dataset checkpoint remains `pdac_200k.h5ad`. The application has no stage-output manifest that links the former to the latter by recorded input/output hashes.
- The report's output path points to the remote Drive location, whereas the matching local copy is under `data/processed/experiments/`.

This was not evidence that PCA failed or that the execution metadata was false. It was evidence that the app's status source had not been updated to consume the later run. The implementation now verifies the report and local output.

## QC, filtering, and normalization

The PDAC `_processing_stages` fallback does not require or validate QC, filtering, or normalization before it sets PCA status; it only checks `hvgs_preserved` for the HVG label and then hard-codes PCA and clustering pending. Therefore those earlier stages are not a conditional readiness gate in the code currently responsible for the displayed PCA status.

The local PCA output contains `bspai_qc`, `bspai_filtered`, `bspai_normalized`, and `bspai_hvg` HDF5 `uns` entries. Its paired PCA report records scaling settings (`max_value=10`, `zero_center=true`) and seven successful validation checks. These facts support the reported PCA run, but the report/output do not include the application's expected `bspai_pca` marker. The report explicitly has no clustering validation field; the output has no neighbor graph or cluster labels. Clustering must remain pending/unverified.

## Can the result safely be recognized?

**As a verified PCA execution on the named checkpoint:** yes, based on direct consistency checks performed read-only:

- The current input checkpoint's SHA-256 equals the report's `input_sha256`.
- The local PCA artifact's SHA-256 equals the report's `output_sha256`.
- HDF5 structure contains `obsm/X_pca` with `(200000, 50)` and 50-element PCA variance metadata.
- The execution report records success and all seven validations true.

**As promotion of the canonical checkpoint or completion of the entire PDAC pipeline:** no. The report/output names the result as a PCA test artifact; the active dataset pointer still references the input checkpoint, no clustering evidence exists, and sample/tissue classification, cell annotation, normal-reference, target coverage, and feature-store blockers remain.

The minimal safe UI behavior would label the execution as “PCA completed — verified test output” with the versioned output path, while retaining the active input checkpoint identity and keeping clustering pending. Do not overwrite or silently redirect the canonical checkpoint.

## Recommended fix (implemented after this investigation)

The backend metadata integration consumes the existing execution report and local artifact without rerunning PCA. It reports PCA completed only when the following are checked:

1. Report status is `success`, expected experiment name and input dimensions/component count are present, and all required validation fields are true.
2. The recorded input hash equals the current configured active checkpoint hash.
3. The report's remote output path is resolved through an explicit repository-relative artifact mapping; the mapped file exists and its SHA-256 matches `output_sha256`.
4. The H5AD contains finite `obsm/X_pca` with expected `(n_obs, 50)` shape. The stored report's generic `output_dimensions` should be made unambiguous in a future manifest as the PCA embedding shape rather than the AnnData `X` shape.
5. The metadata/API clearly distinguishes the canonical active checkpoint from the verified PCA test output. No implicit artifact promotion occurs.

Clustering remains pending because no separate clustering artifact and its provenance/validation are present. Feature-generation and model-training readiness remain unchanged.

## Tests required for an approved fix

- Unit test that valid report + matching input hash + matching local output hash + valid PCA embedding returns PCA `completed` with an explicit test-output/source label.
- Negative tests for missing report, `status != success`, any false validation field, wrong input hash, missing output, output hash mismatch, wrong embedding dimensions, or non-finite embedding. Each must remain `pending`/`unverified` and expose a reason; none may infer completion from the report alone.
- A test that the response still points to the canonical `pdac_200k.h5ad` input while separately identifying the PCA output artifact.
- A test that clustering remains `pending` absent separately verified cluster labels/graph and clustering provenance.
- API test for `/api/datasets/PDAC` stage status and processing-evidence source.
- Frontend test confirming the UI distinguishes the completed PCA test output from the canonical checkpoint and does not imply clustering or ML readiness.
- Re-run `backend/tests/test_dataset_metadata.py` and relevant frontend API/build tests after implementation; verify hashes and artifact paths without rerunning PCA.

## Remaining PDAC blockers

Recognizing this PCA execution would only resolve PCA-stage visibility for the specific versioned run. PDAC remains blocked for scientific feature generation and ML training because the reviewed per-sample GEO/tissue/treatment manifest and patient grouping are missing, source cell annotations are not validated, the target-preserving full-gene expression workflow is not validated, no reviewed normal-pancreas reference is available, and no genuine PDAC feature store or defensible clinical pairwise training table exists. PCA does not establish clustering or cell identity.

## Validation performed

- Read `backend/app/services/dataset_metadata.py`, `backend/app/api/routes/datasets.py`, `backend/app/main.py`, `frontend/src/services/api.ts`, `frontend/src/App.tsx`, the PDAC checkpoint report, PCA execution report, dataset inventory, PCA investigation notes, and the focused metadata test.
- Read-only SHA-256 checks: active input matched report input hash; local PCA output matched report output hash.
- Read-only HDF5 structure inspection: confirmed `(200000, 50)` `obsm/X_pca`, PCA metadata, existing preprocessing markers, and absence of cluster/neighbor outputs.
- `python -m pytest -q backend/tests/test_dataset_metadata.py::test_dataset_metrics_are_indication_specific_and_pdac_values_do_not_leak` — **1 passed**. Pytest emitted a cache warning because it could not write `.pytest_cache` in the repository; the test itself passed.
- Implementation follow-up: `python -m pytest -q -p no:cacheprovider backend/tests/test_dataset_metadata.py` — **30 passed**; `python -m py_compile backend/app/services/dataset_metadata.py backend/tests/test_dataset_metadata.py` — **passed**. The regression suite includes verified completion, missing report/input/output, input/output hash mismatch, wrong experiment/input/output association, invalid report/HDF5 dimensions, false validation, and bounded HDF5 reads.
- At the time of the original investigation, Git status could not be read because the supplied project directory had no `.git` worktree metadata (`git status` returned “not a work tree”). The subsequent implementation was limited to metadata code/tests and documentation.
- No PCA, clustering, preprocessing, model training, canonical-checkpoint replacement, or scientific artifact modification was performed.
