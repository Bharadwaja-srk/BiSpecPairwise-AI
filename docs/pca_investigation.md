# PCA Investigation Report (historical analysis 2026-10-11/12; PDAC status updated 2026-12-05)

## Current PDAC status (verified 2026-12-05)

PCA completed successfully on 2026-12-01 for the active 200,000-cell / 2,000-HVG
input. The versioned output is a **separate test artifact**, not a replacement
for the canonical input checkpoint:

- Input: `data/processed/experiments/pdac_200k.h5ad`, SHA-256
  `0754ff5c2b68fd344740494f31d1d1e4e10b35d5d498c5323e01027fcb137edf`.
- Execution record: `data/processed/experiments/pdac_200k_pca_report.json`,
  experiment `PDAC_200K_PCA`, status success; all seven recorded validation
  checks pass.
- Output: `data/processed/experiments/pdac_200k_pca_test.h5ad`, SHA-256
  `a7ef4c1539207e958fce87d094d800142f43a89162b68a1c77bf76bfb9310e59`;
  `obsm/X_pca` is `(200000, 50)`. Input/output hashes were rechecked during
  metadata integration.
- The canonical input was not overwritten. No verified clustering output,
  neighbor graph, or Leiden labels exist in the PCA test artifact;
  **clustering remains pending**. This PCA status does not resolve PDAC feature
  provenance or ML-training blockers.

## Historical verdict as of 2026-11-30

At that date, PCA on the active PDAC 200k subset had not been run. The earlier
full 282,767-cell PCA remains postponed until a higher-memory environment is
available. No methodology change was adopted.

> **UPDATE 2026-11-30 — canonical PDAC checkpoint is the 200k subset.**
> `data/processed/experiments/pdac_200k.h5ad` is the verified **200,000-cell
> PDAC subset** (2,000 HVGs, 27 biological samples, CSR float32; markers through
> `bspai_hvg` only; see `data/processed/experiments/pdac_200k_report.json`).
> `data/processed/pancreatic_f32.stage_hvg.h5ad` is retained as a byte-identical
> compatibility copy (same SHA256). The full 282,767-cell source checkpoint is
> preserved unchanged at
> `data/processed/backups/pancreatic_f32.stage_hvg.full_282767_pre_pdac200k.h5ad`;
> use the **backup path** for the full-scale PCA resume below. No `X_pca`,
> `leiden`, or `bspai_pca`/`bspai_clustered` marker exists in the 200k subset.

## Evidence

1. **Controlled 5k-cell A/B** (seeded-random subset of valid
   `smoke1.stage_hvg.h5ad`; `-m 6g`; fresh `ab_*` outputs; exit 0):
   reference vs float32-precast arms produced IDENTICAL results because
   scanpy 1.11.5 upcasts both paths to dense float64 inside `scale`
   (per-arm dtype logs). Scaled diff 0.0; PC corr 1.000000 (50/50);
   variance-ratio diff 0.0; 15-NN Jaccard 1.000000; leiden ARI 1.000000
   (17 vs 17 clusters). Tolerances met trivially — the experiment
   demonstrates the float32 config buys NOTHING (no memory benefit).
2. **Full-scale memory math** (measured, not guessed): dense float64
   282,767x2000 = 4.53 GB + sparse base ~1.5 GB transient + ARPACK
   subspace ~1 GB + checkpoint write buffer ~1.4 GB + neighbors/leiden
   ~1 GB = ~9.5-11 GB peak vs 10g cap -> exit 137 observed. 12g is
   prohibited on the 12.5 GB VM (user decision).
3. **Code path exonerated**: full 89k-cell smoke run reached PASS with
   valid PCA/cluster artifacts; 5k diag passed twice. Deaths were
   cap-exceedance (+ same-day daemon/EIO instability), never logic.

## Preserved state (nothing deleted/overwritten)

Valid: `pancreatic_raw.h5ad`, batch{1,2,3} int64 + batch1 f32, f32 concat
inputs, `pancreatic_f32.stage_{qc,filtered,normalized}.h5ad` (full 282,767),
the canonical active `data/processed/experiments/pdac_200k.h5ad` (200,000-cell
subset), the byte-identical compatibility copy
`data/processed/pancreatic_f32.stage_hvg.h5ad`, the full 282,767-cell HVG backup
`data/processed/backups/pancreatic_f32.stage_hvg.full_282767_pre_pdac200k.h5ad`,
HNSCC outputs, 3 `.bak` partials, `ab_*` + `diag*_` diagnostics.
Redundant but VALID: `pancreatic_f32_raw.batch{1,2,3}.h5ad` (checksummed
equal to originals; removal needs approval).

## Historical 2026-11-30 plan — superseded; do not rerun PCA

The following command was prepared before the December 1 execution and was not
the command that produced the verified PCA test artifact. It would recompute
PCA and is retained only as historical context; do not execute it to update
status. Any future clustering run requires a separate approved, versioned
output and must not overwrite the canonical input.

```powershell
docker run --rm -m 10g --cpus=10 -v "<repo>:/work" -w /work bspai-ml:step3 `
  python -m feature_engineering.preprocessing.run_10x_dataset `
  --tar data/raw/GSE205013_RAW.tar --name pancreatic `
  --out-raw data/processed/pancreatic_f32_raw.h5ad `
  --out data/processed/experiments/pdac_200k_pca.h5ad `
  --qc data/processed/experiments/qc_pdac_200k_pca.json `
  --log data/processed/experiments/log_pdac_200k_pca.txt `
  --resume-stage data/processed/experiments/pdac_200k.h5ad
```

Do not modify `pdac_200k.h5ad` in place. The success criteria above were for the
superseded combined PCA/clustering plan. The December 1 execution verified PCA
only. A PDAC feature store remains a separate later step.

## Resume requirements (higher-memory machine)

- RAM: >= 20 GB host with >= 16g container cap (measured peak ~11 GB +
  headroom for write buffers and daemon overhead).
- Disk: >= 60 GB free (checkpoints ~15 GB + outputs + image).
- Docker: daemon healthy; `bspai-ml:step3` (scanpy 1.11.5 stack) present.
- Pre-flight: h5py metadata validation of the full 282,767-cell backup
  `data/processed/backups/pancreatic_f32.stage_hvg.full_282767_pre_pdac200k.h5ad`
  (282,767 x 2000, markers qc/filtered/normalized/hvg); no other containers;
  pause OneDrive sync during multi-GB writes.
- Exact resume command (DO NOT EXECUTE without approval):
  `docker run --rm -m 12g --cpus=10 -v "<repo>:/work" -w /work bspai-ml:step3`
  `python -m feature_engineering.preprocessing.run_10x_dataset --tar
  data/raw/GSE205013_RAW.tar --name pancreatic --out-raw
  data/processed/pancreatic_f32_raw.h5ad --out data/processed/pancreatic_f32.h5ad
  --qc data/processed/qc_pancreatic_f32.json --log data/processed/log_pancreatic_f32.txt
  --resume-stage data/processed/backups/pancreatic_f32.stage_hvg.full_282767_pre_pdac200k.h5ad`
  (markers skip qc->hvg; only pca+cluster run; atomic writes; RSS logged).
- Success criteria: exit 0, `pancreatic_f32.h5ad` readable with X_pca
  (N,50) + leiden + all six markers, `qc_pancreatic_f32.json` written.
