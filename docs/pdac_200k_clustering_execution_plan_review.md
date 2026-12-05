# PDAC 200k Clustering Execution Plan Review

**Review scope:** read-only review of `docs/pdac_200k_clustering_execution_plan.md` against repository code, Compose configuration, the PCA report and H5AD metadata, and runtimes accessible in this session. No clustering was run. No source, data, checkpoint, PCA artifact, container, or configuration was modified.

## Overall assessment: NOT APPROVED

The plan is a good starting outline: it avoids the marker-driven full pipeline, proposes explicit Leiden with no fallback, preserves the source artifacts, and separates computational clusters from cell-type annotation. It is not ready to implement or execute because the PCA producer version conflicts with the plan's supposed runtime baseline, the current Compose ML container cannot write to the proposed output location, output and temporary disk sufficiency are unproven, and cleanup of failed experiments is not defined safely.

This review report is not approval to implement or run clustering. The exact changes listed below are required in the plan before implementation review.

## Repository and runtime access

Repository files were readable, but Git commands fail with `fatal: this operation must be run in a work tree`; existing working-tree state could not be audited. Docker access failed with `permission denied while trying to connect to the Docker API at npipe:////./pipe/dockerDesktopLinuxEngine`; no live container inspection or in-container disk/memory check was possible.

The host Python in this session is 3.14.4. It has AnnData 0.13.4, NumPy 2.5.1, SciPy 1.18.1, pandas 3.0.5 and scikit-learn 1.9.1, but Scanpy, PyNNDescent, leidenalg and igraph are not installed. This is not the ML container and cannot verify that container's installed APIs.

The PCA run report, `data/processed/experiments/pdac_200k_pca_report.json`, records the PCA producer stack as Scanpy 1.11.5, AnnData 0.13.4, NumPy 2.4.6 and SciPy 1.16.3. Earlier project context reported a running ML container with AnnData 0.12.19, Scanpy 1.11.5, PyNNDescent 0.8.0, leidenalg 0.12.0 and igraph 1.0.0, but that runtime could not be rechecked here. This conflicts with the plan's statement that AnnData 0.12.19 is the verified PCA environment.

The PCA H5AD was inspected without loading its expression matrix. It is 271,933,342 bytes, has shape 200,000 × 2,000, and `obsm['X_pca']` has shape 200,000 × 50. Its root has `encoding-version=0.1.0`; the matrix is `array` encoding 0.2.0 and `obs`/`var` use dataframe encoding 0.2.0. The H5AD has no producer-version or compatibility-profile field in its root attributes. AnnData distinguishes element encoding versions from compatibility profiles, so these tags alone do not prove that every installed reader version supports every element in the file ([AnnData compatibility profiles](https://anndata.readthedocs.io/en/latest/write-compat.html)). No incompatible encoding was identified from this metadata-only check, but reading this H5AD with AnnData 0.12.19 was not verified.

## Verified assumptions

| Topic | Review finding |
|---|---|
| Avoiding PCA rerun | Correct. `run_pipeline()` skips stages based on `uns['bspai_*']`; the PCA artifact lacks `bspai_pca`. The existing `run_10x_dataset.py --resume-stage` path loops over that marker and would call `run_pca()` again. The proposed dedicated path must not invoke that runner or the full pipeline. |
| Existing cluster wrapper | Correct not to reuse `pipeline.cluster()` as-is. It calls `sc.pp.neighbors()` with implicit settings, catches all Leiden exceptions and falls back to Louvain, then writes a bare `bspai_clustered` boolean. A dedicated direct API call avoids those behaviors. A generic loader could be reused only if verified read-only; direct `anndata.read_h5ad` is simpler. |
| Scanpy transformer API | Scanpy 1.11.5 supports a neighbor-transformer instance, including the PyNNDescent path. The nearest-neighbor transformer and connectivity method are separate. This is confirmed against the tagged source, not the inaccessible live container. The API also states that parameters such as `n_neighbors`, `metric`, `metric_kwds`, and `random_state` passed to `sc.pp.neighbors()` are ignored when `transformer` is an instance; these values must be set on that instance. The plan currently risks implying that setting them only on the Scanpy call is sufficient. See [Scanpy 1.11.5 neighbors source](https://github.com/scverse/scanpy/blob/1.11.5/src/scanpy/neighbors/__init__.py). |
| Leiden random state | Scanpy 1.11.5 uses `random_state` in `sc.tl.leiden`; explicit `random_state=0`, `flavor='leidenalg'`, `directed=True`, `use_weights=True`, `n_iterations=-1`, and `resolution=0.5` are consistent with the audited API. The exact installed API was not checked in Docker. See [Scanpy 1.11.5 Leiden source](https://github.com/scverse/scanpy/blob/1.11.5/src/scanpy/tools/_leiden.py). |
| Scientific interpretation | Correct. The plan treats labels as computational clusters, makes no cell-type assignment, and says the sample IDs do not establish patient independence. Composition must be calculated from the PCA artifact itself rather than assumed from another file. |
| Hashes and structure | Correct in intent. The plan requires input hash and dimensions, finite PCA values, graph and label validation, serialized read-back, output hash, and sample/batch composition. |
| Backend status | Correct. A successful artifact should not change backend status without a separate validator for its report and contents. |

## Incorrect or unsupported assumptions

### AnnData version and dependency identity

The plan describes AnnData 0.12.19 as the “verified PCA environment,” but the PCA run report says AnnData 0.13.4, NumPy 2.4.6 and SciPy 1.16.3. The existing `ml/Dockerfile` installs the unpinned lower-bound versions in `requirements-ml.txt` (`anndata>=0.10`, `scanpy>=1.9`, `leidenalg>=0.9`); a rebuild is not guaranteed to match either the PCA producer or a previously running container.

This is a version mismatch, not proof that AnnData 0.12.19 cannot read this H5AD. The plan must either use a pinned cluster-only environment matching the PCA producer stack or require an actual read-only compatibility test in the exact proposed reader version. Do not rewrite or convert the source artifact to solve the mismatch.

The plan proposes exact package checks but no lock/constraints file. PyNNDescent is not declared as a direct requirement in the repository's root requirements; Scanpy's behavior may make it available transitively, but the experiment must declare and pin it directly. Pin/record Python, Scanpy, AnnData, PyNNDescent, leidenalg, igraph, NumPy, SciPy, pandas, scikit-learn and relevant transitive dependencies. The PCA report does not record PyNNDescent, leidenalg or igraph versions, so those need to be established in the execution image.

### PyNNDescent transformer wiring

Using a custom transformer instance is supported, but Scanpy 1.11.5 explicitly ignores `n_neighbors`, `metric`, `metric_kwds`, and `random_state` arguments supplied to `sc.pp.neighbors()` when an instance is passed. The transformer object's own parameters control its search. The plan says to instantiate the object with explicit settings, but also says to pass those settings to Scanpy; clarify which component owns each setting.

Required correction: construct the PyNNDescent instance with explicit `n_neighbors=15`, metric/kwargs, seed, `n_jobs`, `n_trees`, `n_iters`, and other intended parameters; separately specify Scanpy's connectivity settings (`use_rep`, `n_pcs`, `knn`, `method`) and the graph extraction count. Assert that the instance's `n_neighbors` and Scanpy's extraction count match. Record both parameter sets and the effective transformer parameters. Confirm `.get_params()` and constructor support against the exact locked PyNNDescent version in a tiny test; do not treat that introspection interface as verified in this runtime.

The values 15 neighbors, Euclidean distance, seed 0, 27 trees and 18 iterations were inferred from Scanpy 1.11.5's automatic path, not benchmarked for this artifact. The plan correctly calls them a baseline rather than an optimum. The proposed `n_jobs=1` is a new explicit resource/reproducibility choice and should be recorded as such.

### Compose output permissions

`docker-compose.yml` mounts `./data:/app/data:ro` into the `ml` service. The planned output is under `data/processed/experiments`, so a CLI running inside that service cannot write the output artifact, sample table or manifest. The plan does not define a runtime container or host-to-container paths.

Specify a dedicated one-off container built from the pinned cluster environment. Mount only the PCA input file read-only and only the new, empty, versioned output directory read-write. Check both mount modes in preflight. Do not make the existing whole-data mount writable or change Compose configuration incidentally. The current Compose mount and access mode were verified from `docker-compose.yml`; the live container mount was not queried.

## Resource safeguards

### Memory

There is no measured 200,000-cell clustering peak memory or runtime in the repository. The plan correctly says no new estimate is available and does not infer feasibility from older, smaller runs. However, `preflight_status='pass'` could still be read as a feasibility claim if it means only that idle usage is below an operator's threshold.

Before a future execution, measure and record the configured cgroup/container memory limit and current usage/headroom from inside the actual one-off container, and record the Docker limit passed to that run. Distinguish **preconditions passed** from **resource feasibility demonstrated**. Idle memory is not peak working-set evidence. Require a reviewed hard memory cap, in-run RSS/cgroup monitoring and an abort threshold. If no defensible memory basis exists, keep the execution gate blocked; do not label idle-memory checks as proof the run will fit.

### Disk

Host-side read-only inspection measured C: free space at 84,862,730,240 bytes (about 79.0 GiB). The PCA input is 271,933,342 bytes, and the proposed `pdac_200k_clustering_v1` directory does not currently exist. This does not establish free space visible inside the Docker output mount, because Docker could not be queried.

The plan has no expected output or temporary-space calculation. The serialized AnnData includes the source matrix, PCA, neighbor distances and connectivity graphs; staging and final outputs may coexist during writing/promotion. Therefore the host free-space measurement cannot be called sufficient. Add a defensible output/temp requirement calculation, including both graph matrices, serialization staging, tables/reports and safety margin; measure free space inside the actual writable output mount immediately before execution. If either requirement or available space is unknown or insufficient, block the run. A dry run must not write a large probe file.

## Scientific validation review

The plan includes the requested safeguards in principle:

- It checks the exact PCA input hash, AnnData dimensions, expected PCA dimensions and finite coordinates.
- It requires explicit graph and Leiden parameters, validated graph structure and complete labels, cluster counts and a read-back/hash check.
- It proposes cluster composition summaries across `sample_id` and `sample`, with totals and proportions, while retaining the distinction between biological sample IDs and processing batches.
- It explicitly labels clusters as computational and does not infer cell types, patient IDs or biological independence.

These safeguards should remain. Preflight must check the actual PCA artifact's `sample_id`/`sample` fields and counts; the prior checkpoint's metadata report is not a substitute. Composition statistics should remain descriptive and should not treat cells as independent biological replicates.

## Failure handling and provenance review

The plan's refusal to overwrite and requirement to write a success manifest only after validations are good. It records identity, timestamps, parameters, package versions, hashes, resource data, validation results and cluster/sample counts. The manifest—not a filename or legacy `bspai_clustered` marker—should remain authoritative.

Two gaps remain:

1. H5AD and CSV are promoted one at a time. A crash can leave final-looking output names without a manifest. Validators must refuse them, but use a run-owned staging directory and explicit incomplete state; no partial file should use the final artifact name. Write the final success manifest only after read-back and hash checks. Treat any final files without that manifest as unverified.
2. The plan says failed directories must not be deleted, but the review requirement asks failed experiments to be safely identifiable and cleanable. Define an explicit cleanup procedure or command with dry-run as default. It must validate the exact run directory under the approved experiment parent, reject symlink/reparse paths, require failed/interrupted state and explicit confirmation, and operate only on run-owned files. Never clean automatically, never use an unchecked recursive deletion, and never delete or touch source/checkpoint/PCA files. A killed process may leave `running` or staging state; record a small run-start manifest and define how a stale run is classified as interrupted after confirming its process/container is gone.

The example CLI also omits `--min-memory-headroom-gib`, although the preflight section requires it. Define whether each memory flag means limit, current free headroom, or budget; add it consistently or remove the duplicate requirement.

## Exact changes required in the plan

1. Correct the PCA/runtime version statement: the PCA report records Scanpy 1.11.5, AnnData 0.13.4, NumPy 2.4.6 and SciPy 1.16.3. Reconcile the earlier container report of AnnData 0.12.19; do not call it the PCA producer environment. Require a pinned matching environment or an exact read-only cross-version test.
2. Add a proposed lock/constraints file or pinned dedicated-image definition for Python and all direct/transitive clustering dependencies, including direct PyNNDescent, Leidenalg and igraph versions. The current root requirements use lower bounds and do not directly name PyNNDescent.
3. Correct transformer wiring for Scanpy 1.11.5: set search parameters on the estimator instance because Scanpy ignores corresponding call arguments when the transformer is an instance; assert instance and graph extraction neighbor counts agree; test against the pinned package API.
4. Specify the execution container and host/container path mapping. Use a one-off cluster image with an input-file read-only mount and a single versioned output-directory read-write mount; do not use the current ML service's read-only `/app/data` mount for output.
5. Separate preflight condition checks from resource-feasibility claims. Capture timestamped cgroup/container limit and current usage plus Docker limit; require a reviewed hard cap and monitored abort policy; state that idle usage alone cannot establish feasibility.
6. Add output/temp disk accounting and measure free space inside the actual writable mount. Current C: has 84,862,730,240 free bytes, but expected output/temp size and container-visible space are unknown, so sufficiency is not verified.
7. Define crash states and use a staging/promotion protocol that cannot make partial artifacts look complete. Require final manifest status, read-back validation and hashes for status success.
8. Add explicit, safe cleanup for failed/interrupted run-owned artifacts: default dry-run, path confinement, symlink/reparse rejection, state validation and user confirmation. Preserve source artifacts; no automatic cleanup.
9. Reconcile the CLI's memory arguments with the preflight checklist, including the missing `--min-memory-headroom-gib`, and define each value unambiguously.
10. Retain the plan's scientific checks: finite PCA, exact input hash/dimensions, valid graphs/labels/counts, all sample and batch groups, descriptive composition, and no cell-type or patient-independence claims.

## Final checklist before clustering can be executed

- [ ] Git worktree is accessible and pre-existing user changes are recorded and preserved.
- [ ] Plan corrections above are incorporated; implementation and focused tests are reviewed.
- [ ] Exact cluster image/lock is available, and API tests pass under the actual execution runtime.
- [ ] AnnData producer/reader mismatch is resolved; the PCA H5AD is read successfully by the chosen runtime without modifying it.
- [ ] Input hash, 200,000 × 2,000 shape, finite `(200000, 50)` PCA matrix, and 27 `sample_id`/three `sample` values pass preflight on the PCA artifact.
- [ ] A one-off container uses the exact input as read-only and only the unique empty output directory as read-write; the existing Compose read-only data mount is not used for outputs.
- [ ] Output version is exclusive and absent; the PCA artifact and canonical checkpoint are not targets.
- [ ] Memory limits/usage and actual output-mount free disk are measured and recorded. Disk requirement includes graph and staging space. Idle memory is not presented as proof of feasibility.
- [ ] A responsible reviewer accepts the remaining resource uncertainty and hard-cap/abort policy; otherwise execution stays blocked.
- [ ] No-fallback Leiden behavior, effective transformer parameters, manifest ordering, read-back/hashes, interruption states and safe cleanup are implemented and tested.
- [ ] Sample/batch composition totals validate; clusters remain computationally named unless separately supported biological annotation evidence is reviewed.
- [ ] Backend clustering status remains Pending until a separate validator accepts the final manifest and artifacts.

## Tests and validation performed for this review

- Read-only inspection of the proposed plan, `feature_engineering/preprocessing/pipeline.py`, `feature_engineering/preprocessing/run_10x_dataset.py`, `requirements-ml.txt`, `ml/Dockerfile`, `docker-compose.yml` and `.dockerignore`.
- Read-only inspection of `data/processed/experiments/pdac_200k_pca_report.json` and HDF5 metadata for `data/processed/experiments/pdac_200k_pca_test.h5ad`.
- Host disk check: C: free bytes and candidate output-directory existence. No output files were created.
- Local package discovery only; no dependencies installed. Scanpy, PyNNDescent, leidenalg and igraph are absent from the host runtime.
- Docker inspection attempted and blocked by Docker API named-pipe permission.
- `git status --short` and `git diff --check` attempted and blocked with `fatal: this operation must be run in a work tree`.
- No tests were run because this was a documentation review; no implementation was changed. No clustering, preprocessing, or artifact writes occurred.

## References

- Plan reviewed: `docs/pdac_200k_clustering_execution_plan.md`.
- PCA producer report: `data/processed/experiments/pdac_200k_pca_report.json`.
- Existing implementation: `feature_engineering/preprocessing/pipeline.py` and `feature_engineering/preprocessing/run_10x_dataset.py`.
- Runtime/build configuration: `requirements-ml.txt`, `ml/Dockerfile` and `docker-compose.yml`.
- [Scanpy 1.11.5 neighbor implementation](https://github.com/scverse/scanpy/blob/1.11.5/src/scanpy/neighbors/__init__.py), [Leiden implementation](https://github.com/scverse/scanpy/blob/1.11.5/src/scanpy/tools/_leiden.py), and [AnnData write compatibility profiles](https://anndata.readthedocs.io/en/latest/write-compat.html).
