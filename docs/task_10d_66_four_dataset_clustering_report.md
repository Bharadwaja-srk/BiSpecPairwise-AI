# Task 10D.66 — Four-Dataset Cell-Level Clustering Availability and Validation

## Scope

Make genuine cell-level clustering availability and results visible for NSCLC, PDAC,
HNSCC, and HCC without fabricating clusters, metrics, cell types, or scientific PASS
states.

The work separates four distinct claims:

1. **Clustering unavailable** — no valid clustering artifact exists.
2. **Computed but not validated** — labels exist but computational validation is
   incomplete or failing.
3. **Validated computationally** — labels are reproducible/stable under the defined
   computational checks and correctly aligned to the input observations.
4. **Biological interpretation not independently validated** — always reported, for
   every indication, because no independent marker/histology/cell-type validation was
   performed.

Cluster IDs are treated as arbitrary computational assignments throughout. No cluster
is named as a cell type, and no supervised target-pair ranking, synthetic clinical
label, or cross-dataset expression comparison was introduced.

## Inputs and provenance

All inputs were treated as read-only. Canonical AnnData files and source data were not
modified or overwritten. Each indication was clustered independently; no datasets or
expression matrices were merged.

| Indication | Clustering input | Input role | Reuse? |
| --- | --- | --- | --- |
| NSCLC | `data/processed/nsclc.h5ad` (208,505 × 2,000; stored `leiden`) | Canonical checkpoint | Yes |
| HNSCC | `data/processed/hnscc.h5ad` (143,441 × 2,000; stored `leiden`) | Canonical checkpoint | Yes |
| PDAC | `data/processed/experiments/pdac_200k_pca_test.h5ad` (200,000 × 50 PCs) | Verified PCA artifact derived from `pdac_200k.h5ad` | No |
| HCC | `data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad` (73,589 × 50 PCs) | Canonical BSPAI PCA artifact | No |

### Reuse justification

- **NSCLC** already contains 29 stored Leiden assignments and a stored Scanpy neighbor
  graph. Reuse was allowed because the canonical artifact, stored cluster column, graph,
  observation index, and parameter provenance were all present and compatible.
- **HNSCC** already contains 27 stored Leiden assignments and a stored Scanpy neighbor
  graph. Reuse was allowed for the same reasons.
- Reuse did **not** mean trusting the stored labels. Both reused results were rechecked
  by re-running Leiden on the stored graph, by seed perturbation, by a full-graph
  alternate-backend rerun, by a fixed induced-subgraph rerun, and by observation-level
  alignment checks.

### New pipeline justification

- **PDAC**: the canonical `pdac_200k.h5ad` has no PCA, neighbors, or cluster assignments.
  A separate verified PCA artifact (`pdac_200k_pca_test.h5ad`) was used as the
  representation; a new graph and new Leiden labels were computed from it.
- **HCC**: the canonical `hcc_bspai_2000hvg_pca50.h5ad` has no graph or clusters. A new
  graph and new Leiden labels were computed from its 50-component PCA representation.
  The legacy `hcc.h5ad` author Louvain clusters are a different artifact and were **not**
  reused.

## Methods and parameters

Common settings:

| Item | Value |
| --- | --- |
| Representation | `obsm['X_pca']` |
| Neighbor graph | `scanpy.pp.neighbors`, `n_neighbors=15`, `metric='euclidean'`, `random_state=0` |
| Graph transformer | `pynndescent` |
| Clustering | Leiden, `resolution=0.5`, `random_state=0` |
| Same-seed determinism | Repeat the identical run and compare ARI |
| Seed stability | Repeat with `random_state=1` and compare ARI |
| Silhouette | Euclidean silhouette on a fixed 5,000-cell sample of the PCA space |
| Modularity | Weighted modularity of the cluster partition on the neighbor graph |
| Neighbor label agreement | Fraction of graph neighbors sharing the cell's label |
| Sample association | Adjusted mutual information between clusters and `sample_id` |

New PDAC/HCC runs:

| Item | Value |
| --- | --- |
| Leiden implementation | `scanpy.tl.leiden`, `flavor='igraph'` |
| Iterations | `n_iterations=2` |
| Graph direction | `directed=False` |
| Weights | `use_weights=True` |

Reused NSCLC/HNSCC runs:

| Item | Value |
| --- | --- |
| Stored label implementation | Scanpy Leiden (`leidenalg`) |
| Stored `n_iterations` | `-1` (Scanpy default used when labels were created) |
| Stored graph direction | Directed stored connectivities |
| Validation rerun | `igraph` backend with `n_iterations=2`, `directed=False` |

Software stack used by the producer (isolated environment matching the PCA producer):

- Python 3.14.4
- NumPy 2.4.6
- SciPy 1.16.3
- pandas 3.1.2
- AnnData 0.13.4
- Scanpy 1.11.5
- leidenalg 0.12.0
- igraph 1.0.0

A narrow runtime compatibility shim supplied `csr_array.getnnz` because
Scanpy 1.11.5 + SciPy 1.16 otherwise fail on that missing method. It does not alter the
data or clustering algorithm.

## Validation design and status rules

A result is reported as `validated_computational` only when all of the following hold:

- Same-seed determinism ARI ≥ 0.99.
- Seed-stability ARI ≥ 0.60.
- Silhouette and modularity are finite and present.
- The report records a verified neighbor graph.
- Input, canonical-checkpoint, output, and assignment hashes match.
- The label table aligns one-to-one, in order, with the input AnnData observation names.
- The report cluster count/sizes and cell/sample counts match the persisted label table.

Otherwise a present result is `computed_unvalidated`. A missing, unreadable, mismatched,
tampered, or misaligned artifact is `unavailable`.

Biological interpretation is always `not_independently_validated` regardless of the
computational status.

### Reported status

| Indication | Status | Clusters | Cells | Samples | Determinism ARI | Seed ARI | Alternate backend ARI | Subsample label ARI | Silhouette | Modularity | Neighbor agreement | Sample AMI |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| NSCLC | `validated_computational` | 29 | 208,505 | 58 | 1.000 | 0.679 | 0.736 | 0.192 | 0.220 | 0.888 | 0.969 | 0.327 |
| PDAC | `validated_computational` | 30 | 200,000 | 27 | 1.000 | 0.697 | n/a | n/a | 0.131 | 0.898 | 0.950 | 0.421 |
| HNSCC | `validated_computational` | 27 | 143,441 | 51 | 1.000 | 0.770 | 0.850 | 0.476 | 0.183 | 0.883 | 0.960 | 0.331 |
| HCC | `validated_computational` | 21 | 73,589 | 58 | 1.000 | 0.741 | n/a | n/a | -0.001 | 0.869 | 0.938 | 0.337 |

All four results pass the defined computational thresholds. This is **not** a claim that
the clusters are biological cell types.

### Caveats surfaced by the backend

- **HCC**: the sampled silhouette is slightly negative (-0.001). The graph partition is
  stable and reproducible, but clusters overlap in the 50-component PCA space. The
  backend returns this as a caveat while retaining `validated_computational` under the
  defined thresholds.
- **NSCLC**: stored labels agree with a 20,000-cell induced-subgraph Leiden rerun at ARI
  0.192. This is a subsampling-sensitivity diagnostic, not a validation pass or failure.
- **HNSCC**: stored labels agree with the same subsampling diagnostic at ARI 0.476.
- **HCC canonical checkpoint**: the canonical HCC artifact still has no graph or cluster
  assignments. The validated HCC result is a separate experiment, and the canonical
  stage detail remains explicitly unverified regarding clustering.
- **PDAC**: the obs `sample` field is a processing batch; `sample_id` identifies source
  samples. The canonical PDAC checkpoint itself still lacks PCA/neighbors/clusters.

## Artifacts

Generated outputs (deterministic gzip, `mtime=0`, relative paths, content hashes):

| Indication | Report | Labels | Input SHA-256 | Output SHA-256 | Assignment SHA-256 |
| --- | --- | --- | --- | --- | --- |
| NSCLC | `data/processed/experiments/clustering_v1/nsclc_clustering_v1.json` | `data/processed/experiments/clustering_v1/nsclc_clusters_v1.csv.gz` | `99fae24111be4ffa2d6ec6afad80b605186aa9523f703b212dcd276c08aafea0` | `106fe83a6b57d63336f1639a143330f842ed474bc6c0b0efeaa19e5332f29b0f` | `cef2a74ee08436cdb966fb5bf8baeda278e1dff8dca0b8dedb6411b774f245f0` |
| PDAC | `data/processed/experiments/clustering_v1/pdac_clustering_v1.json` | `data/processed/experiments/clustering_v1/pdac_clusters_v1.csv.gz` | `a7ef4c1539207e958fce87d094d800142f43a89162b67a1c77bf76bfb9310e59` | `f9a4a0452ff84d3224de3e7c145b3696f18d6d266ad343e29df0f714146a6fb5` | `ee83d9da55c897db44d484105de1b653765da2882c01f172e1384edcb8046f3d` |
| HNSCC | `data/processed/experiments/clustering_v1/hnscc_clustering_v1.json` | `data/processed/experiments/clustering_v1/hnscc_clusters_v1.csv.gz` | `c88cdfcf945a7e734f2c3a6727e6ac71e52c84becc75f07b342a9a589fc50482` | `55fb94bb84960727869ad9f28bde9c5a807f39bc86cd9faa709c7fb8f3e7ee5a` | `7ae6545715c65d1ef55ed8a0fcc491f3301114b417534e9ad19cc7906a6604f8` |
| HCC | `data/processed/experiments/clustering_v1/hcc_clustering_v1.json` | `data/processed/experiments/clustering_v1/hcc_clusters_v1.csv.gz` | `8bdc4a67af1fa6eb9875fc33c82345bfbd472fab2d941a0aff1196ea4215e56a` | `6d1bc2e3d88b96d901d28db6c035a24765c076fe42c5842774ed4246b650f646` | `4878a1d75cf1bca06fb302e61d40dcc9856f8ef9e683c4b481e05a9be8e73387` |

Each report records the graph, algorithm, parameters, software versions, observation
alignment, cluster sizes, thresholds, failures, and limitations. The label tables have
the exact columns `cell_id,cluster,sample_id` and are checked independently against the
input AnnData observation index by the backend.

## Backend integration

- `backend/app/services/clustering_results.py` validates reports and label tables
  without loading expression matrices. It hashes artifacts, reads only the AnnData obs
  index via `h5py`, streams the label table, verifies hash and one-to-one alignment,
  derives the status, and emits caveats. Results are cached by path/size/mtime.
- `backend/app/services/dataset_metadata.py` exposes the clustering summary and lets a
  **present** report override the fallback clustering stage. Fixtures without reports
  keep their previous pending/unverified behavior via `report_present == false`.
- `backend/app/api/routes/datasets.py` adds
  `GET /api/datasets/{indication}/clustering`.
- Stage labels preserve the distinction between `unavailable`,
  `computed_unvalidated`, and `validated_computational`. Biological interpretation is
  separately labeled and never upgraded.

## Frontend integration

- `frontend/src/services/api.ts` adds `ClusteringSummary`, `getDatasetClustering`, and
  the optional `clustering` field on dataset metadata.
- `frontend/src/services/datasetReadiness.ts` maps the new statuses to explicit labels.
- `frontend/src/App.tsx` shows clustering status, cluster/cell counts, size range, label
  source, algorithm, determinism/stability/silhouette/modularity, artifact paths,
  validation failures, caveats, and the biological-interpretation caveat.
- The Dataset Explorer clustering panel renders only when metadata supplies a clustering
  summary. It never presents cluster IDs as cell types.

## Verification results

Backend:

- `python -m pytest backend/tests -q` → **130 passed, 15 deselected** (57.59 s).
- External clustering validation test (`-m external_artifact`) → **1 passed, 12 deselected**
  (26.84 s).

Frontend:

- `npm run test:api` → **31 passed**.
- `npm run test:ui` → **20 passed**.
- `npm run lint` → **passed** with no findings.
- `npm run build` → **passed** (`tsc -b && vite build`); Vite emitted only the existing
  chunk-size advisory.

Live route checks through `TestClient`:

- `GET /api/datasets/NSCLC/clustering`, `PDAC`, `HNSCC`, `HCC` → **200**,
  `validated_computational` for all four.
- `GET /api/datasets/{indication}` → **200** with `processing_stages.clustering =
  validated_computational` for all four.
- `GET /api/datasets/{indication}/samples` → **200** for all four.
- `GET /api/datasets/PDAC/target-gene-coverage` → **200** (22 of 64 candidate symbols
  available).
- `POST /api/expression-analysis` for HCC `CD274`/`CTLA4` → **200**, `available`,
  `review_required`, 14 patient groups.

Tests added or extended:

- `backend/tests/test_clustering_results.py`: validated summary and hash rechecks,
  missing report, tampered label hash, misaligned cell IDs, assignment-hash mismatch,
  failed-metric downgrade, producer-unvalidated non-upgrade, stage integration, fallback
  when no report exists, route 200/422 behavior, deterministic gzip independence,
  non-positive silhouette as a caveat, and external validation of all four persisted
  reports.
- `backend/tests/test_dataset_metadata.py`: HCC validated-clustering metadata without
  upgrading canonical clustering detail, and computed-unvalidated stage display.
- `frontend/src/services/api.test.ts`: clustering endpoint statuses and preserved
  biological caveat.
- `frontend/src/pages/Readiness.render.test.mjs`: clustering status labels and
  validated/computed distinction.

## Limitations and non-claims

- No independent biological validation of any cluster was performed.
- No cluster-to-cell-type map exists in the repository; cluster IDs remain arbitrary.
- No supervised target-pair ranking, XGBoost, synthetic clinical label, or model training
  was performed.
- No datasets were merged, and no cross-dataset expression comparability is assumed.
- NSCLC/HNSCC subsampling agreement is low; these are sensitivity diagnostics, not
  biological validation.
- HCC silhouette is slightly negative; the graph partition is stable but the PCA-space
  separation is not.
- PDAC uses a separate verified PCA artifact derived from the canonical checkpoint; the
  HCC canonical checkpoint itself is PCA-only. Neither source checkpoint is
  cluster-complete.
- The candidate target catalogue remains **PROPOSED CANDIDATES — NOT APPROVED**.
- Computational validation does not establish target activity, efficacy, safety,
  diagnosis, prognosis, or clinical utility.

## Reproduction

Producer:

```powershell
& "C:\Users\Bharadwaja\AppData\Local\Temp\opencode\cluster_venv\Scripts\python.exe" `
  -u scripts/experiments/four_dataset_clustering_v1.py --indication all
```

Backend:

```powershell
python -m pytest backend/tests -q
python -m pytest backend/tests/test_clustering_results.py -q -m external_artifact
```

Frontend:

```powershell
cd frontend
npm run test:api
npm run test:ui
npm run lint
npm run build
```

## Files changed for this task

Added:

- `scripts/experiments/four_dataset_clustering_v1.py`
- `data/processed/experiments/clustering_v1/{nsclc,pdac,hnscc,hcc}_clustering_v1.json`
- `data/processed/experiments/clustering_v1/{nsclc,pdac,hnscc,hcc}_clusters_v1.csv.gz`
- `backend/app/services/clustering_results.py`
- `backend/tests/test_clustering_results.py`
- `docs/task_10d_66_four_dataset_clustering_report.md`

Modified:

- `backend/app/api/routes/datasets.py`
- `backend/app/services/dataset_metadata.py`
- `backend/tests/test_dataset_metadata.py`
- `frontend/src/services/api.ts`
- `frontend/src/services/datasetReadiness.ts`
- `frontend/src/services/api.test.ts`
- `frontend/src/pages/Readiness.render.test.mjs`
- `frontend/src/App.tsx`

Existing uncommitted task-10D.60 changes and untracked files were preserved. Nothing was
committed or pushed. Canonical AnnData checkpoints were not modified.
