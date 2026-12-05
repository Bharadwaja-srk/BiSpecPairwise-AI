# PDAC 200k Cluster-Only Execution Plan

**Revision:** 1, based on the independent review dated 2026-12-05.
**State:** plan only; not approved for implementation or clustering execution. A further independent review is required before any run.

## Objective and non-goals

Design an isolated, reproducible clustering experiment using only the verified PCA artifact as direct input:

`data/processed/experiments/pdac_200k_pca_test.h5ad`

The run must not invoke `run_pipeline()`, `run_pca()`, `run_10x_dataset.py --resume-stage`, or the existing `pipeline.cluster()` wrapper. The PCA artifact lacks `uns['bspai_pca']`; the marker-driven pipeline would rerun PCA. Do not add that marker manually.

The experiment produces graph clusters, not biological cell-type labels. It cannot establish patient identity, independent biological groups, feature readiness, label readiness, ML readiness, or backend completion. Backend integration remains a separate task after artifact review.

## Verified evidence and open runtime facts

The PCA producer report records Scanpy 1.11.5, AnnData 0.13.4, NumPy 2.4.6 and SciPy 1.16.3. The PCA artifact is 271,933,342 bytes; HDF5 metadata shows AnnData shape 200,000 × 2,000, dense `X` of float64, and `obsm['X_pca']` of float32 shape 200,000 × 50. It has no recorded neighbor graph or cluster labels. The `X` array has 213,583,815 stored bytes with LZF compression; `X_pca` has 40,000,000 stored bytes. The input SHA256 expected by the run is `a7ef4c1539207e958fce87d094d800142f43a89162b67a1c77bf76bfb9310e59`.

The previous runtime inventory reported Python 3.11, Scanpy 1.11.5, AnnData 0.12.19, PyNNDescent 0.8.0, leidenalg 0.12.0 and igraph 1.0.0. It conflicts with the PCA report's AnnData 0.13.4 and is not independently verified in this revision. The PCA report does not record PyNNDescent, leidenalg, igraph, pandas or scikit-learn versions. Current Docker access is unavailable. Therefore, this plan does not claim the existing container can read the PCA artifact or that the exact PyNNDescent 0.8.0 constructor/API has been confirmed in the installed runtime.

AnnData H5AD encoding tags are not a substitute for a compatibility test. The execution environment must read the actual input artifact before the run; any read failure stops the workflow. The source PCA artifact must never be rewritten, converted, downgraded or mounted writable.

## Proposed files

| File | Proposed action | Responsibility |
|---|---|---|
| `feature_engineering/preprocessing/pdac_cluster_only.py` | Add | Dedicated preflight, cluster-only CLI, input validation, explicit neighbor/Leiden invocation, result validation, provenance and safe cleanup subcommand. Must not import/use the full preprocessing runner or legacy `cluster()` wrapper. |
| `tests/feature_engineering/test_pdac_cluster_only.py` | Add | CLI/config/API/resource/validation/failure/cleanup tests on small synthetic data and mocked resource probes. |
| `feature_engineering/requirements-pdac-clustering.lock` | Add | Fully resolved, exact Python package versions and hashes for the isolated environment. The lock is not drafted until the compatible package set is verified. |
| `ml/pdac-clustering.Dockerfile` | Add | Dedicated image using a digest-pinned Python base and the clustering lock. Copy only the CLI and required source modules; do not inherit writable mounts or service behavior. |
| `docs/pdac_200k_clustering_execution_plan.md` | Revise now | This plan. |
| `feature_engineering/preprocessing/pipeline.py`, `feature_engineering/preprocessing/run_10x_dataset.py`, `docker-compose.yml`, `backend/app/services/dataset_metadata.py` | Do not modify for this experiment | Keep the experiment isolated. Fixes to shared pipeline or backend status are separate reviewed work. |

The current `requirements-ml.txt` uses lower bounds and does not directly declare PyNNDescent. It is not an adequate reproducibility lock for this run.

## Execution isolation and mounts

Do not run inside the existing Compose `ml` service: `docker-compose.yml` mounts `./data:/app/data:ro`, so the proposed output path is not writable there. Do not make that mount writable.

Build a one-off image from the dedicated Dockerfile and a digest-pinned base. At execution, run an isolated one-off container with:

- The exact PCA H5AD mounted at `/input/pdac_200k_pca_test.h5ad` read-only.
- One newly created, unique experiment directory mounted at `/output` read-write. No other project path is writable or mounted writable.
- A read-only container root filesystem, no Docker socket, no network, and explicit CPU and memory limits. The source code and lock are baked into the image.
- All temporary files, including H5AD staging, under `/output/.staging/<run_id>/`; no separate writable temp mount. Set `TMPDIR` there for execution.

For preflight, mount the input file read-only and the experiment parent read-only to inspect Docker-visible free space and confirm that the proposed output path is absent. Preflight must not create the output directory, graph, result H5AD, or success manifest. For execution, after a separate authorization and successful reviewed preflight, create the unique empty experiment directory exclusively and mount only that directory writable. Record image digest, mount paths and modes, container limits and command.

Example **preflight-only** invocation (illustrative path syntax; do not execute from this plan):

```powershell
docker run --rm --read-only --network none `
  --mount "type=bind,src=<absolute-pca-file>,dst=/input/pdac_200k_pca_test.h5ad,readonly" `
  --mount "type=bind,src=<absolute-experiments-parent>,dst=/experiments,readonly" `
  bspai-pdac-cluster:<lock-digest> `
  python -m feature_engineering.preprocessing.pdac_cluster_only preflight `
    --input /input/pdac_200k_pca_test.h5ad `
    --experiment-parent /experiments `
    --experiment-id PDAC_200K_PCA_CLUSTERING_V1 `
    --min-free-bytes <reviewed-calculated-threshold> `
    --memory-limit-bytes <reviewed-container-limit> `
    --memory-abort-percent 90
```

The actual execution command is a separate `execute` mode and requires an approved unique run directory mounted at `/output`. Preflight must not be treated as approval to execute.

## Command-line behavior

Provide explicit subcommands:

- `preflight`: default/safe mode; reads and validates the source in the intended image, checks Docker-visible memory and disk, dependencies, parameters, mount modes and output path. It does not create output artifacts or run neighbors/Leiden.
- `execute`: requires a fresh run ID, the exact reviewed configuration, hard Docker memory/CPU limits, approved disk threshold, and an independent authorization for clustering. Refuse if any preflight evidence/config/hash changed.
- `cleanup-failed`: dry-run by default. Requires an exact run directory and explicit confirmation to remove eligible run-owned failed/interrupted files. It cannot target the source input, canonical checkpoint, a successful run, or an arbitrary parent directory.

Required identity and parameter arguments have no implicit defaults. Use the same fully resolved config file and hash from preflight for execution; reject command-line overrides after a preflight passes. Record the resolved command/config hash. Algorithm choices are restricted to explicit `leiden`; unsupported values, unavailable dependencies and algorithm exceptions fail without fallback.

## Compatibility and dependency preflight

Use the PCA report's producer versions as the provenance baseline: Python target 3.11 must be verified, Scanpy 1.11.5, AnnData 0.13.4, NumPy 2.4.6 and SciPy 1.16.3. Resolve and pin the remaining packages—especially PyNNDescent, leidenalg, igraph, pandas and scikit-learn—in the experiment lock. The earlier report of AnnData 0.12.19 is not the PCA producer stack. Either use the matching AnnData 0.13.4 environment or separately prove compatibility in the exact target reader.

The first preflight step must actually read the PCA artifact using the proposed image and exact AnnData package. Use a read-only H5AD open and verify AnnData parsing, `n_obs`, `n_vars`, observation metadata and `obsm['X_pca']`. Also perform a full `read_h5ad` read-only load through the same production read path under the proposed container memory limit, then validate required fields and close it without writing. The full read is not clustering, but it is a resource check and must be monitored. If either open/load or any metadata parse fails, stop; do not alter the PCA file to make it readable.

Preflight must verify installed package versions exactly match the lock, required imports work, Scanpy's exact API signature is as expected, the PyNNDescent transformer accepts the locked constructor arguments and returns the expected interface, and the Leiden implementation is importable. Run this API smoke test on a tiny in-memory synthetic fixture in tests, not on the PDAC data. If the pinned PyNNDescent 0.8.0 constructor or `.get_params()` behavior differs from assumptions, update the lock and plan through review; never adapt silently during execution.

## Exact proposed graph and clustering configuration

These values preserve the Scanpy 1.11.5 baseline inferred in the earlier audit; they are a reproducibility starting point, not an optimized or biologically validated setting.

### PyNNDescent transformer owns neighbor-search parameters

Scanpy 1.11.5 accepts a transformer instance. Its API documents that, for an instance, `n_neighbors`, `metric`, `metric_kwds` and `random_state` passed to `sc.pp.neighbors()` are ignored. Put the effective search configuration on the transformer itself and record its effective values after construction and fit. See the [Scanpy 1.11.5 neighbor implementation](https://github.com/scverse/scanpy/blob/1.11.5/src/scanpy/neighbors/__init__.py).

| Transformer setting | Proposed value | Required handling |
|---|---:|---|
| `n_neighbors` | 15 | Set on transformer. Set Scanpy graph extraction count to the same value and assert equality. |
| `metric` / `metric_kwds` | `euclidean` / `{}` | Set on transformer. Scanpy call-level copies are not relied upon. |
| `random_state` | 0 | Set on transformer. Scanpy call-level random state is not relied upon. |
| `n_trees` / `n_iters` | 27 / 18 | Set explicitly on transformer if accepted by the locked version; verify signature. These match Scanpy 1.11.5's calculated auto-path values for 200,000 observations. |
| `n_jobs` | 1 | Set explicitly on transformer; resource-control choice, not a measured optimum. |
| Other search-affecting constructor parameters | Explicit values resolved in lock/config | Pin and record every effective setting supported by the exact PyNNDescent release, including tree initialization, candidate/iteration controls, pruning/diversification and low-memory settings. If the exact API cannot set or expose a required value, fail preflight until resolved. |

PyNNDescent 0.8.0's exact installed constructor and introspection behavior were not available for live inspection. The API test and preflight requirement above are mandatory; this plan does not assert that the previous runtime accepts every listed parameter.

### Scanpy owns representation and connectivity construction

Call `sc.pp.neighbors` with explicit values: `use_rep='X_pca'`, `n_pcs=None` (therefore use all 50 stored dimensions), `knn=True`, `method='umap'`, a unique `key_added` such as `pdac_200k_v1_neighbors`, and `n_neighbors=15` for matching graph extraction. Pass the constructed transformer instance. Do not assume metric, metric kwargs, random state, or estimator neighbor count are transferred from Scanpy to the instance. Store the transformer settings separately because Scanpy's `.uns` parameter metadata may not represent the estimator's effective settings.

Call `sc.tl.leiden` explicitly with `resolution=0.5`, `random_state=0`, `key_added='leiden'`, `flavor='leidenalg'`, `directed=True`, `use_weights=True`, `n_iterations=-1`, and `neighbors_key='pdac_200k_v1_neighbors'`. These use the Scanpy 1.11.5 API. No Louvain fallback or other neighbor-search fallback is allowed. Record actual API/package versions and all effective values returned by the estimator/runtime, not only the requested CLI values.

## Preflight resource checks and storage estimate

Preflight checks include actual Docker-visible cgroup memory limit/current usage, Docker hard limit, CPU limit, writable output mount capacity, temporary directory capacity, input file hash/size, and target path state. Record values, source, units, timestamp and mount identity. Host free disk and idle memory are context only; neither is evidence of run feasibility.

### Disk model and explicit assumptions

Current measured inputs: PCA H5AD 271,933,342 bytes; `X` shape 200,000 × 2,000 float64, LZF stored bytes 213,583,815; `X_pca` float32 stored bytes 40,000,000. A proposed graph-storage upper estimate assumes 200,000 rows, `k=15`, at most `n*k=3,000,000` distance entries and `2*n*k=6,000,000` connectivity entries after symmetrization, 8-byte values plus 8-byte indices, and 8-byte CSR row pointers:

```text
graph bytes = (3,000,000 + 6,000,000) * (8 + 8)
              + 2 * (200,000 + 1) * 8
            = 147,200,016 bytes
```

Use a sparse long-form sample table containing observed nonzero sample×cluster and batch×cluster combinations only; absent pairs are implicit zero. There can be at most 200,000 observed combinations for each grouping, at most 400,000 combined rows. At a conservative planning allowance of 256 bytes per CSV row, budget 102,400,000 bytes. Budget 1 MiB for manifest/log/other metadata.

With explicit LZF H5AD writing, use the source artifact's current stored bytes as a baseline and add the graph bound, table bound and metadata:

```text
modeled output bytes = 271,933,342 + 147,200,016
                     + 102,400,000 + 1,048,576
                     = 522,581,934 bytes
preflight free-space threshold = 2 * modeled output bytes
                               = 1,045,163,868 bytes (~0.97 GiB)
```

This is a planning estimate, not a measured result or guaranteed upper bound: HDF5 compression, graph sparsity/dtypes, metadata and CSV row size may differ. Preflight must recompute from the actual input and locked output settings; record the formula and assumptions; block if they cannot be established. Measure free space inside the actual Docker-visible output filesystem. Keep staging and final directory on the same filesystem and use atomic directory rename to avoid a second full output copy. During the run, abort if free bytes fall below projected remaining writes plus one full modeled-output reserve. Never infer sufficiency from the prior host C: free-space measurement.

### Memory and abort policy

The input `X` alone represents 3,200,000,000 bytes (about 2.98 GiB) when materialized as its recorded dense float64 array; PCA coordinates add 40,000,000 float32 bytes. These are data-size facts, not a peak-memory estimate. Neighbor-search internals, graph objects, AnnData, Leiden and HDF5 serialization may require additional memory; no measured 200k peak is available.

Require an operator-reviewed `--memory-limit-bytes` that is actually enforced by Docker and does not exceed the available host/container limit. Record current cgroup use and limit immediately before execution but do not treat low idle usage as evidence the work fits. Monitor `memory.current` at one-second intervals. The explicit operational abort threshold is 90% of the cgroup limit for five consecutive samples, leaving a nominal 10% shutdown reserve; send SIGTERM to the worker, allow at most 60 seconds for orderly exit, then stop only this one-off container. A sudden allocation can still reach the Docker limit before the monitor reacts, so this threshold is not a feasibility guarantee. If a defensible resource basis or reviewed hard limit is absent, execution remains blocked.

Monitor output-mount free space during graph construction and serialization. On threshold breach, terminate only the dedicated run container and record incomplete/interrupted state; do not promote outputs, automatically delete files, or touch source artifacts.

## Preflight-only mode

Preflight must perform no neighbors, graph construction, Leiden, clustering, feature processing or output artifact creation. It must:

1. Confirm the exact input path is read-only, hash matches the expected SHA256, and the output run ID/path is unique and absent.
2. Actually open and read the H5AD in the intended locked image, as described above. Verify shape 200,000 × 2,000, `X_pca` shape 200,000 × 50, finite numeric PCA values, and complete `obs['sample_id']` and `obs['sample']` groups (27 biological sample IDs and three processing batches) from this artifact itself.
3. Verify exact package/image digests, APIs, dependencies, config, mount modes and RO/RW path isolation.
4. Report Docker-visible memory, CPU, temporary/output storage, input/estimated output sizes, and the explicit thresholds. Return a structured preflight result with separate fields `checks_passed`, `resource_feasibility='unproven'`, and `execution_authorized=false`. A preflight success does not claim that clustering will fit or authorize the run.
5. Refuse execution if compatibility, resource measurements, limits, available space, parameter/API tests or path checks are missing or fail. Do not create the experiment directory or any large file during this mode.

## Runtime validation and sample composition

Immediately before calculation, recheck input SHA256, dimensions, PCA finite values and metadata. At the end, before success status:

- Require `obsp` distance and connectivity matrices under the declared graph keys, each shape `(200000, 200000)`, with valid sparse structure and finite values; distance values nonnegative and connectivity values consistent with the selected UMAP graph construction.
- Require the declared Leiden label column to have exactly 200,000 nonmissing values, at least one cluster and cluster sizes summing to 200,000. Verify stored Leiden parameters identify the requested graph, flavor, resolution, seed, iteration count and label key.
- Reopen the staged H5AD with the locked AnnData runtime read-only; recheck shape, PCA, graphs, labels, sample fields and embedded provenance. Compute output SHA256 after serialization.
- Write `sample_cluster_counts.csv` containing observed nonzero sample×cluster and batch×cluster count/proportion rows, group totals, cluster totals, within-sample/batch proportions and within-cluster group shares. Include all group labels in the manifest so zero combinations are interpretable. Verify marginal totals are 200,000 for both `sample_id` and `sample` tables.
- Summaries are descriptive diagnostics. Flag sample/batch concentration for review; do not infer independent patients, biological replication or cell types. Cluster labels remain numerical/computational unless separate original-study annotation evidence and expert review support cell-type naming.

## Provenance and success manifest

Record a small `run_state.json` early with `status='running'`, immutable run ID, start time, image digest, input path/hash and current phase. It is not a completion marker. On a handled failure, update it to `failed` with error/check/phase. A killed process leaves `running`; after the container is confirmed gone, classify it as `interrupted`. A successfully validated staging directory is `validated`, still not complete.

Only after all algorithm, sample composition, read-back, hash and resource checks pass, atomically rename the complete staging directory to its unique final versioned directory on the same filesystem. Then atomically create `run_manifest.json` with `status='success'` as the final operation. No success manifest or success marker is written on failure, incomplete validation, termination, promotion failure or manifest-write failure. Files without a valid final success manifest remain unverified. Do not set legacy `uns['bspai_clustered']`.

The success manifest must include:

- Schema/version, unique experiment/run IDs, `PDAC`, source accession `GSE205013`, direct input PCA experiment/path, UTC start/end, final status and phase history.
- Input path, exact SHA256, file bytes, AnnData shape, PCA key/shape/dtype/finite result, sample and batch category labels/counts.
- Exact lock and container image digests, Python and every relevant package version.
- Requested and effective transformer parameters, Scanpy neighbor/connectivity parameters, Leiden flavor/seed/resolution/weights/direction/iterations/graph key, serialized label key; no defaults left implicit without recording resolved values.
- Docker/cgroup memory and CPU limits, sampled peak RSS/cgroup usage, output and temp mount identity, free bytes before/after, disk model assumptions/thresholds and abort events.
- Output H5AD and sample table paths, SHA256 hashes, serialized read-back results, graph/label checks, cluster count and cluster-size counts, sample/batch composition artifact, all validation booleans and any warnings.
- `labels_are_computational_only=true`; `cell_type_annotations_assigned=false`; `patient_independence_established=false` unless independently established by other evidence (the cluster run itself cannot establish it).

The output H5AD may contain a namespaced record of source and effective parameters, but its own SHA256 belongs only in the sidecar manifest to avoid self-referential hashing. The manifest, paths and checks are not to be hardcoded with future measured values.

## Failure, unique versions and cleanup

Create a unique run ID and exclusive staging directory per attempt. If the final versioned directory exists, refuse the run and allocate a new version/run ID only after inspection. Never reuse an incomplete or failed directory. Expected path structure:

```text
data/processed/experiments/pdac_200k_clustering/
  .staging/<run_id>/                 # running/failed/interrupted; never success
  pdac_200k_clustering_v1_<run_id>/  # appears only after validated directory promotion
```

Failures at compatibility, dependencies, parameters, graph creation, Leiden, validation, sample summaries, write/read-back, hash or resource monitoring exit nonzero and never fall back to another method. Preserve a failure record when the process can write it. An interrupted staging path has no success manifest. A final directory without a success manifest is incomplete and stays Pending.

Cleanup is a separate, explicit command and never runs automatically. Default `cleanup-failed --dry-run` prints the resolved path and exact allowlisted run-owned files only. Execution requires `--execute-cleanup` plus confirmation of the run ID. Before deleting anything, the cleanup routine must resolve the target path, require it to be strictly under the approved PDAC experiment parent, reject symlink/junction/reparse components, verify it is not the parent itself, not any input/checkpoint path, and not a successful experiment, verify the run's container/process is gone, and accept only `failed` or confirmed `interrupted` state. If unknown files/paths are present, refuse. Never automatically remove previous successful experiments, source files, checkpoints, PCA artifacts, volumes or unrelated paths. Retain failure manifest/log according to review policy or delete only the explicit run-owned allowlist; record cleanup action outside the deleted directory.

## Tests required before a future execution

Add `tests/feature_engineering/test_pdac_cluster_only.py` with small fixtures/mocks only:

- CLI parser and default preflight behavior; mutually exclusive modes; required identity/config; changing config/hash between preflight and execute blocks.
- Pinned Scanpy 1.11.5 signature/behavior, PyNNDescent locked constructor and `.get_params()` or replacement snapshot API, exact estimator values, ignored Scanpy call-level fields, matched estimator/Scanpy neighbor counts, explicit connectivity parameters, Leiden `random_state` and explicit flavor/graph selection.
- Dependency absence/version mismatch and H5AD compatibility open failures stop before graph construction or output creation; verify source hash unchanged.
- Input expected hash, shape, finite PCA, sample/batch metadata, and malformed/missing fields.
- Valid and malformed synthetic neighbor graph structures, labels, counts and descriptive sample/batch composition tables.
- Resource probes for cgroup limit/current usage, hard limits, disk estimate and mount free space; threshold failures and 90%-for-five-samples abort logic.
- Output path isolation, read-only input mount assumptions, unique version allocation and no-overwrite.
- `running`/`failed`/`interrupted`/`validated`/`success` states; no success manifest for every failure or interrupted phase; success manifest written last only after final artifact read-back and hashes.
- Cleanup dry-run path resolution, deletion allowlist, user confirmation, refusal for input/checkpoint/PCA/success/parent/reparse/unknown files, and no action when process is active.
- Computational-only annotation metadata; no cell-type or patient-independence labels are generated.

An optional tiny synthetic integration test may run Scanpy and Leiden in the locked image after implementation. It must not use the 200,000-cell PDAC artifact. No test in this plan performs the real experiment.

## Readiness gate and remaining pre-execution requirements

The plan is **not ready for execution** until it has independent review and all of the following are satisfied:

1. The exact cluster-only package lock/image digest is resolved and compatibility read passes in that image. Any incompatible H5AD read stops; no source conversion is permitted.
2. The actual PyNNDescent locked API and Scanpy 1.11.5 call semantics pass focused tests, including parameter ownership on the estimator instance.
3. A dedicated container has the required exact read-only input and isolated writable output mounts, plus enforced CPU/memory limits and no access to project source/data writes.
4. A reviewer evaluates actual Docker-visible disk/temp and memory observations, the stated disk estimate/assumptions, resource abort policy, and the unresolved absence of measured 200k clustering peak memory. Idle memory is not sufficient evidence.
5. All new tests pass; no source/checkpoint/PCA artifact changes are present; output path is absent and unique; cleanup behavior is independently reviewed.
6. A separately authorized execution request is received. Passing preflight alone is not authorization and not proof of feasibility.

Until then, no cluster result exists, backend clustering stays Pending, no cell-type claims are made, and no ML/training readiness follows from the proposed experiment.
