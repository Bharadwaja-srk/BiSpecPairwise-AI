# Dataset Inventory — processing status updated 2026-12-05

Scope: exactly four tumor datasets. Raw archives were integrity-verified in place
on 2026-11-30 (size + SHA-256 + full gzip CRC / TAR payload read); no raw file
was copied, extracted, or modified. PDAC PCA execution evidence was verified
on 2026-12-05. The separate PCA test output is verified; clustering and
feature-store generation remain pending.

## 1. Verified identity table

| Accession | Tumor / subtype | Species | Design (per GEO) | Local archive | Size | Format | Status |
|---|---|---|---|---|---|---|---|
| GSE131907 | NSCLC as lung adenocarcinoma (LUAD); Kim et al. 2020 Nat Commun PMID 32385277 | Homo sapiens | 208,506 cells; 58 samples; 44 pts; primary tumor, LN, brain-mets, pleural effusion + normal lung/LN | `GSE131907_Lung_Cancer_cell_annotation.txt.gz` (1.9 MB) + `..._normalized_log2TPM_matrix.rds.gz` (866 MB) | 0.81 GB | gzipped annotation TSV (verified: 208,506 rows; origins nLung/tLung/tL/B/nLN/mLN/PE/mBrain) + double-gzipped R RDS matrix (magic verified; needs R/pyreadr double-gunzip) | NOT processed (raw verified 2026-11-30); 63-gene coverage check pending |
| GSE205013 | Pancreatic ductal adenocarcinoma (PDAC), primary + liver-metastatic, pre/post-chemo; Werba et al., PMID 36781852 | Homo sapiens | 27 samples (81 files = 27 x barcodes/features/matrix MTX triplets, P01–P27) | `GSE205013_RAW.tar` | 1.96 GB | TAR of 10x MTX (CellRanger-filtered despite "RAW" name, per GEO) | Canonical 200k HVG input remains `data/processed/experiments/pdac_200k.h5ad`; verified 2026-12-01 PCA test output is `data/processed/experiments/pdac_200k_pca_test.h5ad`; **clustering and feature store pending**; full 282,767 preserved in backup |
| GSE164690 | HNSCC, 6 HPV+ / 12 HPV- treatment-naive + matched PBL; Kurten/Ferris | Homo sapiens | 51 samples (153 files = 51 x triplets; HN01+ PBL/CD45p/CD45n fractions); 134,606 cells per GEO | `GSE164690_RAW.tar` | 0.70 GB | TAR of 10x MTX | PROCESSED, PASS (raw verified 2026-11-30) |
| GSE156625 | HCC (hepatocellular carcinoma); Sharma et al. 2020 | Homo sapiens (+fetal/mouse in series — EXCLUDED) | 43 tumor + 14 adjacent (14 HCC pts) per secondary use; file is a scanpy object, not raw counts | `GSE156625_HCCscanpyobj.h5ad.gz` | 0.78 GB | gzipped HDF5 AnnData (inner magic verified) | NOT processed (raw verified 2026-11-30); 63-gene coverage check pending |

GEO sources: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE131907 (and GSE205013, GSE164690, GSE156625); HCA project page for GSE205013 (27 donors, ~139k cells est.).

## 2. Existing processed outputs (preserved, not rerun)

- `data/processed/hnscc_raw.h5ad` (1.45 GB): 151,680 cells x 33,545 genes, 51/51 samples kept.
- `data/processed/hnscc.h5ad` (2.23 GB): 143,441 cells x 2,000 HVG, 27 clusters, full `bspai_*` markers — VALID, keep.
- **Active PDAC checkpoint (canonical input): `data/processed/experiments/pdac_200k.h5ad`** (2026-11-30): verified via h5py as `(200000, 2000)` CSR float32, 27 `obs["sample_id"]` categories, SHA256 `0754ff5c2b68fd344740494f31d1d1e4e10b35d5d498c5323e01027fcb137edf`. Its contents remain unchanged, with markers `bspai_qc`, `bspai_filtered`, `bspai_normalized`, `bspai_hvg`.
- **Separate verified PDAC PCA test output:** `data/processed/experiments/pdac_200k_pca_test.h5ad`; paired report `data/processed/experiments/pdac_200k_pca_report.json`. The report's input hash matches the canonical input; output hash matches the test artifact; `obsm/X_pca` is `(200000, 50)` and all seven recorded PCA validations pass. The output is not promoted over the canonical checkpoint and contains no verified clustering result; clustering remains pending.
- `data/processed/pancreatic_f32.stage_hvg.h5ad` is retained as a byte-identical compatibility copy of the active 200k checkpoint (same SHA256), not a second dataset.
- Full 282,767 x 2,000 PDAC source checkpoint preserved at `data/processed/backups/pancreatic_f32.stage_hvg.full_282767_pre_pdac200k.h5ad` (SHA256 `a6086fea168d64d936f4d3208ab180c1203c295dd66937d09199ed011d25ac8b`).
- Raw-to-200k provenance and per-sample counts: `data/processed/experiments/pdac_200k_report.json`. Its recorded `source_checkpoint` path predates promotion; the recorded source SHA256 matches the full backup above.
- `log_hnscc.txt` PASS; `qc_hnscc.json` matches. `log_pancreatic.txt` FAIL only (historical full-run log).

## Raw archive integrity (verified 2026-11-30, in place)

Detailed machine-readable record: `docs/dataset_integrity.json`. Each archive was
hashed and read end-to-end; gzip CRCs/trailers validated and TAR member payloads
read without extraction. No file was modified.

- `GSE131907_Lung_Cancer_cell_annotation.txt.gz` — 1,886,187 B — gzip CRC OK, 1 member, 19,393,444 B decompressed — SHA256 `9d017652a31a489c1f62cacc436936d48a5b07bb554fc0dbe602da7474532205`
- `GSE131907_Lung_Cancer_normalized_log2TPM_matrix.rds.gz` — 865,847,230 B — outer gzip CRC OK, inner gzip magic confirmed (double-wrapped RDS; inner layer not decompressed) — SHA256 `49a0f147d31d2a6cc83275301455e0b3af0614cf939e8d5b0af06691357dbc7a`
- `GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz` — 408,736,818 B — gzip CRC OK, 1 member, 12,386,687,799 B decompressed — SHA256 `b44a9c6635d0b59ec66b5eb6b40b40e7292c3a75aaf8afc4f933eb0550a26372`
- `GSE156625_HCCscanpyobj.h5ad.gz` — 839,086,794 B — gzip CRC OK, 1 member, 1,232,503,523 B decompressed, inner HDF5/AnnData magic confirmed — SHA256 `909463a2a5b32dd831b26bd38f23e9f64fa1856f5d10c2ec6c453cea7152d1bd`
- `GSE164690_RAW.tar` — 753,121,280 B — TAR headers OK, 153 members, 752,988,135 B payload read — SHA256 `697799634ddc0a492b7faa1abdabc41625f5e898bf8a81e45599bf934fba0a67`
- `GSE205013_RAW.tar` — 2,106,501,120 B — TAR headers OK, 81 members, 2,106,432,277 B payload read — SHA256 `7bea292e67750ed6955baeaa49ac8561dfa03a02e39708594eba8beec5371706`

## 3. Known defect (historical; fixed in repo)

`process_10x` in ephemeral `/tmpjob/step3_preprocess.py` (NOT in repo):
`UnboundLocalError: 'batch'` at `batch.append(a)` after writing batch_0 (93,244
cells) — accumulator referenced before assignment on the multi-batch path.
Fix (Phase 2): repo-owned 10x adapter with initialized accumulator + guards,
plus regression test reproducing the shape first. No data discarded: batch_0
checkpoint exists only in lost /tmp; TAR source intact.

> **Status 2026-11-30:** the fix is present in the repo
> (`feature_engineering/preprocessing/mtx10x.py` and `run_10x_dataset.py`).
> The active 200k PDAC checkpoint was derived from the verified HVG batch
> inputs, not from a rerun of this failed command. `log_pancreatic.txt` is kept
> as historical evidence only.

## 4. Exclusion rules (adopted for Phase 2)

- HCC: human HCC tumor + adjacent only; fetal-liver and mouse samples excluded.
- NSCLC: primary-tumor origins for features (tLung); nLung reserved for
  tumor-vs-normal safety; LN/brain/PE origins excluded from primary analysis
  unless a review-approved sensitivity includes them (brain: Oligodendrocytes
  present — non-lung TME).
- PDAC: record pre/post-chemo + primary/liver-met status per sample; default
  primary analysis on pre-treatment primary tumors unless approved otherwise.
- HNSCC: PBL fraction is peripheral blood, not TME — exclude from TME features
  unless approved; CD45 sorting noted (composition analyses biased).
- HCC has adjacent-normal labels (`NormalvsTumor=N`) in its legacy feature
  matrix; the existing HCC store's T/N safety split was independently
  reproduced from that source. HNSCC and PDAC still lack verified tissue-normal
  references; do not substitute HNSCC PBL or mark their safety as available.

## 5. Dependencies and resources

- Required: Python 3.11, scanpy/anndata/leidenalg, pyreadr (RDS), tar/gzip —
  all in `requirements-ml.txt` except system tar/gzip. Local Windows Python
  lacks scanpy (confirmed Phase 0); decided execution environment is
  **Docker Linux containers**.
- Host: 16 GB RAM, 267 GB free on C. Largest single archive 1.96 GB;
  HNSCC precedent peaks ~2.4 GB output + concat memory. Pancreatic full-concat
  (~140k+ cells) is the heaviest planned step — feasible but must run
  containerized with monitored memory.
- **BLOCKER: Docker Desktop daemon is DOWN** (`docker info` fails: missing
  `dockerDesktopLinuxEngine` pipe). Phase 2 containerized work cannot start
  until Docker is running. Alternative (not recommended): local Windows
  scanpy install — env drift risk, needs approval if Docker stays unavailable.

## 6. Coverage status and blockers summary

| Dataset | Identity | Target-gene coverage | Blocker |
|---|---|---|---|
| HNSCC | verified, processed PASS | 63/63 joined (raw var index) | none (preserve outputs) |
| NSCLC | verified (LUAD); raw verified 2026-11-30 | pending (RDS unread pre-R mapping) | needs pyreadr path in container |
| Pancreatic | verified (PDAC); 200k HVG checkpoint active; full-gene 10x archive local | 64/64 audited symbols map in source feature tables; 22/64 remain in active 2,000-HVG checkpoint; per-sample nonzero counts not scanned | explicit sample manifest + target-preserving preprocessing + cell annotation/reference review; no feature store |
| HCC | verified (HCC subset); raw verified 2026-11-30 | pending (63-gene check not run) | Docker down; h5ad already AnnData (validate schema on load) |

Current stop point: the active 200k PDAC checkpoint cannot recover genes
discarded by HVG selection. Use the separate target-preserving pipeline described
in `docs/pdac_readiness.md` after a complete origin/treatment sample manifest is
reviewed. Do not overwrite the active checkpoint. PCA/clustering are not a
substitute for recovering the full-gene target rows. The 10x regression test is
already in the repo.
