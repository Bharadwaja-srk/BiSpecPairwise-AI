# PDAC 200k Clustering Readiness Audit

**Audit scope:** static and read-only investigation of the 200,000-cell PDAC PCA artifact and the clustering path. Clustering was not run.

## Executive summary

The December 1, 2026 PCA result is present as a separate test artifact, linked by its recorded hashes to the active 200,000-cell checkpoint. It contains `X_pca` with 50 components but has no neighbor graph or cluster assignments. The active checkpoint itself has neither PCA nor clustering markers. Therefore, the existing evidence supports PCA completion only; it does not support clustering completion.

The current `cluster()` implementation would, under the user-provided Scanpy 1.11.5 runtime, build a 15-neighbor graph from the existing 50-PC representation using Scanpy's automatic PyNNDescent path, Euclidean distance, and UMAP connectivities. It would then try Leiden at resolution 0.5 and silently run Louvain after *any* Leiden exception. That fallback can conceal configuration, graph, resource, or implementation failures and can make the saved result's algorithm ambiguous. The function sets a boolean `bspai_clustered` marker without recording or validating the result. A boolean marker alone is not sufficient evidence for backend completion.

The 27 `sample_id` values are available for a future cluster-by-sample composition audit; their cell counts range from 1,810 to 21,594, totaling 200,000. The separate `sample` field has just three values and is documented in the checkpoint report as processing batches, so it must not be used as biological sample identity. These sample IDs do not, by themselves, establish verified patient independence or validated cell types.

**Decision:** the PCA artifact is a reasonable input for a separately controlled clustering experiment, provided it is read-only as input and all output goes to a new versioned artifact. The project is **not ready to report clustering as completed**, and the available resource evidence does not establish that a 200,000-cell run will fit safely under the current container limit. This audit does not authorize or execute that experiment.

## Verified evidence

| Evidence | Finding | Source |
|---|---|---|
| Active checkpoint | `data/processed/experiments/pdac_200k.h5ad`; 200,000 cells × 2,000 HVGs; 27 biological sample IDs; preprocessing markers through `bspai_hvg`; no PCA or clustering marker | `data/pdac_200k_report.json`; H5AD metadata inspected read-only |
| PCA artifact | `data/processed/experiments/pdac_200k_pca_test.h5ad`; `obsm['X_pca']` is 200,000 × 50; no neighbor graph in `obsp`; no `leiden`/`louvain` observation labels; no `bspai_clustered` marker | H5AD structure inspected read-only; SHA256 recorded as `a7ef4c1539207e958fce87d094d800142f43a89162b67a1c77bf76bfb9310e59` |
| PCA execution report | Status success; experiment `PDAC_200K_PCA`; input hash matches the active checkpoint, output hash matches the PCA artifact; Scanpy 1.11.5; 50 PCs; reported cumulative variance ratio `0.34773669252391665`; recorded validation flags passed | `data/processed/experiments/pdac_200k_pca_report.json` |
| Sample metadata | 27 `sample_id` categories, total 200,000 cells, each present; count range 1,810–21,594. `obs['sample']` contains three processing-batch labels, not the biological sample IDs | `data/processed/experiments/pdac_200k.h5ad`; `data/pdac_200k_report.json` |
| Backend status | PDAC PCA status is artifact-validated; clustering is explicitly hardcoded to `pending` because no separately verified PDAC clustering artifact is recorded | `backend/app/services/dataset_metadata.py`, `_processing_stages()` |
| Existing runbook | Records a 5,000-cell diagnostic cluster at 38 seconds and 0.68 GB RSS; an 89,000-cell staged smoke run reached PASS; also records a historical full-scale memory problem and a projected 8–10 GB for a different 308,181-cell workflow | `docs/docker_data_runbook.md`, “PCA diagnostic evidence” and PDAC sections |

The PCA artifact file is not the canonical checkpoint and is not a clustering artifact. Do not modify either existing artifact in a future experiment.

## Pipeline and code findings

### Pipeline stages and skip behavior

`feature_engineering/preprocessing/pipeline.py` defines `PreprocessConfig` with `n_pcs=50`, `resolution=0.5`, and no configured neighbor count. `cluster()` calls `sc.pp.neighbors(adata)` with no arguments, then `sc.tl.leiden(..., resolution=0.5, key_added=key)` where the default `key` is `leiden`. On any exception it calls Louvain with the same resolution and output key. It then sets `adata.uns['bspai_clustered'] = True`.

`run_pipeline()` skips each stage whenever its `adata.uns['bspai_<stage>']` value is truthy. `feature_engineering/preprocessing/run_10x_dataset.py` uses the same marker-based skip pattern, writes stage checkpoints, and writes a final output. Consequently, an unverified or stale boolean marker can skip work, while the marker itself does not establish graph validity, label completeness, algorithm identity, or input identity. Its QC summary also counts `obs['sample']`; for PDAC this is the three processing batches and not the 27 biological samples.

There is an additional resume hazard for this specific artifact: the PCA report records success and the file contains `X_pca`, but the PCA H5AD does not contain `uns['bspai_pca']`. Feeding that PCA file to `run_pipeline()` or the runner's `--resume-stage` path would therefore not be a cluster-only continuation: the marker loop would call `run_pca()` again before `cluster()`. Do not set the missing marker by hand to bypass that stage. A future cluster-only experiment must call the clustering stage directly on the validated PCA input (or use a purpose-built, validated resume mechanism) and write to a new output. No such runner/code change was made in this audit.

### Effective Scanpy 1.11.5 neighbor settings

The call is parameterless, so the effective values below follow the Scanpy 1.11.5 API defaults and implementation. This is a source-level determination, not an execution trace from the live container.

| Parameter | Effective value / interpretation |
|---|---|
| `n_neighbors` | `15` |
| `n_pcs` | `None` passed to Scanpy |
| `use_rep` | `None`; automatic representation selection |
| Representation chosen | `X_pca`, 50 dimensions: the object has 2,000 variables, more than `sc.settings.N_PCS=50`, and already has `X_pca` |
| `knn` | `True` |
| `method` | `'umap'`; this selects the connectivity construction, not the nearest-neighbor search implementation |
| `transformer` | `None`; for 200,000 observations, Scanpy does not take its small-data exact KNN shortcut and selects `pynndescent.PyNNDescentTransformer` |
| Distance | `metric='euclidean'`; `metric_kwds={}` |
| Neighbor search seed | `random_state=0` |
| PyNNDescent tree / iteration settings | `n_trees=27`; `n_iters=18`, from Scanpy's 1.11.5 formulas for 200,000 observations |
| Worker count | Passed as `sc.settings.n_jobs`; the configured runtime value was not independently accessible in this audit |

Scanpy's 1.11.5 source documents the transformer decision and computes `n_trees` and `n_iters` from observation count. See the [tagged Scanpy neighbor implementation](https://github.com/scverse/scanpy/blob/1.11.5/src/scanpy/neighbors/__init__.py) and [neighbor API documentation](https://scanpy.readthedocs.io/en/1.11.x/api/generated/scanpy.pp.neighbors.html).

For the first Leiden call, Scanpy 1.11.5 defaults include `flavor='leidenalg'`, `directed=None` (directed for the Leidenalg flavor), `use_weights=True`, `n_iterations=-1`, and `random_state=0`; the pipeline overrides only `resolution=0.5` and `key_added='leiden'`. If fallback Louvain runs, Scanpy defaults include `flavor='vtraag'`, `directed=True`, `use_weights=False`, and `random_state=0`; the pipeline passes resolution 0.5 and the same `key_added='leiden'`. Thus fallback is not merely a second implementation of identical configured behavior. Refer to the [tagged Leiden source](https://github.com/scverse/scanpy/blob/1.11.5/src/scanpy/tools/_leiden.py), [tagged Louvain source](https://github.com/scverse/scanpy/blob/1.11.5/src/scanpy/tools/_louvain.py), and [Scanpy 1.11.x release notes](https://scanpy.readthedocs.io/en/1.11.x/release-notes/index.html).

### Broad exception fallback risk

`except Exception` catches much more than an absent optional Leiden dependency. It may also catch invalid graph/state, incompatible arguments, implementation defects, and resource failures such as `MemoryError`. It then attempts another algorithm without recording that the algorithm changed. If fallback succeeds, `bspai_clustered=True` gives no indication that Leiden failed or that Louvain produced the labels. A safe future implementation should select and record one method explicitly, or limit fallback to a narrowly identified dependency-import failure before any result is written; unrelated failures should stop the run. Successful completion should be based on checked output and provenance, not the marker alone.

## Dependency and runtime audit

The repository's root `requirements-ml.txt` uses lower bounds (`scanpy>=1.9`, `anndata>=0.10`, `leidenalg>=0.9`) rather than pinning the clustering environment. The user-provided runtime inventory reports Python 3.11, Scanpy 1.11.5, AnnData 0.12.19, leidenalg 0.12.0, igraph 1.0.0, and PyNNDescent 0.8.0, with `sc.settings.N_PCS=50`. I did not independently inspect the running container during this audit: `docker ps` failed with a Docker Desktop named-pipe permission error. Therefore its live package state, actual `n_jobs`, and available memory at execution time remain unverified here.

## Sample composition check plan

The existing `sample_id` categorical has 27 values. The inspected checkpoint counts are:

- Minimum: 1,810 cells in `GSM6204117_P09`.
- Maximum: 21,594 cells in `GSM6204111_P03`.
- Sum: 200,000 cells.
- All 27 sample IDs present.

After a versioned result exists, calculate a cluster × `sample_id` count table and row/column proportions from the output labels. Report per-cluster sample contributions, per-sample cluster proportions, and whether clusters are dominated by one library/sample. Inspect those patterns alongside the source sample crosswalk. Do not use `obs['sample']` for this analysis; the checkpoint report identifies it as three processing batches. Do not call the 27 IDs independent patients unless their biological identities are verified from source metadata.

## Resource assessment

**User-provided current constraints:** Docker memory limit 11.68 GiB and Windows physical RAM 15.64 GB. These are not fresh measurements from this audit; access to the running Docker daemon was denied. The PCA artifact is available inside the container according to the user-provided evidence.

**Recorded measurements in project documentation:** the runbook reports a 5,000-cell diagnostic clustering time of 38 seconds at 0.68 GB RSS, and an 89,000-cell smoke path reaching PASS. It also describes a prior full-scale run as memory-limited/terminated. Those historical runs do not establish the peak RSS or elapsed time for 200,000 cells with this PCA artifact and the exact currently installed packages/settings.

**Estimate vs measurement:** the runbook's 8–10 GB figure concerns a 308,181-cell full workflow and is explicitly a projection, not a measured 200,000-cell clustering result. No new memory estimate is made here. The 200,000-cell run's memory headroom and completion time remain unknown. File size or `n_obs × n_vars` alone cannot certify in-memory peak use because the neighbor index, distance/connectivity graphs, algorithm implementation, and serialization can contribute additional allocations.

Before any separately authorized run, inspect live container memory availability and disk space, set an explicit memory/CPU limit, record peak RSS and elapsed time, and stop rather than promote partial output if the run fails or exceeds the agreed limit. Preserve the input artifact and write only to a new versioned path.

## Scientific limitations

Leiden/Louvain partitions are computational groupings on a graph; they are not validated cell-type annotations. A cluster number or a cluster's marker profile alone does not establish a biological identity. Cell labels would require appropriate marker evidence, the study's original annotations or other defensible references, and documented review. This audit did not establish such labels.

The existing `sample_id` metadata makes sample-composition checks possible, but the sample labels and counts do not establish patient independence, tumor/normal identity, treatment state, or batch-independent biology. The previously identified PDAC metadata limitations remain: the sample manifest does not classify all 27 records with verified patient/tissue/treatment provenance, and biological annotations remain unvalidated. Clustering cannot resolve those source metadata gaps.

## Controlled execution and validation plan

If separately authorized, run a controlled experiment with these safeguards:

1. Treat `data/processed/experiments/pdac_200k_pca_test.h5ad` as immutable input; verify and record its SHA256 immediately before execution. Do not send it through the current marker-driven full pipeline, which would rerun PCA because its `bspai_pca` marker is absent.
2. Use a new versioned output location, for example `data/processed/experiments/pdac_200k_clustering_v1.h5ad`, plus a separate run report. Refuse to overwrite either output.
3. Pin/record the actual Python and package versions, Scanpy settings (including `n_jobs`), input hash, dataset/experiment identifiers, and every graph/clustering parameter. Decide explicitly whether the study wants Leiden or Louvain; do not silently substitute.
4. Record graph keys, shape, sparsity/edge counts, connected components, label key, label count, cluster size distribution, missing labels, and success/failure state. Record elapsed time and peak RSS.
5. Validate the output's input identity and dimensions, `X_pca` presence and shape, neighbor graph presence and shape, complete finite/nonnull labels for all cells, expected experiment association, output hash, and read-back after serialization. Ensure the original PCA and canonical checkpoint hashes remain unchanged.
6. Generate and inspect the cluster × biological `sample_id` composition table. Investigate sample-dominated clusters, low-cell clusters, graph disconnectedness, and sensitivity to a prespecified range of resolutions/seeds. Report stability and limitations without treating a preferred partition as a cell-type truth.
7. Have candidate marker patterns reviewed against original study annotations or other cited biological evidence before assigning any population names. Keep labels as cluster IDs if that review is not available.
8. Do not interpret an accepted cluster artifact as PDAC feature readiness, label readiness, training readiness, or independent evaluation readiness.

## Artifact and provenance requirements for backend completion

Before the backend can safely report clustering as completed, a validator should verify a **separate, readable, versioned clustering artifact** and its run metadata. Minimum evidence:

- Explicit dataset `PDAC`, experiment `PDAC_200K_PCA` (or a clearly identified derived clustering experiment), active source path, and source PCA SHA256 matching the recorded PCA artifact.
- Versioned output path and SHA256; successful read-back; expected 200,000 cells and 2,000 genes, with `obsm['X_pca']` of shape `(200000, 50)`.
- Neighbor distance/connectivity graph keys, shapes and recorded settings matching the successful run; all-cell cluster labels under the declared key; nonempty cluster sizes; no missing labels.
- Algorithm and flavor actually used, resolution, random seeds, graph settings, package versions, Scanpy settings, timestamps, status, and measured resource information. Any fallback or retry must be explicit and separately represented.
- Validation results, sample × cluster composition attachment, and hashes for the report/artifacts. Hash linkage must prove the output derives from the expected PCA input and does not modify the input.
- Backend validation of the report and artifact contents/hashes, not reliance on `uns['bspai_clustered']` alone. Missing, stale, mismatched, or unreadable evidence must leave status pending/unverified.

No such verified clustering artifact or provenance record currently exists. Keeping backend clustering `pending` is therefore correct.

## Tests and validation performed

- **Passed:** `python -m pytest -q -p no:cacheprovider tests/feature_engineering/test_pdac_preprocessing.py` — 14 passed in 5.06s. `PYTHONDONTWRITEBYTECODE=1` was set for the command. These tests exercise PDAC target/sample metadata and small synthetic feature preprocessing; they do not run the 200,000-cell pipeline.
- **Not run:** `tests/ml/test_ml.py::test_preprocessing_markers`; it invokes the real Scanpy pipeline, including neighbors and clustering, even though its fixture is small. No test that executes the clustering routine was run under this investigation-only instruction.
- **Docker runtime check:** attempted `docker ps`; blocked by Docker Desktop named-pipe permission. No container changes were made.
- **Git status/diff check:** unavailable because the supplied repository path does not resolve as a Git worktree in this session (`fatal: this operation must be run in a work tree`). Existing user changes therefore could not be independently enumerated here. No source or scientific artifact was edited by this audit.

## Files inspected

- `feature_engineering/preprocessing/pipeline.py`
- `feature_engineering/preprocessing/run_10x_dataset.py`
- `feature_engineering/preprocessing/clustering.py`
- `requirements-ml.txt`
- `tests/feature_engineering/test_pdac_preprocessing.py`
- `tests/ml/test_ml.py` and `tests/ml/test_mtx10x.py` (cluster-related test paths)
- `backend/app/services/dataset_metadata.py`
- `data/pdac_200k_report.json`
- `data/processed/experiments/pdac_200k.h5ad`
- `data/processed/experiments/pdac_200k_pca_test.h5ad`
- `data/processed/experiments/pdac_200k_pca_report.json`
- `docs/docker_data_runbook.md`

## Remaining unknowns and readiness decision

Unknowns include live container package/runtime confirmation, live `sc.settings.n_jobs`, actual available memory and disk, 200,000-cell clustering runtime/peak RSS, cluster composition (because labels do not exist), and validated patient/tissue/cell-population identities. No clustering result, cluster count, biological interpretation, or resource outcome is claimed.

**Ready for a separately controlled clustering experiment?** Conditionally yes as an isolated computational experiment on the verified PCA test artifact, subject to explicit resource preflight, versioned output, and no-overwrite safeguards. It is **not** ready for clustering completion status, biological cell-type claims, feature readiness, or ML training. Clustering was **NOT executed**, and no scientific artifacts were modified.
