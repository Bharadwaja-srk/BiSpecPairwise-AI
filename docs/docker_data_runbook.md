# Docker + Data Runbook for Tomorrow (PREPARED, NOT EXECUTED — needs approval)

## PCA diagnostic evidence (2026-10-11, bounded phase, no full run)

- Controlled input: 5,000 cells from valid `smoke1.stage_hvg.h5ad`, fresh
  `diag_pca_*` outputs, `-m 4g`. Exit 0, wall 1.2 min. PCA 15s @ 0.63 GB RSS;
  cluster 38s @ 0.68 GB. `X_pca` + leiden verified in both checkpoints.
- Full 89k-cell smoke path reached PASS independently (all stage files valid,
  26 clusters, all six markers). PCA code path is CORRECT; earlier death was
  transient cap exceedance (4.15 GB peak inside 4g), not logic.
- Scale densifies float32->float64 (scanpy expected behavior, not a bug).
- Cap policy: 10g for 308k-cell full runs (~8-10 GB projected transient);
  4g proven sufficient through HVG on 89k cells. Keep atomic writes, stage
  checkpoints, RSS logging; pause OneDrive sync during multi-GB writes.

## 0. Preconditions (run first, stop if any fail)

```powershell
docker info --format '{{.ServerVersion}} mem={{.MemTotal}}'
# expect: version + MemTotal >= ~10 GB. If daemon unreachable: start Docker Desktop, wait, retry.
Get-PSDrive C | Select-Object Free   # expect >= ~40 GB free (archives ~4.5 GB + outputs ~15 GB + images)
docker images --format '{{.Repository}}:{{.Tag}} {{.Size}}'  # expect bspai-ml:step3 present (~2.6 GB)
```

### Restore the published PDAC PCA files for the overview

From the repository root, use Git LFS to materialize both files in the host
data directory mounted by Compose. A fresh clone may contain only small text
pointers. The backend checks the input and output hashes and inspects the
embedding before reporting PCA complete.

```powershell
git lfs pull --include="data/processed/experiments/pdac_200k.h5ad,data/processed/experiments/pdac_200k_pca_test.h5ad"
Get-FileHash data/processed/experiments/pdac_200k*.h5ad -Algorithm SHA256
Get-Content data/processed/experiments/pdac_200k_pca_report.json
```

## 1. Pancreatic resume (GSE205013, 27 samples, 308,181 cells)

> **ACTIVE PDAC CHECKPOINT (2026-11-30):** canonical
> `data/processed/experiments/pdac_200k.h5ad` is the verified **200,000-cell
> subset** (2,000 HVGs, 27 biological samples, CSR float32; markers through
> `bspai_hvg` only; see `data/processed/experiments/pdac_200k_report.json`).
> `data/processed/pancreatic_f32.stage_hvg.h5ad` is retained as a byte-identical
> compatibility copy (same SHA256), not a separate dataset. The original full
> 282,767-cell checkpoint is preserved at
> `data/processed/backups/pancreatic_f32.stage_hvg.full_282767_pre_pdac200k.h5ad`.
> **PCA completed on 2026-12-01 in a separate verified test output.** See
> `data/processed/experiments/pdac_200k_pca_report.json` and
> `data/processed/experiments/pdac_200k_pca_test.h5ad`. This did not overwrite
> the active input checkpoint. No clustering output has been verified; do not
> treat this test artifact as a promoted checkpoint or as ML readiness.

Valid inputs (verified, do NOT regenerate): `pancreatic_raw.batch{1,2,3}.h5ad`
(int64), `pancreatic_raw.h5ad`. Peak estimate float32 path: ~7-8 GB -> cap 10g.
The full-concat commands below document a future full rerun; they are **not** the
active 200k dataset and must not be used to replace it.

```powershell
# Step 1a: recast remaining int64 batches to float32 (bounded, ~2.5 GB peak each)
docker run --rm -m 6g --cpus=8 -v "<repo>:/work" -w /work bspai-ml:step3 `
  python -m feature_engineering.preprocessing.run_10x_dataset `
  --tar data/raw/GSE205013_RAW.tar --name pancreatic `
  --out-raw data/processed/pancreatic_raw.h5ad --out data/processed/pancreatic.h5ad `
  --qc data/processed/qc_tmp.json --log data/processed/log_recast2.txt `
  --recast-batches "data/processed/pancreatic_raw.batch*.h5ad"
# verify: new *.f32.h5ad readable (h5py meta), then continue
# Step 1b: concat f32 batches + staged pipeline (single command, checkpoints resume)
docker run --rm -m 10g --cpus=10 -v "<repo>:/work" -w /work bspai-ml:step3 `
  python -m feature_engineering.preprocessing.run_10x_dataset `
  --tar data/raw/GSE205013_RAW.tar --name pancreatic `
  --out-raw data/processed/pancreatic_raw.h5ad --out data/processed/pancreatic.h5ad `
  --qc data/processed/qc_pancreatic.json --log data/processed/log_pancreatic_full.txt `
  --resume-batches "data/processed/pancreatic_raw.batch*.f32.h5ad" --overwrite
# expected: concat 308181 x 36601 -> QC/filter/normalize/HVG/PCA/cluster + qc_pancreatic.json
```
Rollback: stage checkpoints (`pancreatic.stage_*.h5ad`) resume automatically via
uns markers; `.bak` files and raw TAR never touched. On failure: inspect the
stage log tail + new checkpoint sizes before any retry. Do NOT repeat the
identical command without diagnosing (see Phase A PCA notes).

### 1a. Superseded plan — PCA + clustering on the active 200k subset

This command was prepared before the December 1 PCA execution and was not the
command used for the verified test output. It would recompute PCA; keep it as
historical reference and do not execute it merely to update UI status. A future
clustering task must use an approved, separately versioned output and preserve
the canonical input checkpoint.

```powershell
docker run --rm -m 10g --cpus=10 -v "<repo>:/work" -w /work bspai-ml:step3 `
  python -m feature_engineering.preprocessing.run_10x_dataset `
  --tar data/raw/GSE205013_RAW.tar --name pancreatic `
  --out-raw data/processed/pancreatic_f32_raw.h5ad `
  --out data/processed/experiments/pdac_200k_pca.h5ad `
  --qc data/processed/experiments/qc_pdac_200k_pca.json `
  --log data/processed/experiments/log_pdac_200k_pca.txt `
  --resume-stage data/processed/experiments/pdac_200k.h5ad
# superseded expectation: X_pca (200000, 50), leiden clusters, bspai_pca + bspai_clustered;
# do not modify data/processed/experiments/pdac_200k.h5ad in place.
```

The verified December 1 run established PCA only. Clustering and the PDAC
feature store remain unbuilt and must not be claimed until independently
validated.

## 2. HCC (GSE156625, file is scanpy h5ad.gz, NOT raw counts)

```powershell
# inspect-only first: gunzip -c | h5ls equivalent via python h5py metadata read
# load with anndata, keep obs human-HCC-tumor + adjacent only; drop fetal/mouse
# (filter values TBD from obs columns at runtime - record used values in QC)
```
Gate: confirm obs columns contain species/sample-type fields before filtering.

## 3. NSCLC (GSE131907, double-gzipped R RDS matrix + annotation TSV)

Requires pyreadr (in bspai-ml:step3 image — verified present). Adapter needed:
RDS->matrix + GEO annotation join (208,506 rows verified). Draft command shape
TBD after adapter code review tomorrow. Tumor/normal split: tLung vs nLung.

## 4. Services (after data)

```powershell
docker compose build ml rag backend
docker compose up -d postgres ml rag backend
docker compose exec backend python -m pytest tests -q  # container-side suite
curl http://localhost:8000/api/health; curl http://localhost:8001/health; curl http://localhost:8002/health
```
Env needed: `LLM_PROVIDER=ollama` + host Ollama (verified) **or** `OPENAI_API_KEY` /
`OPENROUTER_API_KEY` for a hosted provider (not live-verified: no keys present); mock must be
explicit and is rejected when `RAG_ENV=production`.
`EMBEDDING_*` per `rag/embeddings/model_manifest.json`; model weights download inside the RAG
build (`INSTALL_EMBEDDINGS=true`). Postgres init via `001_init.sql`, then
`backend/app/database/migrations/002_research_reports.sql` (additive; safe to re-run).

## 5. RAG model verification (inside RAG container)

The corpus/ingest/eval scripts are now implemented (see `docs/rag_llm.md`):

```powershell
python scripts/fetch_corpus.py
python scripts/ingest_corpus.py --rag-url http://localhost:8002 --reset
python scripts/evaluate_rag.py --rag-url http://localhost:8002 --top-k 5
# assert get_embedder() with EMBEDDING_PROVIDER=sentence-transformers loads
# NeuML/pubmedbert-base-embeddings@b79526d6, dim 768, fingerprint stable.
```

Executed in this workspace: PubMedBERT loaded inside the container (dim 768,
fingerprint `2b4d832b80c991fa`, 181.9 s including first download); 6 documents /
7 chunks ingested; retrieval eval with PubMedBERT gave Recall@5 0.70 / MRR 0.70
on the pending-manual labels.

The checked-in eval labels are `pending-manual`; metrics are a smoke signal, not proof of
retrieval quality. Fetch failures are recorded in `data/rag_corpus/fetch_report.json` and are
never replaced with invented sources.
