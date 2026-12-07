# Task 10D.90 — NSCLC Evidence Inventory

**Audit date:** 2026-12-07  
**Dataset:** NSCLC, GEO `GSE131907` — Kim et al., *Nature Communications* 2020 (DOI: `10.1038/s41467-020-16164-1`; PMID: `32385277`)  
**Scope:** Read-only inventory of existing local expression matrices, metadata, marker panel coverage, 58-sample / 44-patient GEO reconciliation, resource telemetry, and authoritative independent reference candidates. No existing artifacts, canonical files, or cluster labels were modified.

---

## 1. Local Expression & Provenance Artifacts Inventory

| Artifact | Path | Size (Bytes) | Shape (Cells × Genes) | Matrix Scale & Storage | `obs` / `uns` Key Provenance | Overlap with Canonical `nsclc.h5ad` | Recovery Utility |
|---|---|---:|---|---|---|---|---|
| **Raw UMI text source** | `data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz` | 408,736,818 | 208,506 × 29,634 | Gzipped TSV integer UMI counts | Primary GEO raw deposit; SHA-256 `b44a9c66...a26372` (Task 10D.79) | 208,505/208,505 canonical cells (+1 extra `GGGTCTGTCATAGCAC_NS_03`); 2,000/2,000 HVGs | Primary source; expensive to decompress/re-parse into full H5AD on <1 GiB RAM |
| **Raw annotation table** | `data/raw/GSE131907_Lung_Cancer_cell_annotation.txt.gz` | 1,886,187 | 208,506 rows | Gzipped TSV metadata | Same-study labels (`Sample`, `Sample_Origin`, `Cell_type`, `Cell_type.refined`, `Cell_subtype`) | Exact ID match for all 208,505 canonical cells (Task 10D.79) | Same-study labels only; lacks `patient_id` |
| **GEO log2TPM matrix** | `data/raw/GSE131907_Lung_Cancer_normalized_log2TPM_matrix.rds.gz` | 865,847,230 | 208,506 × 29,634 (GEO spec) | R `.rds.gz` `log2(TPM+1)` | Deposited normalized matrix; not used in BSPAI clustering or `nsclc_v2` | Not parsed locally | Not raw counts; redundant given local `nsclc_raw.h5ad` |
| **Parsed raw H5AD** | `data/processed/nsclc_raw.h5ad` | 2,680,903,530 | **208,506 × 29,634** | **CSR `int32` raw UMI** (`nnz=331,860,266`) | `bspai_nsclc_parse`; `Sample`, `Sample_Origin`, `Cell_type*` | Contains all 208,505 canonical cells in matching subsequence order (+`GGGTCTGTCATAGCAC_NS_03`); 121/122 Sec-2 markers | **Already locally available**; avoids parsing `.txt.gz` |
| **QC raw H5AD** | `data/processed/nsclc.stage_qc.h5ad` | 2,693,202,420 | **208,506 × 29,634** | **CSR `int32` raw UMI** (`nnz=331,860,266`) | `bspai_nsclc_parse`, `bspai_qc`; cell & gene QC metrics (`total_counts`, `n_cells_by_counts`) | Same 208,506 cells and 29,634 genes as `nsclc_raw.h5ad` | Shows `HTR1B` has `n_cells_by_counts=1`, `total_counts=1` |
| **Filtered raw H5AD** | `data/processed/nsclc.stage_filtered.h5ad` | 2,694,837,159 | **208,505 × 27,578** | **CSR `int32` raw UMI** (`nnz=331,856,673`) | `bspai_nsclc_parse`, `bspai_qc`, `bspai_filtered` | **Exact 1-to-1 cell ID and order match** with `nsclc.h5ad` (`208,505/208,505`); exact `total_counts` match; 120/122 Sec-2 markers | **Optimal local raw-count source** for bounded gene-subset screening |
| **Normalized HVG H5AD** | `data/processed/nsclc.stage_hvg.h5ad` | 179,777,221 | 208,505 × 2,000 | CSR `float32` `log1p(CP10k)` (`nnz=17,854,319`) | `bspai_normalized`, `bspai_hvg`, `log1p` | Exact cell & 2,000-HVG alignment with `nsclc.h5ad` | Pre-scaling log-normalized HVG data; still missing 39 panel markers |
| **Canonical NSCLC H5AD** | `data/processed/nsclc.h5ad` | 3,482,003,494 | 208,505 × 2,000 | Dense `float64` scaled/clipped (`max=10`) | `bspai_clustered`, `leiden` (29 clusters), `X_pca` (50 PCs), `neighbors` | Canonical clustering artifact (SHA-256 `99fae241...8aafea0`) | **Not suitable for marker detection** (scaled HVGs; 39 markers absent) |
| **NSCLC v2 raw subset** | `data/processed/nsclc_feat.h5ad` | 1,154,341,104 | 88,144 × 29,634 | CSR `int32` raw UMI (`nnz=142,739,272`) | `bspai_nsclc_feat` (`tLung+nLung` only; 22 samples) | Missing 120,361 cells (`nLN`, `mLN`, `mBrain`, `PE`, `tL/B`) | Covers 22/58 samples only; insufficient for full 29-cluster screening |
| **NSCLC v2 normalized** | `data/processed/nsclc_v2/nsclc_log1p_norm.h5ad` | 348,019,447 | 88,144 × 29,634 | CSR `float32` `log1p(CP10k)` (`nnz=142,739,272`) | `bspai_nsclc_v2`, `patient_id`, `geo_accession` | 22/58 samples (`tLung+nLung`); 12 patients | Descriptive RNA profiling only (22/58 samples) |
| **Cluster assignments & sidecar** | `data/processed/experiments/clustering_v1/nsclc_clusters_v1.csv.gz`, `nsclc_clustering_v1.json` | 1,286,755 / 5,732 | 208,505 rows / 29 clusters | Gzipped CSV + JSON sidecar | `validated_computational`; biological `not_independently_validated` | 0 mismatches vs `nsclc.h5ad` (Task 10D.79) | Preserved untouched |
| **Partial reconstruction** | `data/processed/experiments/NSCLC_raw_reconstruction/.NSCLC_raw_counts_20261206T214046Z_e4564f2d.partial.h5ad` | 144,431,591 | Incomplete CSC (`indptr=(29635,)`) | `int32` CSC, 96,058,476 stored entries (8,000 genes checkpointed) | `run_status_20261206T214046Z_e4564f2d.json`: `FAILED_OR_INCOMPLETE` (`MemoryError` <1 GB RAM) | Diagnostic only; expected final `NSCLC_raw_counts_208505x29634.h5ad` absent | Must not be used for analysis; preserved for audit trail |
| **Specimen-patient crosswalk** | `data/processed/nsclc_v2/specimen_patient_crosswalk.csv` | 2,957 | 22 rows | CSV | 22 `nLung`/`tLung` GEO accessions (`GSM3827114`–`GSM3827135`) -> 12 patients | 36/58 samples unmapped locally; 0 conflicts with GEO | Preserved untouched; full 58/58 GEO mapping documented below |

---

## 2. Spot Verification of Local Raw-Count Matrices & Resource Constraints

- **System telemetry at audit time:** Total physical RAM `15.64 GiB`; available RAM **`0.82 GiB`** (`94%` load); free disk `74.72 GiB`. Because available RAM is below the `1.0 GB` safety floor (`RAM_FLOOR`) enforced in `data/processed/experiments/NSCLC_task_10d_79/build_nsclc_raw_reconstruction.py`, attempting to rewrite a full `208,505 × 29,634` matrix is unsafe and unnecessary.
- **Exact identity checks executed read-only via `h5py` / `anndata.io.read_elem`:**
  - `nsclc.stage_filtered.h5ad` cell IDs (`208,505`), cell order, `Sample`, `Sample_Origin`, `Cell_type`, `Cell_type.refined`, `Cell_subtype`, and `total_counts` match `nsclc.h5ad` **100%** (0 mismatches).
  - `nsclc_raw.h5ad` (`208,506 × 29,634`) contains all `208,505` canonical cells in exact subsequence order plus the single QC-filtered cell `GGGTCTGTCATAGCAC_NS_03` (`NS_03`, `mBrain`), and all `2,000` canonical HVGs.
  - First 5 cells in `nsclc_raw.h5ad` have row UMI sums (`19,928`, `1,382`, `3,214`, `2,990`, `3,880`) matching `nsclc.h5ad` `obs['total_counts']` identically, and `CD3E` counts `[0, 0, 2, 0, 5]` match `GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz` identically.
  - First 1,000 cells of `nsclc.stage_filtered.h5ad` verify integer UMI counts (`all_int=True`) for HVG-dropped markers: `CD3D` (`365/1000`, max `13`), `CD3E` (`319/1000`, max `9`), `CD4` (`155/1000`, max `7`), `NKG7` (`280/1000`, max `52`), `CD68` (`249/1000`, max `79`), `EGFR` (`73/1000`, max `20`), `KRAS` (`193/1000`, max `11`), `TP53` (`98/1000`, max `6`).

---

## 3. Marker Panel v1 Coverage & Defect Inventory (`docs/task_10d_78_nsclc_marker_panel_v1.md`)

`docs/task_10d_78_nsclc_marker_panel_v1.md` states `52` markers (`38` protein-coding + `14` RP/AC/CTD loci), but Section 2 actually contains **129 rows (`122` unique tokens)** across 25 subsections (`2.1`–`2.25`) with **0** RP/AC/CTD loci, and Sections 2+3 contain **143 rows (`123` unique tokens)** including composite `S100A8/A9`.

| Subsection | Lineage | Sec-2 Rows | Canonical `nsclc.h5ad` (2,000 HVGs) | Filtered Raw `stage_filtered` (27,578) | Full Raw `nsclc_raw` (29,634) | Markers Missing in Canonical 2,000 HVGs |
|---|---|---:|---:|---:|---:|---|
| 2.1 | T lymphocytes (pan) | 5 | **0** | **5** | **5** | `CD3D`, `CD3E`, `TRAC`, `CD2`, `CD3G` |
| 2.2 | CD4+ T (helper/naive/Th) | 5 | 1 | **5** | **5** | `CD4`, `IL7R`, `LEF1`, `TCF7` |
| 2.3 | CD8+ T (cytotoxic) | 6 | 5 | **6** | **6** | `NKG7` |
| 2.4 | Exhausted T cells | 6 | 4 | **6** | **6** | `HAVCR2`, `ENTPD1` |
| 2.5 | Treg cells | 5 | 4 | **5** | **5** | `IKZF2` |
| 2.6 | NK cells | 5 | 4 | **5** | **5** | `NKG7` |
| 2.7 | B lymphocytes (naive/follicular) | 5 | 4 | **5** | **5** | `BANK1` |
| 2.8 | Germinal center B cells | 4 | 3 | **4** | **4** | `BCL6` |
| 2.9 | Plasma / antibody-secreting | 6 | 4 | **6** | **6** | `XBP1`, `SDC1` |
| 2.10 | Myeloid (pan) | 6 | 2 | **6** | **6** | `C1QA`, `C1QB`, `TYROBP`, `CD68` |
| 2.11 | Alveolar macrophages | 5 | 3 | **5** | **5** | `PPARG`, `MRC1` |
| 2.12 | Monocytes | 5 | 5 | 5 | 5 | — |
| 2.13 | DCs (conventional) | 5 | 5 | 5 | 5 | — |
| 2.14 | Epithelial (pan) | 4 | 4 | 4 | 4 | — |
| 2.15 | AT2 cells | 5 | 4 | 4 | **5** | `HTR1B` (also absent in `stage_filtered`; `1` UMI in `1` cell in `stage_qc`) |
| 2.16 | AT1 cells | 5 | 4 | **5** | **5** | `PDPN` |
| 2.17 | Airway/Club cells | 5 | 4 | **5** | **5** | `TP63` |
| 2.18 | Ciliated cells | 5 | 3 | **5** | **5** | `DNAH5`, `CFAP161` |
| 2.19 | Endothelial (pan) | 5 | 5 | 5 | 5 | — |
| 2.20 | Tumor endothelium | 4 | 4 | 4 | 4 | — |
| 2.21 | Fibroblasts (pan) | 6 | 5 | **6** | **6** | `PDGFRA` |
| 2.22 | Myofibroblasts | 5 | 4 | **5** | **5** | `TPM1` |
| 2.23 | MAST cells | 5 | 4 | 4 | 4 | `HDH` (absent in all matrices; `HDC` is present in raw/filtered) |
| 2.24 | Oligodendrocytes / Microglia | 6 | 4 | **6** | **6** | `TMEM119`, `P2RY12` |
| 2.25 | Malignant cells (lung) | 6 | **0** | **6** | **6** | `EGFR`, `KRAS`, `TP53`, `MET`, `ERBB2`, `ALK` |
| **Unique Totals** | **25 subsections** | **122 unique** (129 rows) | **83 / 122** | **120 / 122** | **121 / 122** | **39 missing in 2,000 HVGs; 38 valid genes recoverable locally** |

**Panel annotation/curation defects identified (requires qualified human review before formal screening):**
- `52` declared vs `122` unique Section-2 tokens (`123` with Section-3 `S100A8/A9`); `14` RP/AC/CTD loci claimed in Section 4 are absent.
- `HDH` is not present in `nsclc_raw.h5ad` or standard Mast-cell nomenclature (`HDC` histidine decarboxylase is present in both `nsclc_raw.h5ad` and `nsclc.stage_filtered.h5ad`).
- `FCER2` is mislabeled `"Complement receptor type 2 (CD21)"` (`FCER2` is CD23; `CR2` is CD21 — both exist in `nsclc_raw.h5ad` and `nsclc.stage_filtered.h5ad`).
- `AGER` is mislabeled `"Angiotensin II receptor-associated protein"` (that is `AGTRAP`; `AGER` is RAGE).
- Incorrect Ensembl IDs recorded in `task_10d_78_nsclc_marker_panel_v1.md`: e.g., `CD3D` listed `ENSG00000171398` (actual `ENSG00000167286`), `CD3E` listed `ENSG00000182339` (actual `ENSG00000198851`), `CD4` listed `ENSG00000105538` (actual `ENSG00000010610`), `EGFR` listed `ENSG00000146634` (actual `ENSG00000146648`), `TP53` listed `ENSG00000147089` (actual `ENSG00000141510`), `EPCAM` listed `ENSG00000125811` (actual `ENSG00000119888`).

---

## 4. Complete 58-Sample / 44-Patient GEO Reconciliation (`GSE131907`)

Retrieved directly from official NCBI GEO SOFT sample records (`GSM3827114`–`GSM3827171`). **Zero mismatches** occur between GEO `tissue origin abbrevation` and local `Sample_Origin`, or between GEO `patient id` and the 22-row `specimen_patient_crosswalk.csv`. **Zero patient IDs were inferred.**

| GSM Accession | Sample Alias | Verified GEO Patient ID | `Sample_Origin` | Tumor Stage | Canonical Cells | Raw Cells | In Existing `v2` Crosswalk? |
|---|---|---|---|---|---:|---:|---|
| `GSM3827114` | `LUNG_N01` | `P0001` | `nLung` | I | 3,194 | 3,194 | Yes |
| `GSM3827115` | `LUNG_N06` | `P0006` | `nLung` | I | 2,839 | 2,839 | Yes |
| `GSM3827116` | `LUNG_N08` | `P0008` | `nLung` | I | 3,380 | 3,380 | Yes |
| `GSM3827117` | `LUNG_N09` | `P0009` | `nLung` | II | 2,528 | 2,528 | Yes |
| `GSM3827118` | `LUNG_N18` | `P0018` | `nLung` | I | 4,628 | 4,628 | Yes |
| `GSM3827119` | `LUNG_N19` | `P0019` | `nLung` | I | 3,870 | 3,870 | Yes |
| `GSM3827120` | `LUNG_N20` | `P0020` | `nLung` | I | 5,798 | 5,798 | Yes |
| `GSM3827121` | `LUNG_N28` | `P0028` | `nLung` | III | 3,411 | 3,411 | Yes |
| `GSM3827122` | `LUNG_N30` | `P0030` | `nLung` | I | 3,884 | 3,884 | Yes |
| `GSM3827123` | `LUNG_N31` | `P0031` | `nLung` | III | 4,241 | 4,241 | Yes |
| `GSM3827124` | `LUNG_N34` | `P0034` | `nLung` | I | 5,222 | 5,222 | Yes |
| `GSM3827125` | `LUNG_T06` | `P0006` | `tLung` | I | 3,426 | 3,426 | Yes |
| `GSM3827126` | `LUNG_T08` | `P0008` | `tLung` | I | 3,765 | 3,765 | Yes |
| `GSM3827127` | `LUNG_T09` | `P0009` | `tLung` | II | 3,840 | 3,840 | Yes |
| `GSM3827128` | `LUNG_T18` | `P0018` | `tLung` | I | 3,705 | 3,705 | Yes |
| `GSM3827129` | `LUNG_T19` | `P0019` | `tLung` | I | 4,361 | 4,361 | Yes |
| `GSM3827130` | `LUNG_T20` | `P0020` | `tLung` | I | 4,021 | 4,021 | Yes |
| `GSM3827131` | `LUNG_T25` | `P0025` | `tLung` | I | 4,374 | 4,374 | Yes |
| `GSM3827132` | `LUNG_T28` | `P0028` | `tLung` | III | 4,705 | 4,705 | Yes |
| `GSM3827133` | `LUNG_T30` | `P0030` | `tLung` | I | 4,094 | 4,094 | Yes |
| `GSM3827134` | `LUNG_T31` | `P0031` | `tLung` | III | 5,578 | 5,578 | Yes |
| `GSM3827135` | `LUNG_T34` | `P0034` | `tLung` | I | 3,280 | 3,280 | Yes |
| `GSM3827136` | `EBUS_06` | `P1006` | `tL/B` | IV | 2,303 | 2,303 | **No (recovered)** |
| `GSM3827137` | `EBUS_28` | `P1028` | `tL/B` | IV | 5,182 | 5,182 | **No (recovered)** |
| `GSM3827138` | `EBUS_49` | `P1049` | `tL/B` | IV | 1,775 | 1,775 | **No (recovered)** |
| `GSM3827139` | `BRONCHO_58` | `P1058` | `tL/B` | IV | 2,813 | 2,813 | **No (recovered)** |
| `GSM3827140` | `EBUS_10` | `P1010` | `mLN` | IV | 5,144 | 5,144 | **No (recovered)** |
| `GSM3827141` | `BRONCHO_11` | `P1011` | `mLN` | IV | 3,178 | 3,178 | **No (recovered)** |
| `GSM3827142` | `EBUS_12` | `P1012` | `mLN` | IV | 3,115 | 3,115 | **No (recovered)** |
| `GSM3827143` | `EBUS_13` | `P1013` | `mLN` | IV | 3,550 | 3,550 | **No (recovered)** |
| `GSM3827144` | `EBUS_15` | `P1015` | `mLN` | III | 1,105 | 1,105 | **No (recovered)** |
| `GSM3827145` | `EBUS_19` | `P1019` | `mLN` | IV | 2,112 | 2,112 | **No (recovered)** |
| `GSM3827146` | `EBUS_51` | `P1051` | `mLN` | IV | 3,275 | 3,275 | **No (recovered)** |
| `GSM3827147` | `LN_01` | `P2001` | `nLN` | II | 3,626 | 3,626 | **No (recovered)** |
| `GSM3827148` | `LN_02` | `P2002` | `nLN` | I | 3,178 | 3,178 | **No (recovered)** |
| `GSM3827149` | `LN_03` | `P2003` | `nLN` | II | 3,013 | 3,013 | **No (recovered)** |
| `GSM3827150` | `LN_04` | `P2004` | `nLN` | I | 3,092 | 3,092 | **No (recovered)** |
| `GSM3827151` | `LN_05` | `P2005` | `nLN` | I | 3,087 | 3,087 | **No (recovered)** |
| `GSM3827152` | `LN_06` | `P2006` | `nLN` | I | 2,936 | 2,936 | **No (recovered)** |
| `GSM3827153` | `LN_07` | `P2007` | `nLN` | I | 5,713 | 5,713 | **No (recovered)** |
| `GSM3827154` | `LN_08` | `P2008` | `nLN` | I | 4,395 | 4,395 | **No (recovered)** |
| `GSM3827155` | `LN_11` | `P2011` | `nLN` | I | 3,788 | 3,788 | **No (recovered)** |
| `GSM3827156` | `LN_12` | `P2012` | `nLN` | I | 4,618 | 4,618 | **No (recovered)** |
| `GSM3827157` | `EFFUSION_06` | `P1006` | `PE` | IV | 4,884 | 4,884 | **No (recovered)** |
| `GSM3827158` | `EFFUSION_11` | `P1011` | `PE` | IV | 2,943 | 2,943 | **No (recovered)** |
| `GSM3827159` | `EFFUSION_12` | `P1012` | `PE` | IV | 4,224 | 4,224 | **No (recovered)** |
| `GSM3827160` | `EFFUSION_13` | `P1013` | `PE` | IV | 4,441 | 4,441 | **No (recovered)** |
| `GSM3827161` | `EFFUSION_64` | `P1064` | `PE` | IV | 3,812 | 3,812 | **No (recovered)** |
| `GSM3827162` | `NS_02` | `P3002` | `mBrain` | IV | 2,313 | 2,313 | **No (recovered)** |
| `GSM3827163` | `NS_03` | `P3003` | `mBrain` | IV | 2,989 | 2,990 | **No (recovered)** |
| `GSM3827164` | `NS_04` | `P3004` | `mBrain` | IV | 1,904 | 1,904 | **No (recovered)** |
| `GSM3827165` | `NS_06` | `P3006` | `mBrain` | IV | 1,070 | 1,070 | **No (recovered)** |
| `GSM3827166` | `NS_07` | `P3007` | `mBrain` | IV | 5,730 | 5,730 | **No (recovered)** |
| `GSM3827167` | `NS_12` | `P3012` | `mBrain` | IV | 3,182 | 3,182 | **No (recovered)** |
| `GSM3827168` | `NS_13` | `P3013` | `mBrain` | IV | 4,845 | 4,845 | **No (recovered)** |
| `GSM3827169` | `NS_16` | `P3016` | `mBrain` | III | 1,317 | 1,317 | **No (recovered)** |
| `GSM3827170` | `NS_17` | `P3017` | `mBrain` | IV | 2,409 | 2,409 | **No (recovered)** |
| `GSM3827171` | `NS_19` | `P3019` | `mBrain` | IV | 3,300 | 3,300 | **No (recovered)** |

- **Cohort replication structure:** **44 unique patients**: **14** patients contribute 2 samples (`P0006, P0008, P0009, P0018, P0019, P0020, P0028, P0030, P0031, P0034` [`nLung+tLung`]; `P1006` [`tL/B+PE`]; `P1011, P1012, P1013` [`mLN+PE`]) and **30** patients contribute 1 sample. Suffixes alone are *not* unique patient keys (`06` maps to `P0006` in lung vs `P1006` in `EBUS`/`EFFUSION` vs `P3006` in `NS_06`).
- **Four distinct GEO tissue-dissociation protocols (`!Sample_extract_protocol_ch1`):** (1) `nLung`/`tLung` (Miltenyi tumor dissociation kit + GentleMACS); (2) `nLN`/`mLN`/`tL/B` (Collagenase/Hyaluronidase + DNase I); (3) `mBrain` (Collagenase + DNase1 + Dispase1 in DMEM); (4) `PE` (300g spin + 70 µm strainer, no enzymatic digestion).

---

## 5. Per-Cluster True 44-Patient Distribution (Read-Only Assessment)

Evaluated over all `208,505` canonical cells using the verified 58/58 GEO `patient_id` map without changing cluster assignments:

| Cluster | Cells | Samples (/58) | Patients (/44) | Patients ≥20 Cells | Top Patient (Cells, %) | Top `Sample_Origin` (%) | Patient Concentration (>60% Flag) |
|---:|---:|---:|---:|---:|---|---|---|
| 0 | 38,577 | 57 | 43 | 41 | `P1013` (3,196; 8.3%) | `nLN` (39.0%) | Pass |
| 1 | 23,162 | 56 | 42 | 37 | `P1013` (2,749; 11.9%) | `nLN` (40.6%) | Pass |
| 2 | 19,126 | 58 | 44 | 42 | `P0031` (1,734; 9.1%) | `tLung` (31.8%) | Pass |
| 3 | 17,048 | 58 | 44 | 40 | `P1012` (2,211; 13.0%) | `tLung` (28.9%) | Pass |
| 4 | 14,755 | 58 | 44 | 30 | `P0034` (1,832; 12.4%) | `nLung` (66.8%) | Pass |
| 5 | 13,733 | 35 | 24 | 15 | `P0020` (3,327; 24.2%) | `nLung` (86.1%) | Pass (C5 origin >80% flag) |
| 6 | 10,216 | 58 | 44 | 40 | `P1012` (1,344; 13.2%) | `nLung` (36.5%) | Pass |
| 7 | 7,142 | 53 | 40 | 19 | `P3013` (1,504; 21.1%) | `nLN` (62.0%) | Pass |
| 8 | 6,577 | 35 | 30 | 13 | `P3004` (1,226; 18.6%) | `tLung` (39.5%) | Pass |
| 9 | 6,402 | 56 | 42 | 38 | `P0020` (559; 8.7%) | `tLung` (38.1%) | Pass |
| 10 | 5,393 | 29 | 19 | 14 | `P0030` (1,037; 19.2%) | `nLung` (55.6%) | Pass |
| **11** | 5,193 | 6 | 6 | **1** | **`P3007` (5,187; 99.9%)** | `mBrain` (99.9%) | **Fail (>60% & <3 patients ≥20 cells)** |
| **12** | 4,623 | 7 | 7 | **1** | **`P1028` (4,617; 99.9%)** | `tL/B` (99.9%) | **Fail (>60% & <3 patients ≥20 cells)** |
| 13 | 4,133 | 56 | 42 | 20 | `P0031` (1,353; 32.7%) | `tLung` (41.7%) | Pass |
| 14 | 3,826 | 58 | 44 | 29 | `P0031` (428; 11.2%) | `tLung` (39.9%) | Pass |
| 15 | 3,652 | 45 | 35 | 9 | `P1064` (1,638; 44.9%) | `PE` (87.8%) | Pass (C5 origin >80% flag) |
| 16 | 3,614 | 52 | 40 | 17 | `P0019` (616; 17.0%) | `tLung` (50.8%) | Pass |
| **17** | 2,832 | 6 | 6 | **1** | **`P3012` (2,822; 99.6%)** | `mBrain` (99.9%) | **Fail (>60% & <3 patients ≥20 cells)** |
| **18** | 2,718 | 3 | 3 | **1** | **`P3003` (2,714; 99.9%)** | `mBrain` (99.9%) | **Fail (>60% & <3 patients ≥20 cells)** |
| **19** | 2,433 | 9 | 8 | **1** | **`P0034` (2,415; 99.3%)** | `tLung` (99.7%) | **Fail (>60% & <3 patients ≥20 cells)** |
| 20 | 2,265 | 49 | 39 | 16 | `P0019` (567; 25.0%) | `nLung` (58.9%) | Pass |
| **21** | 2,206 | 1 | 1 | **1** | **`P3017` (2,206; 100.0%)** | `mBrain` (100.0%) | **Fail (100% single patient)** |
| 22 | 1,962 | 56 | 43 | 23 | `P1013` (526; 26.8%) | `mLN` (41.2%) | Pass |
| **23** | 1,686 | 30 | 28 | 3 | **`P1006` (1,388; 82.3%)** | `tL/B` (80.7%) | **Fail (>60% single patient)** |
| **24** | 1,368 | 3 | 3 | **1** | **`P3013` (1,365; 99.8%)** | `mBrain` (99.8%) | **Fail (>60% & <3 patients ≥20 cells)** |
| **25** | 1,290 | 1 | 1 | **1** | **`P1051` (1,290; 100.0%)** | `mLN` (100.0%) | **Fail (100% single patient)** |
| 26 | 960 | 29 | 22 | 11 | `P0018` (171; 17.8%) | `nLung` (71.2%) | Pass |
| 27 | 890 | 49 | 35 | 16 | `P1011` (137; 15.4%) | `PE` (33.1%) | Pass |
| 28 | 723 | 8 | 8 | 6 | `P3016` (395; 54.6%) | `mBrain` (100.0%) | Pass (C5 origin >80% flag) |

---

## 6. Independent NSCLC Reference Investigation

**Primary study correction:** `GSE131907` is **Kim et al., *Nature Communications* 2020** (DOI `10.1038/s41467-020-16164-1`), *not* Lambrechts et al. (*Nat Med* 2018), correcting the misattribution in `Task 10D.77` and `Task 10D.78`. **No independent NSCLC reference dataset is present locally (`0` downloaded, `0` processed, `0` C7 comparisons performed).**

| Reference Study | Verified Accession(s) | Publication & Verified DOI | Tissue Composition & Scale | Sample Metadata & Annotation Availability | Independence from `GSE131907` | Local Availability |
|---|---|---|---|---|---|---|
| **Lambrechts et al.** (*Nat Med* 2018) | `E-MTAB-6149`, `E-MTAB-6653` (ArrayExpress / BioStudies) | *Phenotype molding of stromal cells in the lung tumor microenvironment*, DOI `10.1038/s41591-018-0096-5` | NSCLC tumor + matched non-malignant lung; 52,698 discovery + 40,250 validation cells | 52 stromal/immune/epithelial cell subtypes annotated; sample/patient metadata in ArrayExpress | **Independent** (distinct Belgian/KU Leuven cohort vs Korean `GSE131907`) | **Not local** (requires download & inspection) |
| **Zilionis et al.** (*Immunity* 2019) | `GSE127465` (GEO) | *Single-Cell Transcriptomics of Human and Mouse Lung Cancers...*, DOI `10.1016/j.immuni.2019.03.009` | Human NSCLC tumor + blood (7 patients) + mouse models | 25 tumor-infiltrating myeloid (TIM) states + broad immune/stromal/epithelial labels; patient IDs in GEO | **Independent** (distinct US/European cohort; previously mislabeled "Han et al." in Task 10D.78) | **Not local** (requires download & inspection) |
| **Leader et al.** (*Cancer Cell* 2021) | `GSE154826` (GEO; `PRJNA609924`) | *Single-cell analysis of human non-small cell lung cancer lesions...*, DOI `10.1016/j.ccell.2021.10.009` | Early-stage NSCLC lesions (tumor + normal); 361,929 cells, 35 lesions | scRNA-seq + CITE-seq + TCR-seq; LCAM/immune/epithelial/stromal labels & lesion metadata | **Independent** (Mount Sinai cohort) | **Not local** (requires download & inspection) |
| **Bischoff et al.** (*Oncogene* 2021) | Code Ocean DOI `10.24433/CO.0121060` | *Single-cell RNA sequencing reveals distinct tumor microenvironmental patterns in lung adenocarcinoma*, DOI `10.1038/s41388-021-02054-3` | Human LUAD tumor + normal lung controls | Annotated LUAD epithelial & TME populations (`CP2E`/`N3MC` patterns) | **Independent** (Charité Berlin cohort) | **Not local** (requires download & inspection) |
| **Travaglini et al.** (*Nature* 2020) | Synapse `syn21041850` | *A molecular cell atlas of the human lung from single cell RNA sequencing*, DOI `10.1038/s41586-020-2922-4` | Normal/healthy human lung + blood (~75,000 cells) — **no tumor** | 58 molecular cell types; previously misattributed to `GSE135893`/`GSE122960` in Task 10D.78 | **Independent** (healthy reference only; cannot validate malignant tumor clusters) | **Not local** (requires Synapse download) |
| **Salcher et al. (LuCA)** (*Cancer Cell* 2022) & **Sikkema et al. (HLCA)** (*Nat Med* 2023) | `icbi-lab/luca` / CELLxGENE; HLCA DOI `10.1038/s41591-023-02327-2` | LuCA DOI `10.1016/j.ccell.2022.10.008` (>1.2M cells, 309 patients, 29 datasets); HLCA DOI `10.1038/s41591-023-02327-2` | Pan-NSCLC integrated atlas (LuCA); healthy/disease lung atlas (HLCA) | Standardized cell-type ontology & study/donor metadata | **Conditional** — LuCA explicitly **includes `GSE131907`**; `GSE131907` must be excluded before any C7 independence claim | **Not local** |
| **Incorrect/Non-NSCLC Accessions in Task 10D.78** | `GSE135893`, `GSE122960`, `GSE149655` | `GSE135893` (Habermann 2020 fibrosis); `GSE122960` (Reyfman 2019 fibrosis, DOI `10.1164/rccm.201712-2410OC`); `GSE149655` (Dundar 2020 *Cell Stem Cell* KRAS organoids, DOI `10.1016/j.stem.2020.07.022`) | Non-NSCLC fibrosis lung cohorts or KRAS lung organoid model | Misattributed to Travaglini / Wu / Qian LUAD in Task 10D.78 | **Unsuitable / Misattributed** — exclude from NSCLC primary reference plan | **Not local** |
