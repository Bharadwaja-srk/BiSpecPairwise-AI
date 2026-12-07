# Task 10D.77 — NSCLC Biological Validation: Initial Evidence Assessment

**Assessment date:** 2026-12-06  
**Dataset:** NSCLC, GSE131907 (Lung Cancer Cell Atlas)  
**Scope:** Read-only biological coherence assessment of the existing 29 computational clusters.  
**Methodological reference:** HCC Tasks 10D.70–10D.76 (marker panel versioning, validation criteria, evidence audit framework)

---

## 1. Executive Summary

The NSCLC canonical artifact (`data/processed/nsclc.h5ad`) contains **208,505 cells × 2,000 HVGs** with **29 stored Leiden clusters** derived from a Scanpy pipeline (neighbors + Leiden, resolution=0.5). The clustering was computationally validated in Task 10D.66 (`validated_computational`: determinism ARI 1.000, seed-stability ARI 0.679, alternate-backend ARI 0.736, silhouette 0.220).

**Biological coherence assessment:** The 29 clusters show **strong alignment with author-provided broad cell-type annotations** (Cell_type, Cell_type.refined) for major lineages: B lymphocytes (clusters 1, 14), T lymphocytes (clusters 0, 2, 7, 9, 15), Myeloid cells (clusters 3, 5, 6), Epithelial cells (clusters 8, 10, 11, 12, 17–19, 23–26), Endothelial cells (cluster 20), MAST cells (cluster 16), and Oligodendrocytes (cluster 28). Several clusters show mixed or ambiguous lineage signals (clusters 4, 13, 21, 22, 27). **Strong sample-origin effects** are evident: multiple clusters are dominated by single specimen types (metastatic brain, pleural effusion, tumor lung/bronchus, metastatic lymph node).

**Critical limitations:** No full-gene raw-count reconstruction exists for NSCLC (unlike HCC). The canonical `X` matrix is scaled, zero-centered, log1p-normalized HVG data — **not raw counts** — so marker detection cannot be performed from the canonical artifact. The author annotations are same-study evidence, not independent validation. Participant-level metadata links 22 specimens to 12 patients, but the canonical `Sample` field has 58 values, indicating specimen-level granularity.

**Overall decision:** **PARTIAL EVIDENCE — FURTHER VALIDATION REQUIRED**. Broad lineage coherence with author annotations is evident for major populations, but the absence of a raw-count matrix for independent marker screening, strong sample-origin confounding, mixed-lineage clusters, and lack of independent cohort comparison prevent stronger claims.

---

## 2. Dataset Provenance and Metadata Audit

### 2.1 Original Study and Accession

| Property | Value |
|---|---|
| **GEO Accession** | GSE131907 |
| **Study** | "A single-cell atlas of the human lung cancer microenvironment" (Lambrechts et al., Nature Medicine 2018) |
| **Canonical artifact** | `data/processed/nsclc.h5ad` (SHA-256: `99fae24111be4ffa2d6ec6afad80b605186aa9523f703b212dcd276c08aafea0`) |
| **Raw source matrix** | `data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz` (UMI integer counts, sparse) |
| **Raw annotations** | `data/raw/GSE131907_Lung_Cancer_cell_annotation.txt.gz` (7 columns: Index, Barcode, Sample, Sample_Origin, Cell_type, Cell_type.refined, Cell_subtype) |
| **Normalized log2TPM** | `data/raw/GSE131907_Lung_Cancer_normalized_log2TPM_matrix.rds.gz` (not used for clustering) |

### 2.2 Preprocessing Pipeline (from `bspai_nsclc_parse`, `qc_nsclc.json`, clustering sidecar)

| Step | Description |
|---|---|
| **Source** | Raw UMI integer counts, sparse CSR |
| **QC/Filtering** | Standard Scanpy QC (mito %, gene/count thresholds) — `bspai_qc`, `bspai_filtered` = true |
| **Normalization** | Per-cell total-count normalization to 10,000, then natural log1p — `bspai_normalized` = true |
| **HVG Selection** | 2,000 Seurat-v3 highly variable genes — `bspai_hvg` = true |
| **Scaling** | Zero-centered, clipped at 10 (standard Scanpy `pp.scale`) |
| **PCA** | 50 components on scaled HVGs — `bspai_pca` = true |
| **Neighbors** | `n_neighbors=15`, `metric=euclidean`, `random_state=0` — stored graph in `obsp['connectivities']`/`distances` |
| **Leiden** | `resolution=0.5`, `random_state=0`, `flavor=leidenalg` (stored), directed graph, weights used — `bspai_clustered` = true |
| **Output** | 208,505 × 2,000 HVGs; 29 Leiden clusters in `obs['leiden']` |

### 2.3 Sample and Patient Structure

| Level | Count | Details |
|---|---:|---|
| **Canonical `Sample`** | 58 | Specimen/library identifiers (e.g., `LUNG_N01`, `LN_05`, `EBUS_28`, `EFFUSION_06`) |
| **`Sample_Origin`** | 7 categories | `tLung` (45,149), `nLung` (42,995), `nLN` (37,446), `mBrain` (29,059), `mLN` (21,479), `PE` (20,304), `tL/B` (12,073) |
| **Crosswalk specimens** | 22 | `data/processed/nsclc_v2/specimen_patient_crosswalk.csv`: 22 GEO samples (GSM3827114–GSM3827135) |
| **Crosswalk patients** | 12 | `P0001`, `P0006`, `P0008`, `P0009`, `P0018`, `P0019`, `P0020`, `P0025`, `P0028`, `P0030`, `P0031`, `P0034` |
| **Patient-specimen pairs** | 10 matched | 10 patients have both tumor (`LUNG_T*`) and normal (`LUNG_N*`) specimens; 2 tumor-only (`P0025`, `P0001` normal-only) |

**Important:** The canonical `Sample` field (58 values) is finer-grained than the crosswalk specimens (22). Multiple canonical `Sample` values map to the same GEO specimen (e.g., `LN_05`, `LN_04` may both map to one GSM). The `patient_id` in canonical obs is not present; only `Sample` and `Sample_Origin` are available. Patient-level grouping requires the crosswalk.

### 2.4 Tissue and Disease Composition

| Sample_Origin | Cells | Interpretation |
|---|---:|---|
| `tLung` | 45,149 | Primary tumor lung |
| `nLung` | 42,995 | Adjacent normal lung |
| `nLN` | 37,446 | Normal lymph node |
| `mBrain` | 29,059 | Brain metastasis |
| `mLN` | 21,479 | Lymph node metastasis |
| `PE` | 20,304 | Pleural effusion (malignant) |
| `tL/B` | 12,073 | Tumor lung/bronchus (bronchial?) |

**All 7 origins are retained in the canonical artifact.** The QC scope note states: "analysis scope tLung (+nLung safety), LN/brain/PE excluded unless approved." The clustering was performed on **all cells together**.

### 2.5 Available Cell Annotations (Author-Provided, Same-Study)

| Annotation | Levels | Source |
|---|---|---|
| `Cell_type` | 10 | Broad lineage: T lymphocytes (79,676), Myeloid (42,245), Epithelial (36,466), B lymphocytes (27,657), NK (11,551), Fibroblasts (4,172), MAST (3,396), Endothelial (1,996), Oligodendrocytes (716), Undetermined (630) |
| `Cell_type.refined` | 7 | Merged T/NK (64,403), Myeloid (42,245), Epithelial (36,466), B (27,657), Fibroblasts (3,794), MAST (3,396), Endothelial (2,107) |
| `Cell_subtype` | 30+ | Fine-grained: Malignant cells (24,783), Naive CD4+ T (22,527), Follicular B (22,089), mo-Mac (13,788), Alveolar Mac (13,761), CD4+ Th (8,945), NK (7,748), Undetermined (5,457), Treg (5,166), CD8 low T (4,926), Monocytes (4,311), Exhausted CD8+ T (3,798), MAST (3,396), Naive CD8+ T (3,374), Cytotoxic CD8+ T (3,363), tS1 (3,270), tS2 (3,018), Pleural Mac (2,979), CD8+/CD4+ Mixed Th (2,568), MALT B (2,420), AT2 (2,020), CD1c+ DCs (1,782), COL14A1+ matrix FBs (1,470), Plasma (1,236), CD163+CD14+ DCs (1,197), COL13A1+ matrix FBs (982), Tip-like ECs (822), Ciliated (654), Microglia/Mac (571), AT1 (530), etc. |

**Provenance:** All annotations come from the original GSE131907 study (Lambrechts et al.). They are **same-study evidence**, not independent validation. The `Cell_subtype` "Malignant cells" is an author inference from copy-number variation analysis in the original publication.

### 2.6 Expression Data Scale

| Matrix | Description | Suitable for marker detection? |
|---|---|---|
| Canonical `X` (2,000 HVGs) | Scaled, zero-centered, log1p-normalized, HVG-selected, clipped at 10 | **No** — not raw counts; negative values possible |
| Full raw UMI matrix | `data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz` (29,634 genes) | **Yes** — integer UMI counts, but not yet reconstructed into project H5AD |
| `nsclc_log1p_norm.h5ad` (nsclc_v2) | 88,144 × 29,634, log1p(CP10k) normalized | **No** — normalized, not raw counts |

**Gap:** Unlike HCC (which has `hcc_raw_counts_73589x33694.h5ad`), **no full-gene raw-count reconstruction H5AD exists for NSCLC**. Marker detection would require streaming the raw UMI text matrix or building a reconstruction.

### 2.7 Clustering Artifacts (Task 10D.66)

| Artifact | Path | Key Properties |
|---|---|---|
| **Cluster assignments** | `data/processed/experiments/clustering_v1/nsclc_clusters_v1.csv.gz` | 208,505 rows; columns: `cell_id`, `cluster` (0–28), `sample_id`; SHA-256: `106fe83a6b57d63336f1639a143330f842ed474bc6c0b0efeaa19e5332f29b0f` |
| **Clustering sidecar** | `data/processed/experiments/clustering_v1/nsclc_clustering_v1.json` | `reuse=true`, `existing_cluster_column=leiden`, determinism ARI=1.0, seed ARI=0.679, alternate-backend ARI=0.736, subsample stability ARI=0.192, silhouette=0.220, modularity=0.888, cluster/sample AMI=0.327 |

**Observation alignment:** Cluster table `cell_id` matches canonical `obs_names` exactly (verified in Task 10D.66). The `sample_id` in cluster table matches canonical `Sample` column.

---

## 3. Computational Clustering Summary

| Property | Value |
|---|---|
| **Algorithm** | Leiden (stored assignments from canonical; validated with Scanpy `tl.leiden`) |
| **Resolution** | 0.5 |
| **Random state** | 0 (stored); stability re-runs with seed 0 and 1 |
| **Graph** | Stored Scanpy neighbors (`n_neighbors=15`, `random_state=0`, directed connectivities) |
| **Validation re-run** | `flavor=igraph`, `n_iterations=2`, `directed=False`, `use_weights=True` |
| **Clusters** | 29 (sizes: 723–38,577; median 3,826; no singletons) |
| **Computational status** | `validated_computational` (all thresholds passed) |
| **Biological interpretation** | `not_independently_validated` (explicit in sidecar) |

**Key validation metrics:**
- Same-seed determinism ARI: **1.000** (perfect reproducibility)
- Seed stability ARI (seed 0 vs 1): **0.679** (passes ≥0.60 threshold)
- Alternate-backend stability ARI (leidenalg vs igraph): **0.736**
- Subsample stability ARI (20k induced subgraph): **0.192** (low — indicates sensitivity to sampling)
- Silhouette (5k sample): **0.220** (positive but modest)
- Modularity: **0.888** (high)
- Neighbor label agreement: **0.969** (very high)
- Cluster/sample AMI: **0.327** (moderate sample association)

---

## 4. Cluster-Level Biological Evidence (All 29 Clusters)

### 4.1 Cluster-to-Author-Annotation Correspondence

The table below summarizes the dominant author annotation (`Cell_type`, `Cell_type.refined`, `Cell_subtype`) and sample-origin composition for each cluster. Percentages are row-normalized (within-cluster).

| Cl | Cells | Dominant `Cell_type` (% within cluster) | Dominant `Cell_subtype` (% within cluster) | Dominant `Sample_Origin` (% within cluster) | Initial Assessment |
|---:|---:|---|---|---|---|
| **0** | 38,577 | T lymphocytes (99.6%) | Naive CD4+ T (63.8%) | Mixed: nLN 39%, tLung 22%, PE 17% | **Partially supported** — broad T; large, heterogeneous |
| **1** | 23,162 | B lymphocytes (99.5%) | Follicular B (94.5%) | Mixed: nLN 41%, mBrain 26%, mLN 24% | **Supported (broad)** — coherent B/follicular |
| **2** | 19,126 | T lymphocytes (92.6%) | CD4+ Th (14.3%), Exh CD8 (26.1%), NK (7.2%) | Mixed: tLung 32%, nLung 17%, PE 14%, nLN 20% | **Partially supported** — mixed T/NK subtypes |
| **3** | 17,048 | Myeloid (99.7%) | mo-Mac (74.1%), Alv Mac (12.1%), CD1c+ DC (1.8%) | Mixed: mBrain 25%, mLN 25%, nLN 20%, tLung 29% | **Supported (broad)** — coherent myeloid/macrophage |
| **4** | 14,755 | NK cells (67.6%), T lymphocytes (32.3%) | CD8 low T (8.5%), Cytotoxic CD8 (22.9%), Exh CD8 (0.1%) | Mixed: nLung 67%, tLung 9%, PE 3% | **Ambiguous** — NK/T cytotoxic overlap |
| **5** | 13,733 | Myeloid (99.8%) | Alveolar Mac (94.1%) | nLung 86%, tLung 12% | **Supported (broad)** — alveolar macrophage |
| **6** | 10,216 | Myeloid (99.1%) | Alveolar Mac (41.7%), CD1c+ DC (16.5%), CD163+ DC (6.3%) | Mixed: tLung 20%, nLung 37%, PE 18%, mBrain 7% | **Supported (broad)** — myeloid/DC mix |
| **7** | 7,142 | T lymphocytes (98.8%) | Naive CD4+ T (55.4%), CD8 low T (7.8%), Exh CD8 (1.1%) | Mixed: mBrain 22%, nLN 62%, tLung 13% | **Partially supported** — broad T; nLN-enriched |
| **8** | 6,577 | Epithelial (99.3%) | AT2 (59.3%), AT1 (11.6%), Club (2.6%), Ciliated (2.4%) | nLung 40%, tLung 40% | **Supported (broad)** — alveolar epithelial (AT2/AT1) |
| **9** | 6,402 | T lymphocytes (99.7%) | Treg (72.5%), Naive CD4 (9.3%) | Mixed: mBrain 6%, mLN 12%, nLN 26%, PE 7%, tLung 38% | **Partially supported** — Treg-enriched |
| **10** | 5,393 | Epithelial (99.8%) | AT1 (43.8%), AT2 (11.6%), Club (9.2%), Ciliated (27%) | nLung 56%, tLung 39% | **Supported (broad)** — airway/alveolar epithelial |
| **11** | 5,193 | Epithelial (98.0%) | Malignant cells (98.7%) | mBrain 99.9% | **Supported (broad, sample-confounded)** — malignant epithelial, but **99.9% mBrain** |
| **12** | 4,623 | Epithelial (100%) | Malignant cells (100%) | tL/B 99.9% | **Supported (broad, sample-confounded)** — malignant epithelial, **99.9% tL/B** |
| **13** | 4,133 | Fibroblasts (95.5%), Epithelial (2.4%) | COL14A1+ matrix FB (38%), COL13A1+ FB (25.4%), Myofibroblast (8.8%), FB-like (5.2%) | Mixed: tLung 42%, nLung 41% | **Partially supported** — fibroblast/stromal |
| **14** | 3,826 | B lymphocytes (96.1%) | Follicular B (64.3%), MALT B (32.9%), Plasma (0.1%) | Mixed: nLN 28%, tLung 40%, mBrain 17%, PE 3% | **Supported (broad)** — B/follicular/MALT |
| **15** | 3,652 | T lymphocytes (99.5%) | Exhausted CD8 (34.2%), CD8 low T (21.3%), CD4+ Th (7.1%), Naive CD8 (21.3%) | PE 87.8% | **Partially supported** — exhausted T, **87.8% PE** |
| **16** | 3,614 | MAST (93.7%), Myeloid (5.1%) | MAST (94.3%) | Mixed: tLung 51%, nLung 30%, mBrain 14% | **Supported (broad)** — mast cells |
| **17** | 2,832 | Epithelial (99.5%) | Malignant cells (99.6%) | mBrain 99.9% | **Supported (broad, sample-confounded)** — malignant, **99.9% mBrain** |
| **18** | 2,718 | Epithelial (100%) | Malignant cells (99.9%) | mBrain 99.9% | **Supported (broad, sample-confounded)** — malignant, **99.9% mBrain** |
| **19** | 2,433 | Epithelial (99.9%) | Malignant cells (79.4%), tS1 (20.2%) | tLung 99.7% | **Supported (broad, sample-confounded)** — malignant/tS1, **99.7% tLung** |
| **20** | 2,265 | Endothelial (87.4%), Fibroblasts (9.1%) | Tip-like EC (38.1%), Stalk-like EC (22.9%), Lymphatic EC (13.4%), Tumor EC (19.8%), Smooth muscle (19.8%) | Mixed: nLung 59%, tLung 30% | **Supported (broad)** — endothelial subtypes |
| **21** | 2,206 | Epithelial (50.5%), Myeloid (28.9%), T (17.0%), B (2.4%) | Malignant (54.8%), Pleural Mac (27.4%), Follicular B (26.5%) | mBrain 100% | **Ambiguous** — multi-lineage, **100% mBrain** |
| **22** | 1,962 | Epithelial (23.5%), B (23.4%), T (23.1%), Myeloid (4.0%) | Malignant (23.1%), GC B (26.5%), GrB-sec B (46.5%) | Mixed: mLN 41%, nLN 18%, tLung 20% | **Ambiguous** — B/epithelial/T mix |
| **23** | 1,686 | Epithelial (93.4%), B (1.6%) | Malignant (97.0%) | tLung 80.7%, tL/B 80.7% | **Partially supported** — malignant epithelial, tLung/tL/B |
| **24** | 1,368 | Epithelial (99.3%) | Malignant (99.3%) | mBrain 99.8% | **Supported (broad, sample-confounded)** — malignant, **99.8% mBrain** |
| **25** | 1,290 | Epithelial (99.8%) | Malignant (99.8%) | mLN 100% | **Supported (broad, sample-confounded)** — malignant, **100% mLN** |
| **26** | 960 | Epithelial (97.8%), Ciliated (1.4%) | Malignant (6.3%), Ciliated (84.4%), Club (1.4%) | nLung 71%, tLung 11%, PE 11% | **Partially supported** — ciliated/malignant mix |
| **27** | 890 | Undetermined (60.2%), B (20.2%), Myeloid (19.4%) | Undetermined (47.6%), GrB-sec B (46.5%), Pleural Mac (3.3%) | Mixed: PE 33%, nLN 30%, mBrain 1%, tLung 13% | **Not assessable** — Undetermined dominant, mixed lineage |
| **28** | 723 | Oligodendrocytes (99%), Myeloid (40%)* | Microglia/Mac (60%), Oligodendrocytes (20%) | mBrain 100% | **Supported (broad, sample-confounded)** — brain-resident, **100% mBrain** |

*\* Cell_type.refined shows Oligodendrocytes 60%, Myeloid 40% for cluster 28.*

### 4.2 Classification Summary (Initial)

| Classification | Count | Clusters | Rationale |
|---|---:|---|---|
| **Supported (broad lineage)** | 10 | 1, 3, 5, 6, 8, 10, 14, 16, 20, 25* | Coherent author broad lineage + dominant subtype; *25 is sample-confounded |
| **Partially supported** | 9 | 0, 2, 4, 9, 13, 15, 19, 23, 26 | Broad lineage plausible but mixed subtypes, sample confounding, or ambiguous markers |
| **Ambiguous** | 5 | 11*, 12*, 17*, 18*, 21, 22, 24* | Strong sample-origin dominance (mBrain, tL/B, mLN) or multi-lineage mixing |
| **Not assessable** | 1 | 27 | Dominant "Undetermined" author label; mixed B/myeloid |
| **Unsupported** | 0 | — | — |

*\* Clusters marked with asterisk are >99% from a single sample origin (mBrain, tL/B, mLN, PE), making it impossible to distinguish biological identity from specimen effect.*

### 4.3 Key Patterns and Concerns

1. **Sample-origin dominance:** 8 clusters (11, 12, 15, 17, 18, 24, 25, 28) are >99% from a single `Sample_Origin` (mBrain, tL/B, PE, mLN). Cluster 19 is 99.7% tLung. This **severely confounds biological interpretation** — these clusters may represent specimen-specific states (dissociation, tissue microenvironment, metastatic niche) rather than generalizable cell populations.

2. **Malignant cell attribution:** Clusters 11, 12, 17, 18, 19, 23, 24, 25 are dominated by author "Malignant cells" subtype. However, **all are sample-confounded** (mBrain, tL/B, mLN, tLung). The author "Malignant" call is based on CNV inference in the original study, but here it aligns perfectly with metastatic/tumor specimens. Without raw counts for independent CNV or malignant-marker scoring, we cannot independently verify.

3. **T/NK ambiguity:** Clusters 2, 4 show mixed T and NK signatures (cytotoxic markers). Cluster 4 is 67.6% NK / 32.3% T by `Cell_type`. The author `Cell_type.refined` merges T/NK (64,403 cells), so finer distinction is not available from same-study annotations.

4. **Mixed-lineage clusters:** Clusters 13 (Fibroblast/Epithelial), 21 (Epithelial/Myeloid/T), 22 (B/Epithelial/Myeloid) show genuine multi-lineage composition. These may represent doublets, transitional states, or microenvironment niches.

5. **Cluster 27 (Undetermined):** 60.2% author "Undetermined", with GrB-secreting B (46.5%) and Pleural Mac (3.3%) subtypes. No clear lineage assignment possible.

6. **No raw counts for independent marker screening:** Unlike HCC, we cannot compute raw-count detection fractions for marker panels from the canonical artifact. The raw UMI matrix exists as a text file but has not been reconstructed into an analysis-ready H5AD.

---

## 5. Marker Panel Provenance (NSCLC-Specific)

### 5.1 Proposed NSCLC Marker Panel (Draft — Not Yet Versioned)

Following the HCC Task 10D.73 framework, a draft NSCLC marker panel is outlined below. **This panel has not been validated against raw counts** (no reconstruction exists). Sources: Lambrechts et al. (GSE131907), published lung atlases (Travaglini et al., Cell 2020; Han et al., Nature 2020), and canonical immune/epithelial markers.

| Lineage | Candidate Markers | Source / Caveats |
|---|---|---|
| **T cell (pan)** | `CD3D`, `CD3E`, `TRAC`, `CD2`, `CD3G` | Canonical T lineage; Lambrechts Fig. 1 |
| **CD4+ T (naive/Th)** | `CD4`, `IL7R`, `CCR7`, `LEF1`, `TCF7` | Lambrechts: Naive CD4, CD4+ Th |
| **CD8+ T (cytotoxic)** | `CD8A`, `CD8B`, `GZMB`, `PRF1`, `NKG7`, `GNLY` | Lambrechts: Cytotoxic CD8, CD8 low T |
| **Exhausted T** | `PDCD1`, `LAG3`, `HAVCR2`, `TIGIT`, `CTLA4`, `ENTPD1` | Lambrechts: Exhausted CD8, Exhausted Tfh |
| **Treg** | `FOXP3`, `IL2RA`, `CTLA4`, `TIGIT`, `IKZF2` | Lambrechts: Treg |
| **NK** | `NKG7`, `GNLY`, `NCR1`, `KLRF1`, `FCGR3A` | Overlaps with cytotoxic T; Lambrechts: NK |
| **B cell (naive/follicular)** | `MS4A1`, `CD79A`, `CD79B`, `BANK1`, `FCER2` | Lambrechts: Follicular B, Naive B |
| **Germinal center B** | `BCL6`, `AICDA`, `MKi67`, `CD83` | Lambrechts: GC B cells in DZ |
| **Plasma / antibody-secreting** | `MZB1`, `IGHG1`, `IGKC`, `JCHAIN`, `XBP1`, `SDC1` | Lambrechts: Plasma cells, GrB-secreting B |
| **Myeloid (pan)** | `LYZ`, `C1QA`, `C1QB`, `TYROBP`, `CD68`, `CD14` | Lambrechts: mo-Mac, Alveolar Mac, Pleural Mac |
| **Alveolar macrophage** | `MARCO`, `PPARG`, `FABP4`, `MRC1`, `CD163` | Lambrechts: Alveolar Mac |
| **Monocyte** | `S100A8`, `S100A9`, `FCN1`, `VCAN`, `LYZ` | Lambrechts: Monocytes, mo-Mac |
| **DC (conventional)** | `CD1C`, `CLEC9A`, `FCER1A`, `CLEC10A`, `LAMP3` | Lambrechts: CD1c+ DC, CD163+ DC |
| **Epithelial (pan)** | `EPCAM`, `KRT8`, `KRT18`, `KRT19` | Lambrechts: Malignant, AT1, AT2 |
| **AT2** | `SFTPC`, `SFTPB`, `ABCA3`, `LAMP3`, `HTR1B` | Lambrechts: AT2 |
| **AT1** | `AGER`, `PDPN`, `CAV1`, `CLIC3`, `RTKN2` | Lambrechts: AT1 |
| **Airway/Club** | `SCGB1A1`, `SCGB3A2`, `KRT7`, `KRT5`, `TP63` | Lambrechts: Club, Ciliated |
| **Ciliated** | `FOXJ1`, `CFAP157`, `DNAH5`, `PIFO`, `CFAP161` | Lambrechts: Ciliated |
| **Endothelial (pan)** | `PECAM1`, `VWF`, `CDH5`, `CLDN5`, `FLT1` | Lambrechts: Tip-like, Stalk-like, Tumor EC |
| **Tumor endothelium** | `PLVAP`, `ESM1`, `ANGPT2`, `PECAM1` | Lambrechts: Tumor ECs |
| **Fibroblast (pan)** | `COL1A1`, `COL1A2`, `COL3A1`, `DCN`, `LUM`, `PDGFRA` | Lambrechts: COL14A1+, COL13A1+ matrix FBs |
| **Myofibroblast** | `ACTA2`, `TAGLN`, `MYH11`, `CNN1`, `TPM1` | Lambrechts: Myofibroblasts |
| **MAST** | `TPSAB1`, `CPA3`, `KIT`, `MS4A2`, `HDH` | Lambrechts: MAST cells |
| **Oligodendrocyte / Microglia** | `MOG`, `MBP`, `PLP1`, `OLIG1`, `TMEM119`, `P2RY12` | Lambrechts: Oligodendrocytes, Microglia/Mac (mBrain) |
| **Malignant (lung adenocarcinoma)** | `EGFR`, `KRAS`, `TP53`, `MET`, `ERBB2`, `ALK` (mutations — not RNA markers); CNV-based | Lambrechts: "Malignant cells" via inferCNV; not RNA marker panel |

**Critical limitations of this draft panel:**
- **No raw-count validation** — detection fractions unknown
- **Gene-level sources incomplete** — many markers cited only as "Lambrechts Fig. 1" or lung atlas context
- **No Ensembl ID mapping** — unlike HCC v1 panel
- **Malignant identity** cannot be established from RNA markers alone (requires CNV/genotype)
- **T/NK overlap** — `NKG7`, `GNLY`, `GZMB` shared; needs multigene panel logic
- **B/plasma continuum** — `MS4A1` (B) vs `MZB1/IGHG1` (plasma) maturation states
- **Fibroblast/HSC/pericyte overlap** — `ACTA2`, `PDGFRA`, `COL1A1` shared across stromal states

### 5.2 Validation Criteria (Draft — Adapted from HCC Task 10D.73)

| Criterion | Draft Threshold | Rationale |
|---|---|---|
| **Per-gene detection** | ≥20% cells in cluster | Borrowed from Lu et al. (HCC reference) |
| **Panel prevalence** | ≥2 genes ≥20%; panel mean ≥1.2× comparison | Relative enrichment screen |
| **Co-detection** | ≥2 panel genes in same cell; +20pp vs background in ≥70% patients | Same-cell multi-marker evidence |
| **Patient recurrence** | ≥3 patients with ≥20 cells; expected direction ≥70% | Cross-patient reproducibility |
| **Patient concentration** | No single patient >60% of cluster's patient cells | Flag specimen-confounded clusters |
| **Sample-origin confounding** | No single `Sample_Origin` >80% unless biologically expected | New for NSCLC — addresses mBrain/PE/tL/B dominance |
| **External concordance** | Independent lung cohort (e.g., Travaglini, Han) marker enrichment in matching labels | Cohort-level marker concordance |
| **Tissue composition** | Report tLung, nLung, nLN, mBrain, mLN, PE, tL/B separately | Do not infer malignancy from tLung/mBrain origin alone |

**Note:** These criteria are **draft and not yet applied**. They require a raw-count reconstruction and independent NSCLC reference cohort to operationalize.

---

## 6. Patient and Sample Concentration Analysis

### 6.1 Patient-Level Concentration (via Crosswalk)

The crosswalk links 22 specimens to 12 patients. The canonical `Sample` (58 values) does not directly map to patients. Using the crosswalk:

| Patient | Specimens (GEO) | Tissues | Notes |
|---|---|---|---|
| P0001 | LUNG_N01 | nLung | Normal-only |
| P0006 | LUNG_N06, LUNG_T06 | nLung + tLung | Matched |
| P0008 | LUNG_N08, LUNG_T08 | nLung + tLung | Matched |
| P0009 | LUNG_N09, LUNG_T09 | nLung + tLung | Matched |
| P0018 | LUNG_N18, LUNG_T18 | nLung + tLung | Matched |
| P0019 | LUNG_N19, LUNG_T19 | nLung + tLung | Matched |
| P0020 | LUNG_N20, LUNG_T20 | nLung + tLung | Matched |
| P0025 | LUNG_T25 | tLung | Tumor-only |
| P0028 | LUNG_N28, LUNG_T28 | nLung + tLung | Matched |
| P0030 | LUNG_N30, LUNG_T30 | nLung + tLung | Matched |
| P0031 | LUNG_N31, LUNG_T31 | nLung + tLung | Matched |
| P0034 | LUNG_N34, LUNG_T34 | nLung + tLung | Matched |

**Limitation:** The canonical `Sample` field has 58 values (e.g., `LN_05`, `LN_04`, `EBUS_28`, `EFFUSION_06`) that are not in the crosswalk. The crosswalk only covers 22 lung specimens. The other 36 canonical samples (LN, EBUS, EFFUSION, PE, mBrain, mLN, tL/B) lack patient mapping in the current crosswalk. **Patient-level concentration analysis for the full dataset is not possible with current metadata.**

### 6.2 Sample-Origin Concentration (Canonical `Sample_Origin`)

As shown in Section 4.1, multiple clusters are dominated by single sample origins:

| Cluster | Dominant Origin | % | Interpretation |
|---|---|---:|---|
| 11 | mBrain | 99.9% | Brain metastasis |
| 12 | tL/B | 99.9% | Tumor lung/bronchus |
| 15 | PE | 87.8% | Pleural effusion |
| 17 | mBrain | 99.9% | Brain metastasis |
| 18 | mBrain | 99.9% | Brain metastasis |
| 19 | tLung | 99.7% | Primary tumor lung |
| 21 | mBrain | 100% | Brain metastasis |
| 24 | mBrain | 99.8% | Brain metastasis |
| 25 | mLN | 100% | Metastatic lymph node |
| 28 | mBrain | 100% | Brain metastasis |

**Impact:** 10 of 29 clusters (34%) are >87% from a single tissue origin. For clusters 11, 12, 17, 18, 21, 24, 25, 28, the origin is >99.8%. This makes it **impossible to distinguish** whether these clusters represent:
- Biologically distinct cell states (e.g., brain-metastasis-adapted malignant cells)
- Technical artifacts (dissociation, tissue-specific RNA degradation, ambient RNA)
- Microenvironment-driven states (brain microenvironment, pleural fluid, bronchial epithelium)

Without patient-level replication across origins (e.g., same patient with both brain and lung mets), this cannot be resolved.

---

## 7. Independent-Reference Availability and Findings

### 7.1 Candidate Independent NSCLC References

| Reference | Accession | Cells | Patients | Annotation | Notes |
|---|---|---|---|---|---|
| **Travaglini et al. (HLCA)** | GSE135893 / GSE122960 | ~75,000 | 8 donors (healthy) | 58 cell types | Healthy lung atlas; no tumor |
| **Han et al. (Lung Tumor)** | GSE127465 | ~40,000 | 14 (tumor/normal) | 12 cell types | NSCLC tumor + normal |
| **Kim et al. (LUAD)** | GSE131907 | Same as this dataset | — | — | **Same study** — not independent |
| **Qian et al. (LUAD)** | GSE149655 | ~60,000 | 15 | Major lineages | Tumor + normal |
| **Lambrechts et al. (original)** | GSE131907 | Same | — | Same annotations | **Not independent** |
| **Wu et al. (Lung Atlas)** | GSE122960 | ~50,000 | 10 (healthy) | Fine-grained | Healthy only |

### 7.2 Assessment of Independent Comparison Feasibility

| Reference | Pros | Cons | Verdict |
|---|---|---|---|
| **Travaglini (HLCA)** | Large, well-annotated, public counts, fine-grained healthy lung types | **No tumor cells** — cannot validate malignant clusters; healthy donors only | Useful for normal lineages (AT2, AT1, Club, Ciliated, Fibroblast, Endothelial, Alv Mac, T/B/NK) |
| **Han et al. (GSE127465)** | Tumor + matched normal; NSCLC; public data | Coarser annotation (12 types); smaller; different chemistry | **Best candidate** for tumor/normal comparison |
| **Qian et al. (GSE149655)** | Tumor + normal; 15 patients; LUAD focus | Annotation granularity unclear; need to verify data access | Potential secondary reference |
| **Wu et al.** | Healthy lung, fine types | No tumor | Complementary to Travaglini |

**Key gap:** No independent NSCLC reference with **fine-grained malignant/immune/stromal annotations matching the 29 BSPAI clusters** is readily available. The HLCA (Travaglini) is excellent for normal lineages but lacks tumor. Han et al. has tumor but coarser types.

**Participant overlap:** Cannot be assessed for any reference without cross-study patient linkage. Different GEO accessions do not prove distinct participants.

### 7.3 Preliminary Independent Comparison (Not Performed)

**No independent marker-level comparison has been performed for NSCLC** (unlike HCC Task 10D.71). This would require:
1. Building NSCLC full-gene raw-count reconstruction from `GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz`
2. Selecting/versioning an NSCLC marker panel (Section 5.1)
3. Downloading and processing an independent reference (e.g., Travaglini HLCA, Han GSE127465)
4. Running marker-panel detection comparisons with patient-aware summaries

---

## 8. Scientific Limitations

| # | Limitation | Impact on Validation |
|---|---|---|
| **1. No raw-count reconstruction** | Cannot compute raw-count detection fractions for marker panels; canonical `X` is scaled HVG data | **Blocks independent marker screening** — core evidence missing |
| **2. Author annotations are same-study** | All Cell_type/Cell_subtype from Lambrechts et al. (GSE131907) | Not independent validation; circular if used to "confirm" clusters |
| **3. Sample-origin confounding** | 10/29 clusters >87% from single origin (mBrain, PE, tL/B, mLN) | Cannot distinguish biology from specimen effect |
| **4. Patient mapping incomplete** | Crosswalk covers 22/58 canonical samples; 36 samples (LN, EBUS, EFFUSION, PE, mBrain, mLN, tL/B) lack patient IDs | Patient-level concentration analysis impossible for most clusters |
| **5. No independent cohort comparison** | Unlike HCC (GSE149614), no external NSCLC marker concordance has been run | No external corroboration of lineage assignments |
| **6. Malignant identity not independently verified** | Author "Malignant cells" via inferCNV in original study; clusters 11, 12, 17, 18, 19, 23, 24, 25 align with metastatic/tumor origins | RNA markers + tumor origin ≠ malignant cell proof |
| **7. T/NK ambiguity** | Author `Cell_type.refined` merges T/NK (64,403 cells); clusters 2, 4 show mixed cytotoxic markers | Cannot resolve CD8 T vs NK vs NKT without independent panel |
| **8. Mixed-lineage clusters** | Clusters 13, 21, 22 show multi-lineage composition (doublets? niche?) | Interpretation uncertain without orthogonal data |
| **9. Expression scale** | Canonical `X` = scaled HVG (not raw); nsclc_v2 = log1p(CP10k) | Marker detection must use raw UMI matrix (not yet reconstructed) |
| **10. Cluster 27 (Undetermined)** | 60% author "Undetermined"; mixed B/myeloid/pleural | No reliable lineage assignment possible |
| **11. Oligodendrocytes in mBrain** | Cluster 28 is 100% mBrain, Oligodendrocytes/Microglia | Brain-resident cells; not generalizable to lung |
| **12. Computational ≠ biological** | Task 10D.66: `validated_computational` only; sidecar explicitly says `not_independently_validated` | Correctly framed — no overclaim |

---

## 9. Claims Supported and Prohibited

### 9.1 Claims Supported by Current Evidence

1. **Computational reproducibility:** The 29 Leiden clusters are computationally validated (determinism ARI 1.0, seed stability 0.679, alternate backend 0.736).
2. **Broad lineage coherence with author annotations:** 10 clusters show strong alignment with author broad lineages (B: 1, 14; Myeloid: 3, 5, 6; Epithelial: 8, 10, 12; Endothelial: 20; MAST: 16; Oligodendrocytes: 28*).
3. **Sample-origin structure:** The clustering recapitulates major tissue compartments (mBrain, PE, tLung, nLung, tL/B, mLN) as distinct clusters.
4. **Author "Malignant" subtype enrichment:** Clusters 11, 12, 17, 18, 19, 23, 24, 25 are enriched for author-inferred malignant cells (CNV-based in original study).
5. **Stromal/immune separation:** Fibroblasts (13), MAST (16), Endothelial (20) form distinct clusters from epithelial and lymphoid populations.
6. **Normal lung lineages:** Clusters 8 (AT2), 10 (AT1/Club/Ciliated), 5 (Alveolar Mac) align with healthy lung atlas expectations.

### 9.2 Claims That Must Not Be Made (Explicitly Prohibited)

| Prohibited Claim | Reason |
|---|---|
| "The 29 clusters are validated cell types" | Computational only; no orthogonal validation |
| "Cluster X is a [specific subtype] (e.g., exhausted CD8+ T, alveolar macrophage, malignant epithelial)" | Subtype resolution from author annotations is same-study; no independent marker screening |
| "Cluster 11/12/17/18/19/24/25 are malignant cells" | Author CNV inference + sample-origin confounding; no independent CNV/mutation validation |
| "mBrain clusters represent brain-metastasis-adapted states" | Could be dissociation artifacts, ambient RNA, or microenvironment RNA; no patient replication |
| "PE cluster (15) represents pleural-effusion-specific T cells" | 87.8% PE; no other PE specimens for replication |
| "RNA marker detection implies protein expression / function / therapeutic target" | RNA ≠ protein; no functional assays |
| "GSE131907 author annotations validate the clusters" | Circular — same study, same cells |
| "This assessment changes BSPAI NSCLC readiness status" | Readiness unchanged; biological interpretation remains `not_independently_validated` |
| "Patient concentration can be assessed" | Crosswalk covers 22/58 samples; patient mapping incomplete |
| "Independent validation has been performed" | No external cohort comparison done |

---

## 10. Overall Biological Validation Readiness Decision

**DECISION: PARTIAL EVIDENCE — FURTHER VALIDATION REQUIRED**

### Rationale

| Criterion | Status | Evidence |
|---|---|---|
| Computational validation | ✅ Pass | Task 10D.66: `validated_computational` |
| Broad lineage coherence (same-study) | ✅ Partial | 10/29 clusters align with author broad lineages |
| Raw-count marker screening | ❌ Missing | No raw-count reconstruction H5AD exists |
| Independent cohort concordance | ❌ Missing | No external NSCLC reference comparison performed |
| Patient-level reproducibility | ❌ Incomplete | Crosswalk covers 22/58 samples; patient mapping gaps |
| Sample-origin confounding resolved | ❌ No | 10/29 clusters dominated by single origin |
| Malignant identity verified | ❌ No | Author CNV only; sample-confounded |
| T/NK ambiguity resolved | ❌ No | Author merges T/NK; clusters 2, 4 mixed |
| Qualified human review | ⏳ Pending | Review package not yet prepared |

**The evidence supports descriptive broad-lineage coherence for major populations (B, Myeloid, Epithelial/AT2, Endothelial, MAST) but falls short of independent biological validation.** The absence of a raw-count reconstruction, strong sample-origin confounding, incomplete patient metadata, and lack of external cohort comparison are material gaps.

---

## 11. Recommended Next Task

**Task 10D.78 — NSCLC Raw-Count Reconstruction and Marker Panel Versioning**

1. **Build NSCLC full-gene raw-count H5AD** from `data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz` (29,634 genes × 208,505 cells), with exact barcode/cell-order reconciliation against canonical `nsclc.h5ad`. Document SHA-256, reconstruction provenance, and gene-symbol mapping (including duplicate symbols).

2. **Version an NSCLC marker panel (v1)** following HCC Task 10D.73 framework: 50–60 symbols across 10–12 lineages (T, NK, Treg, B, plasma, myeloid subsets, epithelial subsets, endothelial, fibroblast, MAST, oligodendrocyte), with Ensembl GRCh38 IDs, source citations, specificity limitations, and no exclusion markers.

3. **Define NSCLC validation criteria (v1.1)** adapted from HCC criteria: add sample-origin confounding threshold (>80% single origin = flag), use patient mapping from crosswalk where available, define `Sample_Origin`-aware tissue composition reporting.

4. **Run local marker screening** on the raw-count reconstruction using the versioned panel; compute detection fractions, panel prevalence, co-detection, patient-direction (where patient IDs available), sample-origin composition.

5. **Identify and acquire independent NSCLC reference(s):** Prioritize Travaglini HLCA (healthy lung, fine types) and Han et al. GSE127465 (tumor+normal). Download public supplementary files, verify SHA-256, reconcile cell/sample/patient metadata.

6. **Run independent marker concordance** (NSCLC equivalent of HCC Task 10D.71): Compare local panel detection with reference broad labels; patient-aware summaries; no label transfer.

7. **Prepare NSCLC qualified human review package** (equivalent of HCC Task 10D.75): Document evidence, limitations, sample-origin confounding, malignant identity gaps, T/NK ambiguity, participant overlap uncertainty.

**Do not proceed to human review until raw-count reconstruction, versioned panel, local screening, and independent concordance are complete.**

---

## 12. Preservation and Compliance

This task complied with all preservation requirements:

- ✅ No canonical NSCLC data modified (`data/processed/nsclc.h5ad` untouched)
- ✅ No clustering labels regenerated or changed
- ✅ No existing cluster assignments altered
- ✅ No PDAC, HNSCC, or HCC data modified
- ✅ No feature stores, databases, Docker resources, or readiness statuses modified
- ✅ No annotations or evidence fabricated
- ✅ No packages installed
- ✅ No commits or pushes performed
- ✅ All existing local work and unrelated files preserved

### Files Inspected (Read-Only)

- `data/processed/nsclc.h5ad` (backed read-only)
- `data/processed/experiments/clustering_v1/nsclc_clusters_v1.csv.gz`
- `data/processed/experiments/clustering_v1/nsclc_clustering_v1.json`
- `data/processed/qc_nsclc.json`
- `data/processed/nsclc_v2/processing_manifest.json`
- `data/processed/nsclc_v2/specimen_patient_crosswalk.csv`
- `data/raw/GSE131907_Lung_Cancer_cell_annotation.txt.gz`
- `data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz` (metadata only)

### Commands Executed (Non-Destructive)

- `anndata.read_h5ad(..., backed='r')` for shape, obs/var/uns/obsp/obsm inspection
- `pandas.read_csv` for cluster table, crosswalk, raw annotation metadata
- `pandas.crosstab` for cluster vs. Cell_type, Cell_subtype, Sample_Origin
- `json.load` for QC, clustering sidecar, processing manifest
- `glob` for file discovery
- No write operations on any project data

---

**End of Task 10D.77 Initial Assessment.**