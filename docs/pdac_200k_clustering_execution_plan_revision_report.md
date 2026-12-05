# PDAC 200k Clustering Execution Plan Revision Report

**Outcome:** the proposed plan was revised only. It is still **not approved for clustering execution** and requires an independent review before implementation or execution.

## Deliverables

- Revised plan: `docs/pdac_200k_clustering_execution_plan.md`
- This revision report: `docs/pdac_200k_clustering_execution_plan_revision_report.md`

No source code, tests, datasets, checkpoints, PCA artifacts, Docker Compose configuration, containers, or experiment outputs were changed. No clustering was executed.

## Corrections made

1. **AnnData compatibility:** corrected the provenance baseline to the PCA report's AnnData 0.13.4, alongside Scanpy 1.11.5, NumPy 2.4.6 and SciPy 1.16.3. The earlier container report of AnnData 0.12.19 is now explicitly a conflicting/unverified reader version, not the PCA producer version. The plan requires an actual read-only compatibility test of the artifact in the intended image, including a full read path. A failure stops the run; the original H5AD is never converted, rewritten or downgraded.
2. **Scanpy/PyNNDescent configuration:** updated the plan to assign search settings to the PyNNDescent transformer instance. Scanpy 1.11.5 documents that `n_neighbors`, `metric`, `metric_kwds` and `random_state` passed to `sc.pp.neighbors()` are ignored when a transformer instance is used. The plan now requires those effective values on the estimator, matching estimator and graph-extraction neighbor counts, separately specified Scanpy representation/connectivity settings, and capture of actual effective parameters. It retains no fallback to another neighbor-search algorithm or clustering algorithm. [Scanpy 1.11.5 neighbors implementation](https://github.com/scverse/scanpy/blob/1.11.5/src/scanpy/neighbors/__init__.py)
3. **Leiden API:** kept explicit Scanpy 1.11.5 Leiden settings, including `random_state`, flavor, directedness, weights, iterations and graph key. Requires exact-version import/API tests. [Scanpy 1.11.5 Leiden implementation](https://github.com/scverse/scanpy/blob/1.11.5/src/scanpy/tools/_leiden.py)
4. **Execution isolation:** added a dedicated pinned one-off container design. It mounts the exact PCA input read-only and only the fresh experiment directory read-write, uses a read-only root, no network and no Docker socket, and does not use the existing ML service whose `/app/data` mount is read-only. The plan adds an exact dependency lock and dedicated Dockerfile as proposed future files; neither was created in this task.
5. **Resource preflight:** added explicit Docker-visible cgroup/memory, CPU, output filesystem and temporary-space checks. Preflight status is separated from resource feasibility; idle memory is not treated as proof. Added a stated disk projection with graph/table assumptions and a 2× modeled-output free-space threshold, with the explicit limitation that this estimate is not measured or guaranteed. Added a 90%-of-cgroup-limit for five consecutive samples operational abort threshold, while clearly stating it is not a feasibility guarantee.
6. **Failure states and cleanup:** defined `running`, `failed`, `interrupted`, `validated` and `success` states; staged outputs; final success manifest written last after validations/read-back/hashes; and no legacy `bspai_clustered` marker. Added an explicit dry-run-first cleanup procedure confined to failed/interrupted run-owned files, rejecting unsafe paths and refusing successful runs or source/checkpoint/PCA artifacts.
7. **Tests and scientific boundaries:** expanded the proposed tests to cover CLI modes, API parameter ownership, artifact compatibility, resources, output state, cleanup, graph/label validity and sample/batch composition. Retained the distinction between computational clusters and biological labels, and explicitly states the clustering run cannot establish patient identity or independence.

## API verification and limitations

The Scanpy 1.11.5 tagged source was reviewed. It supports a transformer instance and confirms the call-level ignored-parameter behavior summarized above. The Scanpy 1.11.5 Leiden source confirms the planned explicit `random_state` API.

The exact installed PyNNDescent 0.8.0 environment could not be inspected: Docker API access was denied, and the local host has no PyNNDescent, Scanpy, leidenalg or igraph installed. Public documentation/source available in this review did not provide a verified exact 0.8.0 runtime inspection. Therefore, the revised plan does **not** claim constructor signature or `get_params()` compatibility for the installed container. It requires resolving/pinning PyNNDescent and verifying the constructor, parameter introspection and fit/transform behavior in the exact locked environment before implementation is accepted.

Likewise, H5AD compatibility from AnnData 0.13.4 to 0.12.19 is not established. On-disk encoding tags alone are insufficient. The actual read-only compatibility test in the intended runtime is a hard gate.

## Resource evidence and limits

The previous review recorded host C: free space of 84,862,730,240 bytes (about 79.0 GiB) and a PCA H5AD size of 271,933,342 bytes. Those host figures were not freshly remeasured for this revision and do not establish Docker-visible output or temporary capacity. No live Docker memory, disk or mount measurements were possible in this task.

The revised plan calculates a modeled output budget from the current H5AD size, an explicit sparse graph upper-bound assumption, a capped sample/batch table row estimate, metadata allowance and 2× reserve. The assumptions are stated and must be recomputed against actual input/locked settings at preflight. It is not a measured output size. No 200,000-cell clustering peak memory or runtime is known. The plan therefore does not claim the experiment is feasible; actual Docker measurements and an independently reviewed hard limit/abort policy remain required.

## Unresolved limitations and remaining pre-execution requirements

- Live Docker runtime/version, container memory, disk, temporary storage and mount behavior were unavailable.
- AnnData 0.12.19 versus PCA producer 0.13.4 compatibility remains untested; use matching 0.13.4 or pass an actual target-reader test.
- Exact PyNNDescent 0.8.0 constructor and parameter-snapshot API remain unverified. Resolve the package lock and run focused tests in that environment.
- Exact versions for PyNNDescent, leidenalg, igraph and other relevant dependencies are not in the PCA report and must be pinned and recorded.
- There is no measured 200k clustering memory peak, runtime, output size or temporary-space requirement. The plan's disk model is an explicit projection; Docker-visible capacity still must be measured.
- Project Git status remains unavailable because `git status` reports `fatal: this operation must be run in a work tree`; Docker inspection remains blocked by named-pipe permission. Existing working-tree state cannot be independently audited in this environment.
- The plan has not been independently reviewed after this revision. It must not be treated as approval or authorization to implement/run clustering.

## Validation performed

- Read the original plan and prior review report.
- Rechecked `requirements-ml.txt`, `ml/Dockerfile`, `docker-compose.yml`, and the PCA producer report. Confirmed lower-bound dependency requirements and the ML service's read-only `./data:/app/data:ro` mount.
- Reviewed tagged Scanpy 1.11.5 neighbor and Leiden source for API semantics.
- Confirmed available local Python package inventory does not include Scanpy/PyNNDescent/Leiden packages; no dependencies were installed.
- Attempted `git status --short`; blocked because the path is not recognized as a Git worktree.
- Attempted Docker inspection; blocked by Docker Desktop named-pipe permission.
- No tests were run because this task changed documentation only. No clustering, preprocessing, data reads for expression, or artifact writes occurred.

## Execution status

The revised document remains a plan only. **Clustering was not executed.** The plan is not ready to run until exact dependency/API verification, H5AD compatibility, Docker-visible resource checks, implementation tests, independent review, and separate execution authorization are complete.
