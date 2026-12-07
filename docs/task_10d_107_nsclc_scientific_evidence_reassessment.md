# Task 10D.107 — NSCLC Scientific Evidence Reassessment

**Audit date:** 2026-12-07  
**Scope:** AI-assisted reassessment of NSCLC scientific evidence using existing local artifacts only. No new external research, no reconstruction restart, no marker screening execution, no human review simulation.  
**Authoritative decision (UNCHANGED):** NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED  
**Qualified human review status (UNCHANGED):** HUMAN SCIENTIFIC REVIEW PENDING  

---

## 1. Executive Summary

This reassessment inventories all existing NSCLC source evidence, processed matrices, metadata, marker panels, and validation artifacts from Tasks 10D.77–10D.100. It identifies which biological claims can actually be assessed from available evidence, reassesses the 29 clusters without inventing cell identities, investigates marker-panel discrepancies using local evidence, assesses patient concentration and sample composition, identifies available independent reference datasets, and separates completed evidence checks from partial support, unresolved questions, and unassessable claims.

**Key finding:** The evidence landscape has improved at the *technical provenance and metadata* level (full-gene processed UMI matrices exist locally; 58-sample/44-patient GEO crosswalk is documented), but the *biological validation gates* (C1–C3 marker screening, C4 patient recurrence on panel-expressing cells, C7 independent reference concordance, qualified human review) remain blocked. All 29 clusters remain **Not assessable** for marker-based lineage interpretation.

---

## 2. Evidence Inventory (Source Artifacts)

### 2.1 Raw and Processed Expression Matrices

| Artifact | Path | Dimensions | Storage | Status for Marker Screening |
|---|---|---|---|---|
| Raw UMI text source | `data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz` | 208,506 × 29,634 | Gzipped TSV | Primary source; expensive to re-parse |
| Parsed raw H5AD | `data/processed/nsclc_raw.h5ad` | 208,506 × 29,634 | CSR `int32` | **Available**; 121/122 Sec-2 markers present |
| QC raw H5AD | `data/processed/nsclc.stage_qc.h5ad` | 208,506 × 29,634 | CSR `int32` | **Available**; identical counts to raw |
| Filtered raw H5AD | `data/processed/nsclc.stage_filtered.h5ad` | 208,505 × 27,578 | CSR `int32` | **Optimal** — exact canonical cell alignment; 120/122 Sec-2 markers |
| Normalized HVG H5AD | `data/processed/nsclc.stage_hvg.h5ad` | 208,505 × 2,000 | CSR `float32` log1p(CP10k) | 83/122 Sec-2 markers; missing 39 non-HVG |
| Canonical NSCLC H5AD | `data/processed/nsclc.h5ad` | 208,505 × 2,000 | Dense `float64` scaled/clipped | **Unsuitable** for marker detection (scaled HVGs) |

**Verification:** Read-only HDF5 spot checks confirmed exact integer UMI equality between `nsclc_raw.h5ad` / `nsclc.stage_filtered.h5ad`, `nsclc.h5ad` `obs['total_counts']`, and the raw TXT.GZ source. The `stage_filtered` matrix matches canonical cell IDs, order, `Sample`, `Sample_Origin`, all annotation columns, and `total_counts` 100%.

### 2.2 Metadata and Annotations

| Artifact | Status | Coverage |
|---|---|---|
| Source cell annotation | `data/raw/GSE131907_Lung_Cancer_cell_annotation.txt.gz` | 208,506 rows; same-study labels only |
| Canonical `obs` fields | `Sample` (58), `Sample_Origin` (7), Leiden (29) | Complete for 208,505 cells |
| `patient_id` in canonical | **Absent** | Not in `nsclc.h5ad`, `nsclc_raw.h5ad`, or `stage_filtered.h5ad` |
| Persistent crosswalk CSV | `data/processed/nsclc_v2/specimen_patient_crosswalk.csv` | 22 rows / 12 patients (nLung + tLung only) |
| GEO-derived 58/44 crosswalk | Documented in Task 10D.90 report | 58 samples / 44 patients; **not persisted** as canonical metadata |
| Cluster assignments | `data/processed/experiments/clustering_v1/nsclc_clusters_v1.csv.gz` | 208,505 rows; 29 Leiden clusters; 0 mismatches vs canonical |

### 2.3 Marker Panel Artifacts

| Artifact | Status | Key Defects |
|---|---|---|
| `task_10d_78_nsclc_marker_panel_v1.md` | **Not approved** | Declares 52 markers; Section 2 has 129 rows / 122 unique tokens; ambiguity table adds 1 distinct composite; 143 rows / 123 distinct tokens total. 315 literal `\n` sequences. |
| `task_10d_78_nsclc_validation_criteria_v1_1.md` | Defined; not executed | C1–C8 criteria; C1–C4, C7 require raw counts and approved panel |
| `task_10d_100_nsclc_marker_panel_v2.md` | **Candidate only** | 18 accepted provisional candidates; 102 ambiguous; 1 rejected composite (S100A8/A9); 2 unresolved (FCER2, HDH). Not formally approved. |
| `task_10d_79_nsclc_marker_screening_summary.csv` | 123 rows, all `NOT_RUN` | No detection fractions, normalized expression, co-detection, or patient recurrence calculated |

**Symbol/ID conflicts in v1 (corrected in v2 candidate):**
- `FCER2`: v1 describes as CD21 (complement receptor); actual FCER2 = CD23 (FcεRII); CD21 = CR2
- `AGER`: v1 describes as AGTRAP; actual AGER = RAGE (advanced glycosylation end-product-specific receptor)
- `HDH`: Not an HGNC symbol; `HDC` (histidine decarboxylase) present in all matrices
- Ensembl IDs wrong for: CD3D, CD3E, CD4, EGFR, TP53, EPCAM, RTKN2
- 14 claimed RP/AC/CTD loci: no explicit 14-symbol list found

### 2.4 Validation and Reconstruction Artifacts

| Artifact | Status |
|---|---|
| Expected full reconstruction | `data/processed/experiments/NSCLC_raw_reconstruction/NSCLC_raw_counts_208505x29634.h5ad` — **Absent** |
| Partial reconstruction | `.NSCLC_raw_counts_20261206T214046Z_e4564f2d.partial.h5ad` — 144 MB, 8,000 genes, `FAILED_OR_INCOMPLETE` (RAM guard) |
| Run status JSON | `FAILED_OR_INCOMPLETE`; "Available RAM below 1 GB; stopping stream" |
| Task 10D.79 screening report | "LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED" |

### 2.5 Independent Reference Candidates (None Downloaded/Processed Locally)

| Reference | Accession | Independence | Local Status |
|---|---|---|---|
| Lambrechts et al. (Nat Med 2018) | E-MTAB-6149, E-MTAB-6653 | Independent cohort | Not local |
| Zilionis et al. (Immunity 2019) | GSE127465 | Independent cohort | Not local |
| Leader et al. (Cancer Cell 2021) | GSE154826 | Independent cohort | Not local |
| Bischoff et al. (Oncogene 2021) | Code Ocean | Independent cohort | Not local |
| Travaglini et al. (Nature 2020) | Synapse syn21041850 | Healthy lung only (no tumor) | Not local |
| LuCA / HLCA (2022/2023) | Integrated atlases | **Conditional** — must exclude GSE131907 | Not local |

**Misattributions corrected:** GSE131907 = Kim et al. (Nat Commun 2020), not Lambrechts 2018. GSE135893, GSE122960, GSE149655 are non-NSCLC (fibrosis/organoids).

---

## 3. Assessable Biological Claims from Available Evidence

### 3.1 Claims SUPPORTED by Local Evidence

| Claim | Evidence Basis | Assessment Type |
|---|---|---|
| Canonical artifact exists as 208,505 × 2,000 HVGs with 58 Sample groups and 29 Leiden clusters | Direct H5AD inspection; Task 10D.77 hash verification | Computational/Provenance |
| Computational partition has reported reproducibility: same-seed ARI 1.000, seed stability ARI 0.679, alternate-backend ARI 0.736, silhouette 0.220, modularity 0.888, subsample ARI 0.192 | Task 10D.77 report | Computational (partition structure only) |
| Exact metadata alignment for 208,505 cells: zero mismatches in cell ID, Sample, Sample_Origin, Leiden, author annotations | Task 10D.79 reconciliation; verified here via HDF5 | Provenance/Metadata |
| Same-study author annotation distributions per cluster can be described (e.g., Cluster 1: 99.5% B lymphocytes; Cluster 3: 99.7% Myeloid) | Task 10D.77 / 10D.79 cluster classification table | Descriptive metadata correspondence |
| Sample-origin distributions per cluster can be reported (203-row table: 29 clusters × 7 origins) | Task 10D.79 sample origin assessment CSV | Descriptive metadata |
| Full-gene processed UMI matrices (raw, stage_qc, stage_filtered) exist locally with verified integer counts | Task 10D.90/91 HDF5 inspection; spot UMI verification | Technical provenance |
| 58 GEO samples map to 44 unique patients (14 two-sample, 30 one-sample); zero mismatches with local 22-row crosswalk or Sample_Origin | Task 10D.90 GEO SOFT reconciliation | Source metadata recovery |
| Four distinct tissue dissociation protocols documented in GEO (nLung/tLung Miltenyi; LN/EBUS/Broncho Collagenase/Hyaluronidase; mBrain Collagenase/Dispase1; PE 300g spin) | Task 10D.90 GEO protocol extraction | Technical provenance |
| 12/18 accepted provisional marker candidates present in canonical HVG matrix; 18/18 in full-gene matrices | Task 10D.100 matrix coverage check | Feature availability only |

### 3.2 Claims PARTIALLY SUPPORTED (Descriptive Only, Not Biological Validation)

| Claim | Supporting Evidence | Limitation |
|---|---|---|
| 10 of 29 clusters show broad-lineage correspondence with same-study annotations | Task 10D.77: Clusters 1 (B), 3 (Myeloid), 8 (Epithelial), 10 (Epithelial), 11 (Epithelial), 12 (Epithelial), 13 (Fibroblast), 14 (B), 16 (MAST), 20 (Endothelial) | Same-study labels from same cells; not independent validation |
| 12 clusters exceed 80% single Sample_Origin (C5 flags): 5, 11, 12, 15, 17, 18, 19, 21, 23, 24, 25, 28 | Task 10D.79 sample origin assessment | Flags only; expected-origin exceptions unadjudicated; dissociation protocols confound interpretation |
| 9 clusters show high single-patient concentration (82.3%–100%) under GEO-derived 44-patient map: 11, 12, 17, 18, 19, 21, 23, 24, 25 | Task 10D.90 per-cluster 44-patient tabulation | Descriptive composition finding; does not prove artifact, malignancy, or identity; 8/9 have only 1 patient with ≥20 cells |
| Cluster 8 (Epithelial, 99.3%) and Cluster 10 (Epithelial, 99.8%) are dominated by tLung and nLung respectively | Same-study annotations + Sample_Origin | Origin ≠ malignant identity; no CNV/genotype evidence |
| Canonical HVG matrix contains 83/122 Sec-2 panel tokens | Task 10D.90/100 coverage inventory | Coverage ≠ expression/detection; 39 markers absent from HVGs |

### 3.3 Claims UNSUPPORTED by Current Evidence

| Claim | Why Unsupported |
|---|---|
| All 29 clusters have confirmed NSCLC cell identities / form a validated cell-type taxonomy | No marker screening (C1–C3); all clusters `Not assessable`; no independent reference concordance (C7) |
| Specific cell identities are independently validated | Same-study annotations only; no external cohort comparison |
| Tumor origin (tLung) alone establishes malignant identity | Explicitly prohibited by C5/C6 criteria; no CNV/genotype evidence provided |
| Same-study author annotations independently validate BSPAI clusters | Circular — same study, same cells, same annotations used to define clusters |
| Marker expression, co-detection, normalized expression, or patient-recurrence results were obtained | All 123 marker screening rows `NOT_RUN`; no C1–C4 calculations |
| Independent cohort concordance was completed | Zero external datasets downloaded, harmonized, or compared |
| RNA expression establishes protein expression, function, therapeutic efficacy, or clinical validity | RNA ≠ protein; no orthogonal validation (CITE-seq, IHC, spatial, functional assays) |
| Qualified human review or scientific approval has been obtained | `HUMAN SCIENTIFIC REVIEW PENDING`; no reviewer response in repository |
| The 18 accepted provisional markers (v2) constitute an approved panel | Candidate only; requires scientific-owner and qualified reviewer approval |
| Patient recurrence (C4) has been assessed | C4 requires ≥3 patients with ≥20 **panel-expressing cells**; only cluster-membership counts exist |

### 3.4 Claims NOT ASSESSABLE (Missing Evidence or Structural Blockers)

| Claim | Blocker |
|---|---|
| C1 Per-gene detection fractions for any cluster | No approved panel; screening `NOT_RUN`; raw counts available but panel defective |
| C2 Panel prevalence for any cluster | Depends on valid C1; no approved panel |
| C3 Same-cell co-detection and patient recurrence | Depends on valid panel and C1; no full crosswalk persisted |
| C4 Patient recurrence (formal criterion) | No panel-expressing cell counts by patient; 58/44 map documented but not persisted; 22/58 samples in canonical crosswalk |
| C5 Expected-origin exception adjudication | 12 clusters flagged; 4 dissociation protocols add technical ambiguity; requires expert review |
| C7 Independent reference concordance | No external matrix staged locally; zero cross-study comparisons |
| C8 Final classification (Supported/Partially supported/Ambiguous/Unassessable) | C1–C4 and C7 unassessable → all 29 clusters `Not assessable` by criteria |
| Malignant cell identity via CNV/genotype | Same-study `Cell_subtype="Malignant cells"` relies on original inferCNV; 8 of 9 malignant/origin clusters are 99.3%–100% single-patient dominated |
| Marker panel v1 scientific curation | Requires qualified human review to resolve 52 vs 122/123 discrepancy, HDH, FCER2, AGER, Ensembl IDs |

---

## 4. Reassessment of 29 Clusters (No Invented Identities)

The following table summarizes what can be stated *descriptively* from metadata only, without treating clustering as biological proof or inventing cell identities.

| Cluster | Cells | Same-Study Annotation (Fraction) | Dominant Origin (Fraction) | 44-Patient Map: Top Patient (Fraction) | Patients ≥20 Cells | C5 Origin Flag | C4 Patient Recurrence (Cluster Membership) | Classification (Current) |
|---|---:|---|---|---|---:|---|---|---|
| 0 | 38,577 | T/NK (71.9%) | nLN (39.0%) | P1013 (8.3%) | 41 | No | Pass (≥3 patients) | Not assessable |
| 1 | 23,162 | B lymphocytes (99.5%) | nLN (40.6%) | P1013 (11.9%) | 37 | No | Pass | Not assessable |
| 2 | 19,126 | T/NK (70.4%) | tLung (31.8%) | P0031 (9.1%) | 42 | No | Pass | Not assessable |
| 3 | 17,048 | Myeloid (99.7%) | tLung (28.9%) | P1012 (13.0%) | 40 | No | Pass | Not assessable |
| 4 | 14,755 | T/NK (62.8%) | nLung (66.8%) | P0034 (12.4%) | 30 | No | Pass | Not assessable |
| 5 | 13,733 | Myeloid (99.8%) | nLung (86.1%) | P0020 (24.2%) | 15 | **Yes** (nLung) | Pass | Not assessable |
| 6 | 10,216 | Myeloid (99.1%) | nLung (36.5%) | P1012 (13.2%) | 40 | No | Pass | Not assessable |
| 7 | 7,142 | T/NK (64.4%) | nLN (62.0%) | P3013 (21.1%) | 19 | No | Pass | Not assessable |
| 8 | 6,577 | Epithelial (99.3%) | tLung (39.5%) | P3004 (18.6%) | 13 | No | Pass | Not assessable |
| 9 | 6,402 | T/NK (87.0%) | tLung (38.1%) | P0020 (8.7%) | 38 | No | Pass | Not assessable |
| 10 | 5,393 | Epithelial (99.8%) | nLung (55.6%) | P0030 (19.2%) | 14 | No | Pass | Not assessable |
| **11** | 5,193 | Epithelial (98.0%) | **mBrain (99.9%)** | **P3007 (99.9%)** | **1** | **Yes** (mBrain) | **Fail** (1 patient) | Not assessable |
| **12** | 4,623 | Epithelial (100%) | **tL/B (99.9%)** | **P1028 (99.9%)** | **1** | **Yes** (tL/B) | **Fail** (1 patient) | Not assessable |
| 13 | 4,133 | Fibroblasts (91.5%) | tLung (41.7%) | P0031 (32.7%) | 20 | No | Pass | Not assessable |
| 14 | 3,826 | B lymphocytes (96.1%) | tLung (39.9%) | P0031 (11.2%) | 29 | No | Pass | Not assessable |
| 15 | 3,652 | T/NK (73.1%) | **PE (87.8%)** | P1064 (44.9%) | 9 | **Yes** (PE) | Pass (≥3 patients) | Not assessable |
| 16 | 3,614 | MAST cells (93.7%) | tLung (50.8%) | P0019 (17.0%) | 17 | No | Pass | Not assessable |
| **17** | 2,832 | Epithelial (99.5%) | **mBrain (99.9%)** | **P3012 (99.6%)** | **1** | **Yes** (mBrain) | **Fail** (1 patient) | Not assessable |
| **18** | 2,718 | Epithelial (100%) | **mBrain (99.9%)** | **P3003 (99.9%)** | **1** | **Yes** (mBrain) | **Fail** (1 patient) | Not assessable |
| **19** | 2,433 | Epithelial (99.9%) | **tLung (99.7%)** | **P0034 (99.3%)** | **1** | **Yes** (tLung) | **Fail** (1 patient) | Not assessable |
| 20 | 2,265 | Endothelial (92.6%) | nLung (58.9%) | P0019 (25.0%) | 16 | No | Pass | Not assessable |
| **21** | 2,206 | Epithelial (50.5%) | **mBrain (100%)** | **P3017 (100%)** | **1** | **Yes** (mBrain) | **Fail** (1 patient) | Not assessable |
| 22 | 1,962 | T/NK (37.8%) | mLN (41.2%) | P1013 (26.8%) | 23 | No | Pass | Not assessable |
| **23** | 1,686 | Epithelial (93.4%) | **tL/B (80.7%)** | **P1006 (82.3%)** | **3** | **Yes** (tL/B) | **Fail** (1 dominant) | Not assessable |
| **24** | 1,368 | Epithelial (99.3%) | **mBrain (99.8%)** | **P3013 (99.8%)** | **1** | **Yes** (mBrain) | **Fail** (1 patient) | Not assessable |
| **25** | 1,290 | Epithelial (99.8%) | **mLN (100%)** | **P1051 (100%)** | **1** | **Yes** (mLN) | **Fail** (1 patient) | Not assessable |
| 26 | 960 | Epithelial (97.8%) | nLung (71.2%) | P0018 (17.8%) | 11 | No | Pass | Not assessable |
| 27 | 890 | NA (60.3%) | PE (33.1%) | P1011 (15.4%) | 16 | No | Pass | Not assessable |
| **28** | 723 | NA (99.3%) | **mBrain (100%)** | P3016 (54.6%) | 6 | **Yes** (mBrain) | Pass (≥3 patients) | Not assessable |

**Key observations:**
- 12 clusters have C5 origin flags (>80% single origin)
- 9 clusters fail patient independence at cluster-membership level (>60% from one patient, <3 patients with ≥20 cells)
- Clusters 11, 12, 17, 18, 19, 21, 24, 25 are essentially single-patient/single-origin
- Clusters 15 and 28 are multi-patient despite single-origin dominance
- **All classifications remain `Not assessable`** — no marker evidence exists

---

## 5. Marker Panel Discrepancy Investigation (Local Evidence Only)

### 5.1 Inventory Reconciliation

| Metric | v1 Claim | Actual (Task 10D.90/100 Audit) |
|---|---|---|
| Declared total markers | 52 | — |
| Section 2 table rows | — | 129 |
| Section 2 unique tokens | — | 122 |
| Ambiguity table (Section 3) rows | — | 14 |
| Ambiguity unique tokens | — | 13 (1 composite: S100A8/A9) |
| Combined distinct tokens | — | 123 |
| Claimed RP/AC/CTD loci | 14 | **0 explicit symbols found** |

### 5.2 Matrix Coverage by Token Set

| Matrix | Legacy Tokens (123) | Sec-2 Unique (122) | Accepted v2 Candidates (18) |
|---|---:|---:|---:|
| `nsclc.h5ad` (canonical, 2,000 HVGs) | 83/123 | 83/122 | 12/18 |
| `nsclc.stage_filtered.h5ad` (27,578 genes) | 120/123 | 120/122 | 18/18 |
| `nsclc.stage_qc.h5ad` (29,634 genes) | 121/123 | 121/122 | 18/18 |
| `nsclc_raw.h5ad` (29,634 genes) | 121/123 | 121/122 | 18/18 |

**Missing from canonical HVGs (39 tokens):** CD3D, CD3E, CD3G, TRAC, CD2, CD4, IL7R, LEF1, TCF7, NKG7, CD68, C1QA, C1QB, TYROBP, BANK1, BCL6, XBP1, SDC1, PDPN, TP63, DNAH5, CFAP161, PDGFRA, TPM1, TMEM119, P2RY12, EGFR, KRAS, TP53, MET, ERBB2, ALK, HTR1B, HDH, PPARG, MRC1, HAVCR2, ENTPD1, IKZF2

**Special cases:**
- `HDH`: Absent from all matrices; `HDC` (histidine decarboxylase) present in all four
- `S100A8/A9`: Composite token rejected; individual `S100A8` and `S100A9` present in raw/filtered
- `FCER2` / `CR2`: Both present in raw/filtered; v1 description conflict unresolved
- `HTR1B`: 1 UMI in 1 cell in `stage_qc`; absent from `stage_filtered` (filtered by min_cells)

### 5.3 Status: Panel Not Approved for Screening

The v1 panel is **not suitable** for formal C1–C3 screening due to:
1. Internal inconsistency (52 declared vs 122/123 actual tokens)
2. Symbol/description/Ensembl ID errors (FCER2, AGER, HDH, multiple Ensembl IDs)
3. Malformed Markdown (315 literal `\n` sequences)
4. No scientific-owner or qualified reviewer approval
5. v2 candidate panel (18 accepted, 102 ambiguous, 1 rejected, 2 unresolved) is **not formally approved**

---

## 6. Patient Concentration and Sample Composition Assessment

### 6.1 Crosswalk Status

| Crosswalk | Samples | Patients | Status |
|---|---:|---:|---|
| Persistent CSV (`specimen_patient_crosswalk.csv`) | 22 | 12 | Canonical but incomplete (nLung + tLung only) |
| GEO-derived (Task 10D.90 report) | 58 | 44 | Documented; **not persisted**; Task 10D.91 did not independently re-fetch all 58 GSM records |
| Canonical `obs.patient_id` | — | — | **Absent** from all full-cohort H5ADs |

### 6.2 Patient Concentration Findings (Descriptive Only)

**9 clusters with >60% single-patient dominance and <3 patients with ≥20 cells:**
- Cluster 11: P3007 (99.9%, mBrain) — 1 patient ≥20 cells
- Cluster 12: P1028 (99.9%, tL/B) — 1 patient ≥20 cells
- Cluster 17: P3012 (99.6%, mBrain) — 1 patient ≥20 cells
- Cluster 18: P3003 (99.9%, mBrain) — 1 patient ≥20 cells
- Cluster 19: P0034 (99.3%, tLung) — 1 patient ≥20 cells
- Cluster 21: P3017 (100%, mBrain) — 1 patient ≥20 cells
- Cluster 23: P1006 (82.3%, tL/B+PE) — 3 patients ≥20 cells (1 dominant)
- Cluster 24: P3013 (99.8%, mBrain) — 1 patient ≥20 cells
- Cluster 25: P1051 (100%, mLN) — 1 patient ≥20 cells

**Interpretation guardrails (from Task 10D.90/92/98):**
- These are **descriptive composition findings only**
- They do **not** prove technical artifact, malignancy, or biological identity
- Four dissociation protocols confound C5 origin adjudication
- C4 formal criterion requires **panel-expressing cells** by patient, not cluster membership counts
- Suffixes (e.g., "06") are **not** unique patient keys across origins

### 6.3 Sample Origin Distribution

- 7 origin categories: nLung, tLung, nLN, mLN, tL/B, mBrain, PE
- 12 clusters >80% single origin (C5 flags)
- Origin concentration ≠ patient concentration (e.g., Cluster 15: PE 87.8% but 9 patients ≥20 cells; Cluster 28: mBrain 100% but 6 patients ≥20 cells)
- No expected-origin exceptions adjudicated (0 recorded)

---

## 7. Independent Reference Dataset Availability

| Reference | Verified | Downloaded Locally | Processed for C7 | Independence Notes |
|---|---|---|---|---|
| Lambrechts 2018 (Nat Med) | Yes | No | No | Independent Belgian cohort |
| Zilionis 2019 (Immunity) | Yes | No | No | Independent 7-patient NSCLC + blood |
| Leader 2021 (Cancer Cell) | Yes | No | No | Independent 35-lesion early NSCLC |
| Bischoff 2021 (Oncogene) | Yes | No | No | Independent LUAD cohort |
| Travaglini 2020 (Nature) | Yes | No | No | Healthy lung only — cannot validate tumor clusters |
| LuCA / HLCA (2022/2023) | Yes | No | No | **Must exclude GSE131907** for independence |

**Status:** **0 independent reference datasets downloaded, harmonized, or compared.** C7 is **BLOCKED**. Candidate citations alone are not concordance evidence.

---

## 8. Evidence Check Status Summary

| Evidence Component | Status | Details |
|---|---|---|
| Computational clustering reproducibility | ✅ **Completed** | Metrics reported; subsample ARI 0.192 limitation noted |
| Metadata alignment (canonical ↔ source) | ✅ **Completed** | 208,505 cells; zero mismatches |
| Same-study annotation correspondence | ✅ **Completed** | Descriptive only; 10/29 clusters broad-lineage match |
| Sample-origin distribution reporting | ✅ **Completed** | 203-row table (29×7); 12 C5 flags |
| GEO 58/44 patient crosswalk recovery | ✅ **Completed** | Documented in Task 10D.90; not persisted |
| Full-gene raw-count matrix availability | ✅ **Completed** | 3 local H5ADs exist; `stage_filtered` optimal for screening |
| Marker panel v1 scientific curation | ❌ **Unresolved** | 52 vs 122/123; HDH, FCER2, AGER, Ensembl IDs; requires human review |
| Marker panel v2 candidate proposal | ⚠️ **Partial** | 18 accepted provisional; not approved; incomplete lineages |
| C1 Per-gene detection screening | ❌ **Not Run** | Blocked by panel defects + RAM guard (<1 GiB available) |
| C2 Panel prevalence screening | ❌ **Not Run** | Depends on C1 + approved panel |
| C3 Co-detection screening | ❌ **Not Run** | Depends on C1 + approved panel + full crosswalk |
| C4 Patient recurrence (formal) | ❌ **Not Assessed** | Requires panel-expressing cells + persisted 58/44 crosswalk |
| C5 Origin flags reported | ✅ **Completed** | 12 flags; exceptions unadjudicated |
| C5 Origin exception adjudication | ❌ **Unresolved** | Requires expert review of 4 dissociation protocols |
| C6 Tissue context reporting | ✅ **Completed** | Descriptive reporting only; no malignancy inference |
| C7 Independent reference concordance | ❌ **Blocked** | No external matrix local; zero comparisons |
| Qualified human review | ❌ **Pending** | No reviewer response found |
| Malignant identity (CNV/genotype) | ❌ **Unavailable** | Same-study inferCNV only; single-patient clusters confound |

---

## 9. What Additional Evidence Is Needed for Stronger Conclusions

### 9.1 Prerequisites Before Any Marker Screening (C1–C3)

1. **Scientifically curated and approved marker panel** — qualified human review to resolve v1 defects, version a corrected panel, verify symbols/aliases/Ensembl IDs, resolve composites (S100A8/A9), decide FCER2/HDH intent
2. **Explicit scientific-owner authorization** — approve panel scope, AGER/RTKN2 contextual use, FCER2/CR2 decision, thresholds
3. **Resource preflight** — available RAM ≥1 GB (currently 0.82 GiB / 94% load); bounded row-chunked CSR streaming plan (~5,000 rows/chunk, <100 MB RAM) over `stage_filtered.h5ad` for approved markers only
4. **Persisted 58/44 patient crosswalk** — versioned CSV with GSM accession, local sample alias, patient ID, tissue origin, evidence URL, repeated-sample rules; independent verification of all 58 GEO records

### 9.2 Prerequisites for C4 Patient Recurrence

1. Approved panel + completed C1 screening → panel-expressing cell counts per cluster per patient
2. Persisted full-cohort crosswalk (58 samples / 44 patients)
3. ≥3 patients with ≥20 panel-expressing cells in expected direction for ≥70% of patients

### 9.3 Prerequisites for C7 Independent Concordance

1. Download and process at least one compatible independent reference (Lambrechts, Zilionis, Leader, or Bischoff)
2. Exclude GSE131907-derived cells if using LuCA/HLCA
3. Harmonize gene symbols, annotations, and tissue labels
4. Run marker-panel concordance on matching cell types

### 9.4 Prerequisites for Biological Validation

1. All of the above (C1–C4, C7)
2. Qualified human scientific review with verifiable response (identity, credentials, conflicts, date, comments, recommendation)
3. Orthogonal evidence consideration (CNV for malignancy, CITE-seq/protein, spatial, functional assays) — outside current scope but noted as gap

### 9.5 C5 Origin Exception Adjudication

Requires domain expert review of:
- 4 dissociation protocols vs. cluster origin concentration
- Whether single-origin clusters (mBrain, PE, tL/B, mLN) represent metastatic biology vs. dissociation/patient batch effects
- Expected-origin exceptions for clusters 11, 12, 17, 18, 19, 21, 23, 24, 25 (high patient + origin concentration)

---

## 10. AI-Assisted Assessment vs. Qualified Human Review Boundary

| Aspect | AI-Assisted Assessment (This Task) | Qualified Human Review (Required) |
|---|---|---|
| Inventory local artifacts | ✅ Complete | — |
| Verify matrix shapes, metadata alignment, token coverage | ✅ Complete | — |
| Reconcile panel token counts, flag ID conflicts | ✅ Complete | — |
| Document GEO-derived 58/44 mapping | ✅ Complete | — |
| Tabulate per-cluster patient/origin concentrations | ✅ Complete | — |
| List independent reference candidates | ✅ Complete | — |
| **Adjudicate marker panel scientific validity** | ❌ **Cannot** | ✅ **Required** |
| **Decide FCER2/CR2, HDH/HDC, AGER/AGTRAP intent** | ❌ **Cannot** | ✅ **Required** |
| **Approve panel for screening** | ❌ **Cannot** | ✅ **Required** |
| **Interpret patient concentration (biology vs. artifact)** | ❌ **Cannot** | ✅ **Required** |
| **Adjudicate C5 expected-origin exceptions** | ❌ **Cannot** | ✅ **Required** |
| **Validate malignant identity (CNV/genotype)** | ❌ **Cannot** | ✅ **Required** |
| **Endorse cluster cell-type identities** | ❌ **Cannot** | ✅ **Required** |
| **Authorize C1–C3 screening execution** | ❌ **Cannot** | ✅ **Required** |

---

## 11. Final Conclusion

**NSCLC has not achieved biological validation.** The current evidence establishes:
- A computationally reproducible 29-cluster partition
- Correctly aligned metadata (cell IDs, samples, origins, same-study annotations)
- Locally available full-gene processed UMI matrices (optimal: `stage_filtered.h5ad`)
- A documented 58-sample/44-patient GEO crosswalk (not yet persisted)
- Descriptive sample-origin and patient-concentration flags

**The biological validation gates remain blocked:**
- Marker panel is internally inconsistent and unapproved
- All 123 marker-screen rows are `NOT_RUN` (C1–C3 unavailable)
- C4 patient recurrence unassessed (no panel-expressing cells; crosswalk not persisted)
- C7 independent concordance blocked (0 external datasets local)
- C5 origin exceptions unadjudicated (requires expert review)
- Qualified human review pending (no response)

**Decision remains:** **NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED**  
**Human review status remains:** **HUMAN SCIENTIFIC REVIEW PENDING**

No cluster identity, malignant identity, clinical efficacy, or therapeutic target-pair inference is authorized by these data.

---

## 12. Artifact Inventory for Reproducibility

| Evidence | Path | Status |
|---|---|---|
| Initial assessment (Task 10D.77) | `docs/task_10d_77_nsclc_biological_validation_initial_assessment.md` | Computational + same-study descriptive |
| Reconstruction report (Task 10D.78) | `docs/task_10d_78_nsclc_full_gene_reconstruction_report.md` | Claimed complete; later live check found absent |
| Marker panel v1 | `docs/task_10d_78_nsclc_marker_panel_v1.md` | 52 declared vs 122/123 actual; defects documented |
| Validation criteria v1.1 | `docs/task_10d_78_nsclc_validation_criteria_v1_1.md` | C1–C8 defined; not executed |
| Reference readiness | `docs/task_10d_78_nsclc_independent_reference_readiness.md` | Candidates listed; misattributions present |
| Task 10D.79 screening report | `docs/task_10d_79_nsclc_local_marker_screening_report.md` | NOT_RUN; evidence insufficient |
| Cluster classifications | `docs/task_10d_79_nsclc_cluster_classifications.csv` | 29 rows; all Not assessable |
| Marker screening summary | `docs/task_10d_79_nsclc_marker_screening_summary.csv` | 123 rows; all NOT_RUN |
| Sample origin assessment | `docs/task_10d_79_nsclc_sample_origin_assessment.csv` | 203 rows; 12 C5 flags |
| Run status (reconstruction) | `data/processed/experiments/NSCLC_task_10d_79/run_status_20261206T214046Z_e4564f2d.json` | FAILED_OR_INCOMPLETE; RAM guard |
| Partial reconstruction | `data/processed/experiments/NSCLC_raw_reconstruction/.NSCLC_raw_counts_20261206T214046Z_e4564f2d.partial.h5ad` | Diagnostic only; not valid input |
| Canonical H5AD | `data/processed/nsclc.h5ad` | Present; 208,505 × 2,000 scaled HVGs |
| Full-gene raw H5ADs | `data/processed/nsclc_raw.h5ad`, `stage_qc.h5ad`, `stage_filtered.h5ad` | Present; verified integer UMI counts |
| GEO raw source | `data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz` | Present; hash recorded |
| Source annotation | `data/raw/GSE131907_Lung_Cancer_cell_annotation.txt.gz` | Present; exact join documented |
| Persistent crosswalk | `data/processed/nsclc_v2/specimen_patient_crosswalk.csv` | 22 rows / 12 patients |
| GEO 58/44 crosswalk | Documented in Task 10D.90 report | Not persisted as canonical artifact |
| Panel remediation (Task 10D.100) | `docs/task_10d_100_nsclc_marker_panel_remediation_report.md`, `v2.md`, `reconciliation.csv`, `source_inventory.md` | Candidate v2; not approved |
| Evidence recovery (Task 10D.90) | `docs/task_10d_90_nsclc_biological_evidence_recovery_report.md`, `evidence_inventory.md` | Read-only recovery documented |
| Human review addendum (Task 10D.92) | `docs/task_10d_92_nsclc_human_review_addendum_v1.md`, `questionnaire_v2.md` | Package prepared; no review recorded |
| Gap assessment (Task 10D.98) | `docs/task_10d_98_nsclc_remaining_evidence_gap_assessment.md` | Partially recovered; validation blocked |
| Final validation decision (Task 10D.84) | `docs/task_10d_84_nsclc_final_biological_validation_decision.md` | **Authoritative: NOT BIOLOGICALLY VALIDATED** |

---

## 13. Preservation Statement

No source data, matrices, metadata, cluster labels, marker panels, validation criteria, training labels, model artifacts, readiness decisions, or prior reports were modified. No model training, marker-expression calculation, reconstruction restart, external data download, commit, or push was performed. All worktree changes preserved. This reassessment is a read-only synthesis of existing evidence.