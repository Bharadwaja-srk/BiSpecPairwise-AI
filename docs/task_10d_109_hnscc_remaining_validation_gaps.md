# Task 10D.109 — HNSCC Remaining Validation Gaps

**Dataset:** Head and Neck Squamous Cell Carcinoma (HNSCC) — GEO `GSE164690` (`data/processed/hnscc.h5ad`)  
**Scope:** Gap register synthesized from Task 10D.109 independent AI-assisted scientific reassessment (read-only verification of local data and Task 10D.23 / 10D.43 / 10D.49 / 10D.66 / 10D.67 / 10D.68 / 10D.87 / 10D.95 / 10D.96 / 10D.97 artifacts)  
**Preserved biological status:** `PARTIALLY BIOLOGICALLY SUPPORTED — broad-lineage marker support only`  
**Human review status:** **`HUMAN SCIENTIFIC REVIEW PENDING`** (AI-assisted reassessment is not a substitute for qualified human review)

---

## 1. Gap Classification Summary

| Priority | Gap ID | Gap Title | Local Recoverability | Downstream Impact | Status |
|---|---|---|---|---|---|
| **P0 (Critical)** | `GAP-HNSCC-01` | Qualified human scientific review uncompleted | Not recoverable computationally | Blocks final validation decision sign-off | `HUMAN SCIENTIFIC REVIEW PENDING` |
| **P0 (Critical)** | `GAP-HNSCC-02` | `26 / 73` panel genes (all 4 pan-T, all 3 CD4, `NKG7`, `CD8A`, `PECAM1`, `CDH5`, `EPCAM`, `CD68`, `MKI67`) excluded from canonical `2,000`-HVG matrix | **Technically recoverable locally** from existing `hnscc_leiden.h5ad` (`143,441 × 33,545`) via versioned full-gene log-normalization | Blinds `50.16%` of cells (`71,951` cells across `C00`, `C01`, `C03`, `C05`, `C07`, `C10`, `C23`); masks `C00`/`C10`/`C23` T cells | Open — uncomputed on log-normalized full matrix |
| **P0 (Critical)** | `GAP-HNSCC-03` | Zero independent HNSCC single-cell reference datasets staged or compared locally (`GSE103322`, `GSE172577`) | Unavailable locally (requires external acquisition + participant non-overlap audit) | Zero external biological replication or reference mapping concordance | Open — externally blocked |
| **P0 (Critical)** | `GAP-HNSCC-04` | No healthy/normal head-and-neck mucosal tissue reference (`PBL` is peripheral blood; `HN02–HN04` lack `CD45−`) | Unavailable locally (GSE164690 contains blood + tumor fractions only) | Blocks `safety_score`, normal vs CAF fibroblast, and normal vs malignant epithelial comparisons | Open — permanently absent in GSE164690 |
| **P1 (High)** | `GAP-HNSCC-05` | Unresolved `+8,835`-cell discrepancy between GEO/Kürten et al. `134,606` cells and local canonical `143,441` cells | Partially reconciled (`151,680 -> 143,441` local QC of `−8,239` cells verified); external author whitelist absent locally | Cluster fractions and stress/low-UMI populations (`C10` `4,504` cells, `C23` `882`, `C26` `17`) may differ from published cohort | Open — needs author post-QC barcode list |
| **P1 (High)** | `GAP-HNSCC-06` | No malignant-cell orthogonal verification (inferred CNV, somatic genotype, pathology, or author barcode calls) | Inferred CNV could be explored on full-gene counts, but pathology/WES/author labels are absent locally | Blocks malignant vs normal epithelial calls across `C13`, `C14`, `C17`, `C20`, `C21`, `C22`, `C09` | Open |
| **P1 (High)** | `GAP-HNSCC-07` | Single-case dominance in epithelial/plasma clusters (notably `86.2%` `HN01` inside `Supported` Cluster `13`) | Measurable locally; policy decision requires human review | Unweighted `>=3`-case threshold allowed `C13` (`5` cases `>=50` cells) into `Supported` while masking single-patient tumor/batch specificity | Open — flagged for Task 10D.95 human reviewers |
| **P1 (High)** | `GAP-HNSCC-08` | FACS sorting cross-fraction bleed-through & CD45 downregulation (`14.3%–42.8%` `CD45−` in `C00`, `C04`, `C06`, `C18`, `C19`) | Diagnosed in `hnscc_leiden.h5ad`; unmasked/unfiltered in `clustering_v1` and legacy store | Prevents treating GEO `CD45−` library tags as cell-level non-immune truth; requires doublet & cell-level QC filtering | Open |
| **P2 (Moderate)** | `GAP-HNSCC-09` | Low-UMI / high-MT stress (`C10`), heat-shock (`C23`), keratin+`S100A8/A9` (`C09`/`C20`), pDC/cDC (`C16`), and platelet (`C26`) ambiguity | Doublet scoring & full-gene subclustering feasible locally; stress artifact acceptability requires reviewer call | Leaves `23.18%` (`Ambiguous`) + `3.77%` (`Not assessable`) of dataset unresolved without doublet/cell-level tests | Open |
| **P2 (Moderate)** | `GAP-HNSCC-10` | Missing per-cell/per-case clinical covariates (`HPV`, clinical stage, survival/response, unique non-pseudonym IDs) in `obs` | Study summary gives `6 HPV+ / 12 HPV−` treatment-naïve counts; `E1`–`E7`/`L1`–`L2` viral transcripts exist in matrix, but per-case clinical outcome tables are absent | Blocks HPV-stratified statistical analysis, clinical endpoint linkage, and cross-cohort deduplication | Open |
| **P0 (ML/Feature)** | `GAP-HNSCC-11` | Legacy `data/precomputed_features_hnscc.json` (`9` raw-count rows, unvalidated Leiden IDs, `safety_score: NaN`) & zero HNSCC pairwise labels | Zero pairwise labels exist; requires complete feature rebuild only after Gaps `01`–`10` + target approval | Keeps HNSCC `BLOCKED` / `NO-GO` for feature readiness, target ranking, and supervised ML training | Open (`NO-GO`) |

---

## 2. Detailed Gap Analysis and Closure Criteria

### `GAP-HNSCC-01` — Pending Qualified Human Scientific Review (P0)

- **Current evidence:** `docs/task_10d_95_hnscc_human_review_readiness.md`, `docs/task_10d_95_hnscc_human_review_questionnaire.md` (with Task 10D.97 neutral Item 5 correction verified), `docs/task_10d_95_hnscc_reviewer_response_template.md`, and `docs/task_10d_96_hnscc_human_review_package_independent_audit.md`. The response template is completely blank; zero human reviews are recorded.
- **Closure requirement:** Signed evaluations from qualified HNSCC tumor biologists, tumor immunologists, and single-cell computational scientists explicitly addressing Task 10D.95 Items `1–11`, Task 10D.109 `C13` single-case dominance (`86.2%` `HN01`), full-gene count diagnostic implications, and acceptable evidence bars for biological validation.

### `GAP-HNSCC-02` — Canonical `2,000`-HVG Blind Spot Affecting `26 / 73` Panel Markers (P0)

- **Root cause:** `feature_engineering/preprocessing/pipeline.py` applies unconstrained `sc.pp.highly_variable_genes(n_top_genes=2000, subset=True)` (`uns/hvg/flavor='seurat'`), dropping `26` markers (`CD3D`, `CD3E`, `TRAC`, `CD2`, `CD4`, `IL7R`, `LTB`, `CD8A`, `IKZF2`, `NKG7`, `CD37`, `SDC1`, `TYROBP`, `FCER1G`, `CD68`, `CLEC4C`, `CLEC9A`, `XCR1`, `PECAM1`, `CDH5`, `CSPG4`, `EPCAM`, `TP63`, `SOX10`, `MPZ`, `MKI67`) whose `dispersions_norm` fell below `0.9721` across the pooled `143,441`-cell immune/blood/tumor dataset.
- **Verified consequence:** All `26` missing genes are present in `data/processed/hnscc_leiden.h5ad` (`143,441 × 33,545`). Without them in the `2,000`-HVG matrix:
  - `C00` (`24,503`), `C10` (`4,504`), and `C23` (`882`) (`29,889` cells = `20.84%`) showed no positive signal among the `47` present markers despite `58.1%–86.9%` `CD3D` and `59.1%–86.4%` `TRAC` detection in raw counts.
  - `C01` (`15,261`), `C03` (`12,442`), `C05` (`8,549`), and `C07` (`5,810`) (`42,062` cells = `29.32%`) could not separate cytotoxic CD8 T (`C01`/`C03`: `82.7%–83.0%` `CD3D`, `53.5%–60.2%` `CD8A`) from NK (`C07`: `99.9%` `NKG7`, `10.8%` `CD3D`) or confirm `CD3` core co-expression in `C05` (`92.8%` `CD3D`).
  - `C21` (`1,066`)'s abnormally low `EPCAM` (`3.3%` vs `27.8%–59.1%` in other epithelial clusters) alongside `E1`/`E7` viral transcripts was hidden.
- **Closure requirement:** Without mutating canonical `hnscc.h5ad` or `clustering_v1`, compute a separate versioned full-gene normalized evaluation matrix (`normalize_total(1e4)` + `log1p`, unclipped and unscaled) from `hnscc_leiden.h5ad` and report **both** `% nonzero detection` and `normalized log1p expression quantiles (median, IQR)` across all `73` panel genes + `PTPRC` + platelet (`PF4/PPBP/TUBB1`) + stress (`HSPA1A/B/MALAT1`) + viral (`E1–E7/L1–L2`) genes.

### `GAP-HNSCC-03` — Absence of Independent Single-Cell HNSCC Reference Validation (P0)

- **Root cause:** Comprehensive inspection confirms `GSE103322` (Puram et al., *Cell* 2017) and `GSE172577` (Peng et al., *Oral Oncol* 2021) exist locally solely as markdown citations (`docs/task_10d_87_*`). Neither cohort's expression matrix, author cell-type annotation table, nor malignant call set is present locally. (`GSE210287` and `GSE179730` are metadata-only bulk RNA-seq trial audits in Codex Task 10D.49–51.)
- **Closure requirement:** Stage external HNSCC single-cell reference matrices locally with SHA-256 provenance, verify patient non-overlap with `GSE164690`, run quantitative cross-cohort correlation / reference-mapping concordance on comparable log-normalized full-gene matrices, and publish concordance/discordance per cluster.

### `GAP-HNSCC-04` — Absence of Normal Head-and-Neck Reference Tissue (P0)

- **Root cause:** `GSE164690` comprises matched peripheral blood (`PBL`, `18` libraries) and sorted tumor fractions (`CD45+` `18`, `CD45−` `15`). Three cases (`HN02–HN04`) have no `CD45−` specimen at all, and zero healthy head-and-neck mucosal/stromal specimens exist in the archive or repository.
- **Prohibition reinforced:** `PBL` cannot stand in for normal head-and-neck tissue; `CD45−` cannot stand in for benign mucosal stroma/epithelium.
- **Closure requirement:** Either acquire a provenance-verified independent normal human head-and-neck single-cell reference with compatible anatomic site/protocol (if tumor-vs-normal features or CAF-vs-normal-fibroblast contrasts remain required) OR formally retire tumor-vs-normal `safety_score` from any HNSCC schema by scientific-owner decision.

### `GAP-HNSCC-05` — Unresolved `134,606` vs `143,441` vs `151,680` Cell-Count Discrepancy (P1)

- **What is settled:** `data/raw/GSE164690_RAW.tar` `barcodes.tsv.gz` (`51` triplets) sum to exactly `151,680` cells matching `hnscc_raw.h5ad` (`51/51` libraries). BSPAI's `pipeline.py` QC (`min_genes=200`, `min_cells=3`, `mt_pct_max=20.0%`) dropped `8,239` cells (`CD45−: 6,411` [notably `54.99%` of `HN15 CD45−` and `29.53%` of `HN14 CD45−`], `CD45+: 1,509`, `PBL: 319`), yielding `143,441` canonical cells (`qc_hnscc_leiden.json`).
- **What remains open:** GEO `GSE164690` / Kürten et al. 2021 report **`134,606`** analyzed cells — `8,835` fewer than BSPAI's `143,441`. No author post-QC barcode list is stored locally. Notably, BSPAI's low-UMI/high-MT `C10` (`4,504` cells, `med_counts=821.5`, `med_mt=9.22%`, p95 `17.72%`), heat-shock `C23` (`882`), and `C26` (`17`) alone total `5,403` cells, and additional doublets/contaminated cells may account for part of the `+8,835` surplus.
- **Closure requirement:** Retrieve author post-QC barcode list / supplemental cell metadata for `GSE164690`, perform set-intersection audit against BSPAI's `143,441` `obs_names`, quantify which clusters/libraries contain the `+8,835` cells, and test cluster stability/lineage metrics after excluding unretained author cells.

### `GAP-HNSCC-06` — Absent Malignant-Cell Orthogonal Verification (P1)

- **Current evidence:** Clusters `13`, `14`, `17`, `21`, `22` (and epithelial components of `9`, `20`) express keratin transcripts (`KRT5/14/17/19/SFN`) within `CD45−` libraries, and `HN16` `C21` expresses viral `E1`/`E7`. However, normal basal/squamous mucosal keratinocytes also express `KRT5/14/17/19` and `SFN`, and `CD45−` simply captures non-immune cells at tumor resection sites.
- **Closure requirement:** Run inferred chromosomal copy-number variation (`inferCNV` / `copyKAT` with `CD45+`/stromal diploid reference) per cell across full-gene `hnscc_leiden.h5ad`, cross-validate against any retrieved Kürten et al. 2021 author malignant calls, and strictly gate any "malignant epithelial" label on orthogonal genomic/author proof.

### `GAP-HNSCC-07` — Unweighted Case-Breadth Rule & Cluster `13` Case Dominance (P1)

- **Current flaw uncovered:** Task 10D.87's rubric classified `C13` (`3,613` cells, `16` cases with `>=1` cell) as `Supported — broad lineage only` using an unweighted `>=3` case count, even though **`86.2%` (`3,113 / 3,613`) come from `HN01` alone** (`5` cases `>=50` cells; `11` cases `<50`) and secondary `TAGLN=1.17`, `APOE=0.89`, `COL1A1=0.74` co-occur. Meanwhile, `C17` (`77.4%` `HN12`), `C18` (`69.3%` `HN17`), and `C19` (`82.0%` `HN17`) were rated `Partially supported`.
- **Closure requirement:** Define quantitative minimum per-case representation (e.g., `>=3` or `>=5` cases each contributing `>=50` cells and no single case `>50%–60%`) before assigning cohort-recurrent `Supported` status, and present `C13` explicitly for human reviewer adjudication.

### `GAP-HNSCC-08` — FACS Fraction Bleed-Through & Unvalidated Fraction-Aware Filtering (P1)

- **Current evidence:** Verified `hnscc_leiden.h5ad` diagnostics confirm that `CD45−` libraries contribute `14.3%` (`3,500` cells, `82.4% CD3D+`) of `C00`, `21.1%` (`2,042` cells, `74.8% MS4A1+`) of `C04`, `15.1%` (`1,138` cells, `55.2% CD68+`) of `C06`, `39.4%` (`747` cells, `84.2% MZB1+`, `14.1% PTPRC+`) of `C18`, and `42.8%` (`598` cells, `79.4% MZB1+`, `15.1% PTPRC+`) of `C19`.
- **Closure requirement:** Persist `data/hnscc_geo_fraction_manifest.csv` into any future versioned AnnData `obs`, distinguish physiological CD45-loss plasma cells from FACS gating bleed-through (`MS4A1+`/`CD3D+` in `CD45−` libraries), and enforce compartment-aware filtering (`PBL` vs `CD45+` vs `CD45−` vs transcriptionally verified immune/non-immune identities).

### `GAP-HNSCC-09` — Doublet, Stress, and Mixed-Cluster Resolution (`C09`, `C10`, `C16`, `C20`, `C23`, `C26`) (P2)

- **Unresolved mechanisms:**
  - `C09` (`4,526`, `37.2% CD45+ / 62.8% CD45−`, `med_counts=9,732`) and `C20` (`1,087`, `99.2% CD45−`) show elevated epithelial keratins + `S100A8/A9` without single-cell doublet metrics.
  - `C16` (`3,135`) mixes `LILRA4/PLD4/PTCRA/JCHAIN/MZB1` (pDC) and `FCER1A/CLEC10A/CD1C/LYZ` (cDC2/myeloid) plus missing `CLEC9A`/`XCR1`/`CLEC4C` in HVG space (`28.2%` raw `NKG7` / `21.5%` raw `CD3D`).
  - `C10` (`4,504`, `med_counts=821.5`, `med_mt=9.22%`), `C23` (`882`, `HSPA1A/B` stress), and `C26` (`17`, `PF4/PPBP/TUBB1` platelets) reflect QC/dissociation/residual populations.
- **Closure requirement:** Run cell-level doublet detection (`Scrublet` / `scDblFinder`) on full-gene `hnscc_raw.h5ad`/`hnscc_leiden.h5ad`, perform cell-level `KRT19 × S100A8/A9` and `LILRA4 × CD1C` co-detection checks, and submit `C10`/`C23`/`C26` inclusion policy to human reviewers.

### `GAP-HNSCC-10` — Unattached Case Clinical/HPV Metadata & Unverified Cross-Study Uniqueness (P2)

- **Current gap:** `hnscc.h5ad` `obs` stores only `sample`, `leiden`, and Scanpy QC stats. Per-case `HPV` status (`6+ / 12−` at study level only), anatomic subsite, tumor stage, survival/response outcomes, and unique patient identifiers are missing from local `obs` and feature metadata (`E1/E7` RNA in `C21` `HN16` is transcriptional only, not clinical assay verification).
- **Closure requirement:** Attach verified per-case clinical/HPV metadata from `GSE164690`/Kürten et al. supplement, strictly group all statistical summaries by `HN01–HN18`, and verify non-overlap before external cohort integration.

### `GAP-HNSCC-11` — Blocked Feature Store, Target Governance, and Pairwise Training (P0 ML/Feature Blocker)

- **Current evidence:** `data/precomputed_features_hnscc.json` computes all `9` rows on raw-count `hnscc_leiden.h5ad`, names unvalidated numeric `leiden` clusters (`3, 5, 6, 9, 13, 14, 16, 17, 20`) without PBL exclusion, and leaves `safety_score: NaN`. As documented in Task 10D.88A and Task 10D.104, BSPAI holds **zero accepted HNSCC or cross-indication pairwise labels**, draft targets remain `pending_scientific_approval`, and supervised training/ranking is `NO-GO`.
- **Closure requirement:** Target-universe approval + closure of Gaps `01`–`08` + validated patient-level (`HN01–HN18`) outcome-linked pairwise comparisons before any feature rebuild or model work.

---

## 3. Verification Summary

- Read-only checks preserved all canonical files, matrices, `clustering_v1` labels, `hnscc_cluster_assessment.csv`, `hnscc_marker_summary_v1.csv`, and Task 10D.87/95/96/97 outputs intact.
- Biological validation status remains **`PARTIALLY BIOLOGICALLY SUPPORTED — broad-lineage marker support only`**, and **`HUMAN SCIENTIFIC REVIEW PENDING`**.
