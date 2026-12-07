# Task 10D.108 — HCC Scientific Evidence Reassessment

**Audit date:** 2026-12-07  
**Scope:** AI-assisted reassessment of HCC scientific evidence using existing local artifacts only. No new external research, no reconstruction restart, no marker screening execution, no human review simulation.  
**Authoritative decision (UNCHANGED):** PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING  
**Qualified human review status (UNCHANGED):** HUMAN SCIENTIFIC REVIEW PENDING  

---

## 1. Executive Summary

This reassessment inventories all existing HCC source evidence, processed matrices, metadata, marker panels, and validation artifacts from Tasks 10D.70–10D.86 and 10D.103. It verifies the 21-cluster classifications against available local evidence, reassesses the five broad-lineage-supported clusters, the eight partially supported clusters, the five ambiguous and three not-assessable clusters, the unresolved T/NK distinction, patient concentration in clusters 18–20, the GSE149614 comparison and its reproducibility limitations, and identifies what independent reference evidence is actually available locally.

**Key finding:** The evidence landscape shows **partial broad-lineage transcriptomic marker concordance** for selected clusters under documented operational criteria. Five clusters (7, 12, 13, 14, 15) are Supported at broad-lineage level; eight are Partially supported; five are Ambiguous; three are Not assessable; zero are Unsupported. However, the GSE149614 reference inputs and analysis outputs are **absent from the current checkout** and could not be independently recomputed. Participant overlap between GSE156625 and GSE149614 remains unknown. T/NK ambiguity, patient concentration in clusters 17–20, and the absence of qualified human review prevent stronger claims.

---

## 2. Evidence Inventory (Source Artifacts)

### 2.1 Raw and Processed Expression Matrices

| Artifact | Path | Dimensions | Storage | Status |
|---|---|---|---|---|
| Canonical HCC H5AD | `data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad` | 73,589 × 2,000 | Dense `float64` (scaled/clipped HVGs) | **Present**; SHA-256 `8bdc4a67...` verified |
| Cluster assignments | `data/processed/experiments/clustering_v1/hcc_clusters_v1.csv.gz` | 73,589 rows, 21 clusters | Gzipped CSV | **Present**; SHA-256 `6d1bc2e3...` verified; exact cell ID/order match |
| Clustering sidecar | `data/processed/experiments/clustering_v1/hcc_clustering_v1.json` | — | JSON | **Present**; SHA-256 `2dad645d...` verified |
| Full-gene raw reconstruction | `data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad` | 73,589 × 33,694 | CSR `int32` sparse | **Present**; SHA-256 `f3c34033...` verified; marker detection source |
| Reconstruction provenance | `data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_reconstruction_report.json` | — | JSON | **Present**; SHA-256 `b26d9a18...` verified |
| Source MatrixMarket/genes/barcodes | `AppData/Local/Temp/opencode/gse156625_audit/` | 73,589 × 33,694 (original) | MatrixMarket + TSV | **Present**; hashes match reconstruction metadata |

**Verification (Task 10D.86 read-only audit):**
- Canonical H5AD and cluster CSV: exact cell ID set and order match (73,589/73,589)
- `sample_id` in cluster CSV matches `patient_tumorsection` in canonical obs for all 73,589 rows
- 58 `patient_tumorsection`/library groups; 15 `patientno` labels (14 HCC patients P1–P11, P13–P15 + HN1 healthy donor)
- Raw reconstruction: 73,589 × 33,694 CSR int32; exact barcode/order reconciliation; zero count mismatches on 19,852 shared genes with legacy artifact

### 2.2 Metadata and Annotations

| Artifact | Status | Coverage |
|---|---|---|
| Canonical `obs` fields | `patient_id` (58 library), `patient_tumorsection` (58), `patientno` (15), `NormalvsTumor` (T/N) | Complete for 73,589 cells |
| Tissue composition | 57,254 Tumor, 15,947 Adjacent-normal, 388 HN1 (healthy donor) | Verified by direct obs inspection |
| HCC patient groups | 14 patients (P1–P11, P13–P15); HN1 excluded from HCC denominators | Corrected in Task 10D.73 v4 |
| Sample/patient crosswalk | `data/processed/hcc_v2/sample_patient_crosswalk.csv` | 58 library/specimen rows; SHA-256 `c59bb60e...` |
| Same-study lineage map | `data/processed/hcc_v2/cluster_lineage_map.csv` | 29 legacy source IDs (0–28); **not a direct numeric map** to 21 BSPAI clusters |
| Cluster-sidecar lineage | `hcc_clustering_v1.json` | Explicitly states: "labels are not independently biologically validated" |

### 2.3 Marker Panel and Criteria

| Artifact | Status | Key Details |
|---|---|---|
| Marker panel v1 | `docs/task_10d_73_hcc_marker_panel_v1.md` | 54 symbols across 10 broad panels; Ensembl GRCh38 IDs; no exclusion markers |
| Validation criteria v1.1 | `docs/task_10d_73_hcc_validation_criteria.md` | 8 operational metrics; thresholds frozen before corrected v4 computation |
| Criteria hash | SHA-256 `980164b3...` | Matches v4-bound criteria |
| Panel coverage | All 54 symbols present exactly once in full-gene reconstruction | Verified by Ensembl symbol lookup (2026-12-06) |
| Panel provenance caveat | Original Task 10D.70 code/panel manifest absent; v1 records set reproduced from existing evidence | Cannot prove historical calculations used identical panel |

**Marker panel composition (54 symbols):**
- Hepatocyte (6): ALB, FABP1, TTR, ASGR1, APOB, CYP3A4
- Cholangiocyte/epithelial (5): EPCAM, KRT7, KRT19, KRT8, SOX9
- Endothelial (6): CLEC4G, FCN3, PECAM1, VWF, CLEC14A, PLVAP
- Fibroblast/HSC/stromal (6): DCN, COL1A1, COL3A1, ACTA2, RBP1, THY1
- Myeloid (7): C1QA, C1QB, LYZ, S100A8, S100A9, TYROBP, CD68, MARCO
- T cell (5): CD3D, CD3E, TRAC, IL7R, CD8A
- NK (5): NKG7, GNLY, NCAM1, NCR1, KLRF1
- B/plasma (5): MS4A1, CD79A, MZB1, IGKC, CD79B
- Treg (4): FOXP3, IL2RA, CTLA4, TIGIT
- Mast (4): KIT, TPSAB1, CPA3, MS4A2

**Negative-marker policy:** No gene assigned exclusionary role; non-detection ≠ exclusion evidence.

### 2.4 Independent Reference (GSE149614)

| Component | Status | Details |
|---|---|---|
| Study | Lu et al., Nat Commun 2022 (DOI 10.1038/s41467-022-32283-3) | 71,915 cells, 10 patients, 21 samples, 4 sites (Tumor/Normal/PVTT/Lymph) |
| GEO supplementary files | Retrieved in Task 10D.73; stored under `reference_inputs/task_10d_73_gse149614_v1/` (outside project data tree) | Metadata: 489,882 bytes, SHA-256 `4c547861...`; Counts: 165,349,783 bytes, SHA-256 `6010d634...` |
| Reference annotations | 6 broad labels: T/NK (pooled), Hepatocyte, Myeloid, B, Endothelial, Fibroblast | **No separate Treg, mast, cholangiocyte/progenitor labels** |
| Reference panel coverage | All 54 panel symbols occur exactly once in GSE149614 count matrix | Verified in Task 10D.73 |
| Comparison script/results | `reassess_local_hcc_clusters_v2.py`, `local_hcc_cluster_reassessment_v4.json` | **Absent from current checkout** (Task 10D.86); not recomputed in this audit |
| Reported comparison outcomes | 3 Agree, 15 Partially agree, 3 Cannot assess, 0 Disagree (Task 10D.71) | Broad marker-level; not one-to-one cluster identity |

**Critical limitation:** The GSE149614 supplementary inputs, versioned crosswalk, mapping/result JSON, analysis script, and final v4 result referenced by Task 10D.73 are **absent from the current checkout**. Their prior reported results could not be recomputed in Task 10D.86 or this audit.

---

## 3. Reassessment of 21 Cluster Classifications

The following table is derived from the corrected Task 10D.73 v4 report (final output `local_hcc_cluster_reassessment_v4.json`). Classifications are bounded descriptive categories under declared criteria, not definitive cell identities.

### 3.1 Supported at Broad-Lineage Level (5 clusters)

| Cluster | Candidate Panel | Cells | Key Evidence | Classification |
|---|---|---:|---|---|
| **7** | Myeloid | 5,641 | Local: 45.7% panel detection (vs 3.2% other), +83.9 pp co-detection, 14/14 HCC patients, P9 19.6% top share. External: Myeloid 68.12% vs 26.49%, 10/10 ref patients. | **Supported, broad lineage only** |
| **12** | B/plasma | 1,398 | Local: 55.1% vs 8.3%, +89.2 pp, 11/11 patients, P3 35.6%. External: B 60.81% vs 18.28%, 9/9 ref patients. | **Supported, broad lineage only** (B vs plasma unresolved) |
| **13** | Endothelial | 7,473 | Local: 30.6% vs 2.1%, +53.9 pp, 14/14 patients, P13 43.5%. External: Endo 54.35% vs 5.91%, 9/9 ref patients. | **Supported, broad lineage only** (subtype unassigned) |
| **14** | Endothelial | 3,736 | Local: 24.0% vs 4.0%, +38.0 pp, 12/14 patients, P15 31.9%. External: Endo 54.35% vs 5.91%, 9/9 ref patients. | **Supported, broad lineage only** (tumor + adj-normal represented) |
| **15** | Fibroblast/HSC | 1,908 | Local: 49.6% vs 1.1%, +76.1 pp, 11/11 patients, **P2 59.9%** (threshold-sensitive). External: Fibro 67.45% vs 6.97%, 9/9 ref patients. | **Supported, threshold-sensitive & broad only** (CAF/HSC identity not established) |

**Assessment:** These 5 clusters pass all local multi-marker prevalence, co-detection, patient recurrence (≥3 patients, ≥70% direction), patient concentration (≤60% top patient, except cluster 15 at 59.9%), and external broad-lineage concordance criteria. "Supported" = operational broad-lineage marker concordance only; not exact cell identity, pathology confirmation, or independent validation.

### 3.2 Partially Supported (8 clusters)

| Cluster | Candidate Panel | Cells | Limitation(s) | Classification |
|---|---|---:|---|---|
| **0** | T cell | 12,982 | Coherent broad T-marker pattern; **no CD4/helper identity**; external T/NK pooled | Partially supported |
| **2** | T cell | 5,653 | Broad T signal; **no helper subtype**; 1/13 eligible patients lacks positive direction | Partially supported |
| **5** | T cell | 369 | Plausible T pattern; **small cluster (369)**; P3 53.9% concentration limits resolution | Partially supported |
| **9** | T cell | 449 | Broad T-marker evidence; **small cluster (449)**; no external T subtype | Partially supported |
| **17** | Hepatocyte | 3,241 | Hepatocyte-like markers + external context agree; **P7 67.5% >60%**; tumor-section ≠ malignancy | Partially supported |
| **18** | Hepatocyte | 3,640 | Broad hepatocyte signal; **1/1 patient (P15 99.5%)** — no cross-patient reproducibility | Partially supported |
| **19** | Hepatocyte | 4,792 | Broad hepatocyte signal; **1/1 patient (P8 99.5%)** — no cross-patient reproducibility | Partially supported |
| **20** | Hepatocyte | 952 | Broad hepatocyte signal; **1/1 patient (P9 97.7%)** — no cross-patient reproducibility | Partially supported |

**Assessment:** All 8 have plausible local multi-marker evidence but fail one or more independent criteria: patient recurrence (clusters 5, 9, 18–20), patient concentration >60% (17–20), subtype resolution (0, 2, 5, 9, 17–20), or external concordance granularity (T/NK pooled prevents T-cell subtype validation).

### 3.3 Ambiguous (5 clusters)

| Cluster | Candidate Panel | Cells | Conflict / Ambiguity | Classification |
|---|---|---:|---|---|
| **4** | NK | 6,361 | NK/T overlap; mixed tumor/adj-normal (54.2%/43.9%); T/NK pooled in reference | **Ambiguous** |
| **6** | NK | 2,248 | Overlapping T/NK evidence; strong adjacent-normal (68.4%); T/NK pooled in reference | **Ambiguous** |
| **8** | T cell | 4,784 | Same-study NK/NKT mapping conflicts with stronger local T panel; co-detection Δ <20 pp | **Ambiguous** |
| **10** | T cell | 3,674 | Source lineage + T/NK panels conflict; co-detection Δ <20 pp | **Ambiguous** |
| **11** | T cell | 796 | Same-study NK/NKT mapping conflicts with stronger T-panel evidence | **Ambiguous** |

**Assessment:** Credible competing panels or source annotations conflict. The pooled T/NK label in GSE149614 cannot resolve T vs NK/NKT/Treg. Local marker evidence shows overlapping CD3D/E/TRAC (T) with NKG7/GNLY (NK) signals. Co-detection differences fall below the operational 20 pp threshold for adjudication.

### 3.4 Not Assessable (3 clusters)

| Cluster | Candidate Panel | Cells | Reason | Classification |
|---|---|---:|---|---|
| **1** | Treg | 3,018 | Local Treg-associated signal (FOXP3/IL2RA/CTLA4/TIGIT); **no separate Treg label in GSE149614** | **Not assessable** independently |
| **3** | Mast | 131 | Strong local mast-marker pattern (KIT/TPSAB1/CPA3/MS4A2); **only 131 cells; no external mast category** | **Not assessable** independently |
| **16** | Cholangiocyte/epithelial | 343 | Local epithelial/biliary signal; **mostly adjacent-normal (89.5%)**; no external cholangiocyte/progenitor label | **Not assessable** independently |

**Assessment:** Required comparator lineage or adequate data missing. Local evidence exists but cannot be externally assessed per criteria 8.

### 3.5 Unsupported (0 clusters)

No clusters classified as Unsupported. Per criteria: "Adequate data show no coherent multigene support and material evidence contradicts the candidate broad lineage. Dropout or absent reference labels alone cannot produce this status."

---

## 4. T/NK Distinction Reassessment

### 4.1 Current Evidence

| Cluster | Primary Signal | Conflicting Signal | Co-detection Δ (pp) | GSE149614 Comparator |
|---|---|---|---|---|
| 0 | T (CD3D/E/TRAC) | — | +45.4 | T/NK pooled |
| 2 | T (CD3D/E/TRAC) | — | +35.8 | T/NK pooled |
| 4 | NK (NKG7/GNLY) | T overlap | +51.2 | T/NK pooled |
| 5 | T (CD3D/E/TRAC) | CD8 unresolved | +41.9 | T/NK pooled |
| 6 | NK (NKG7/GNLY) | T overlap | +34.9 | T/NK pooled |
| 8 | T (CD3D/E/TRAC) | NK/NKT source mapping | +15.3 (<20) | T/NK pooled |
| 9 | T (CD3D/E/TRAC) | — | +47.3 | T/NK pooled |
| 10 | T (CD3D/E/TRAC) | NK source mapping | +16.5 (<20) | T/NK pooled |
| 11 | T (CD3D/E/TRAC) | NK/NKT source mapping | +34.9 | T/NK pooled |

### 4.2 Assessment

**The T/NK distinction remains unresolved for clusters 4, 6, 8, 10, 11 (Ambiguous) and is not independently validated for clusters 0, 2, 5, 9 (Partially supported).**

- **GSE149614 limitation:** The reference pools T and NK into a single "T/NK" label. It cannot distinguish T from NK, NKT, or Treg subtypes.
- **Local marker overlap:** NKG7 and GNLY are shared between cytotoxic T cells and NK cells. The panel includes CD3D/E/TRAC (T-lineage) and NKG7/GNLY/NCAM1/NCR1/KLRF1 (NK), but no definitive exclusion markers.
- **Co-detection threshold:** The operational ≥20 pp same-cell co-detection difference is met for clusters 0, 2, 4, 5, 6, 9, 11 but **not** for clusters 8 (+15.3 pp) and 10 (+16.5 pp), leaving them Ambiguous.
- **Same-study annotations:** Clusters 8, 10, 11 have NK/NKT lineage assignments in the GSE156625 source annotations, conflicting with stronger local T-panel evidence.

**Conclusion:** Available evidence **cannot resolve T versus NK/NKT or finer T-cell states** for any cluster. The Ambiguous classification for 5 clusters correctly reflects this limitation. Partially supported T-cell clusters (0, 2, 5, 9) have coherent T-panel evidence but lack external subtype validation.

---

## 5. Patient Concentration in Clusters 18–20 (and 15, 17)

### 5.1 Concentration Data (HCC patients only; HN1 excluded)

| Cluster | Total Cells | Top HCC Patient | Top Patient Share | Patients with ≥20 Cells | Cross-Patient Reproducibility |
|---|---:|---|---:|---:|---|
| 15 | 1,908 | P2 | **59.9%** (threshold-sensitive) | 11 | Passes (11 patients, all positive direction) |
| 17 | 3,241 | P7 | **67.5%** | 6 | Fails (>60% one patient) |
| 18 | 3,640 | P15 | **99.5%** | 1 | **Fails** (single patient) |
| 19 | 4,792 | P8 | **99.5%** | 1 | **Fails** (single patient) |
| 20 | 952 | P9 | **97.7%** | 1 | **Fails** (single patient) |

### 5.2 Assessment

**Patient concentration is a limitation on reproducibility, not proof that clusters are technical artifacts.**

- **Clusters 18, 19, 20:** Each is essentially a single-patient population (99.5%, 99.5%, 97.7%). They cannot claim cross-patient reproducibility. Their Partially supported status reflects plausible hepatocyte-like marker evidence but **no independent patient replication**.
- **Cluster 17:** P7 contributes 67.5% — above the 60% flag. Cross-patient support limited to 6 patients.
- **Cluster 15:** P2 at 59.9% — **immediately below the 60% prespecified threshold**. Classification is threshold-sensitive; a different threshold would change its Supported status.
- **Tissue context:** All hepatocyte-like clusters (17–20) are ≥99.5% tumor-section cells. Per criteria: "Do not call a cell malignant from hepatocyte markers or tumor-section origin alone."

**Interpretation guardrails (from Task 10D.86):**
- These concentrations are observed patient contributions, not proof of technical artifact or tumor-specific biology.
- Patient groups and library/specimen groups must not be treated as interchangeable.
- Additional patients/cohorts needed to assess reproducibility.

---

## 6. GSE149614 Comparison — Reproducibility Limitations

### 6.1 What Was Reported (Task 10D.71 / 10D.73)

| Outcome | Count | Interpretation |
|---|---:|---|
| Agree | 3 | Broad marker concordance for expected lineage |
| Partially agree | 15 | Some marker overlap but not full concordance |
| Cannot assess | 3 | No matching reference label (Treg, mast, cholangiocyte) |
| Disagree | 0 | No direct contradiction |

### 6.2 Critical Limitations (Confirmed in Task 10D.86 and this audit)

| Limitation | Impact |
|---|---|
| **Reference inputs absent from checkout** | GSE149614 metadata, counts, crosswalk, script, and v4 result JSON under `reference_inputs/task_10d_73_gse149614_v1/` are **not present**; prior results could not be recomputed |
| **T/NK pooled label** | Cannot resolve T vs NK/NKT/Treg; 5 Ambiguous clusters directly affected |
| **Missing reference categories** | No Treg, mast, or cholangiocyte/progenitor labels → clusters 1, 3, 16 Not assessable |
| **Tissue/platform differences** | GSE149614: 4 sites (Tumor/Normal/PVTT/Lymph); GSE156625: Tumor/Adjacent-normal/HN1 |
| **Participant overlap unknown** | Different accessions ≠ non-overlapping participants; no cross-study patient linkage performed |
| **Broad marker comparison only** | Not label transfer, harmonized cluster mapping, or one-to-one cluster identity |
| **Transcriptomic only** | No orthogonal protein, histology, or functional validation |

### 6.3 Assessment

The GSE149614 comparison provides **cohort-level broad marker concordance** for myeloid, B, endothelial, fibroblast, and hepatocyte labels. It is **not independently reproducible from the current checkout**. The reported outcomes (3/15/3/0) are retained as previously documented study-level evidence with explicit reproducibility limitations disclosed. They **do not establish** cluster-level identity, participant-level replication, or orthogonal validation.

---

## 7. Independent Reference Evidence — Local Availability

| Reference | Local Status | Usable for C7-style Concordance? |
|---|---|---|
| **GSE149614 (Lu et al.)** | Supplementary files retrieved in Task 10D.73 but **absent from current checkout**; hashes recorded but files not present | **No** — inputs and analysis outputs missing |
| **MacParland et al. (GSE115469)** | Cited for panel context only; **not downloaded or processed locally** | No |
| **Aizarani et al. (GSE124395)** | Cited for panel context only; **not downloaded or processed locally** | No |
| **Other HCC scRNA-seq studies** | Not retrieved or staged locally | No |

**Conclusion:** **Zero independent reference datasets are available locally for reproducible concordance analysis.** The GSE149614 comparison exists only as a prior documented result with missing reproduction artifacts.

---

## 8. Evidence Check Status Summary

| Evidence Component | Status | Details |
|---|---|---|
| Computational clustering reproducibility | ✅ **Completed** | Determinism ARI 1.000, seed stability ARI 0.741, silhouette −0.001, modularity 0.869, neighbor-label agreement 0.938, cluster/sample AMI 0.337 |
| Metadata alignment (canonical ↔ cluster CSV) | ✅ **Completed** | 73,589 cells; exact ID set/order match; sample_id = patient_tumorsection for all rows |
| Full-gene raw reconstruction | ✅ **Completed** | 73,589 × 33,694 CSR int32; exact barcode/order reconciliation; zero mismatches on 19,852 shared genes |
| Marker panel v1 definition | ✅ **Completed** | 54 symbols, Ensembl IDs, no exclusion markers; all present in reconstruction |
| Validation criteria v1.1 | ✅ **Completed** | 8 operational metrics; HN1 exclusion clarified; thresholds frozen pre-v4 |
| Local marker screening (Task 10D.73 v4) | ✅ **Completed** | Chunked read-only script; detection, co-detection, patient recurrence, CP10k/log1p summaries |
| 21-cluster classification | ✅ **Completed** | 5 Supported, 8 Partially supported, 5 Ambiguous, 3 Not assessable, 0 Unsupported |
| HN1 handling correction | ✅ **Completed** | 388 cells excluded from HCC patient denominators; retained as separate tissue category |
| Patient concentration assessment | ✅ **Completed** | Clusters 15 (59.9%), 17 (67.5%), 18 (99.5%), 19 (99.5%), 20 (97.7%) flagged |
| T/NK ambiguity documentation | ✅ **Completed** | 5 Ambiguous clusters; pooled reference label limitation explicit |
| GSE149614 comparison reproducibility | ❌ **Not reproducible** | Reference inputs, script, and v4 result absent from checkout |
| Participant overlap (GSE156625 ↔ GSE149614) | ❌ **Unknown** | No cross-study patient linkage; different accessions ≠ non-overlap |
| Orthogonal validation (protein, histology, CNV, function) | ❌ **Not performed** | RNA markers only; no CITE-seq, IHC, spatial, inferCNV, or functional assays |
| Qualified human review | ❌ **Pending** | No reviewer response found in repository records |
| Malignant identity determination | ❌ **Not established** | Tumor-section origin + hepatocyte markers ≠ malignancy; no CNV evidence |

---

## 9. Claim-by-Claim Assessment Summary

| Claim Category | Supported | Partially Supported | Not Supported | Not Assessable |
|---|---|---|---|---|
| Computational/provenance | 6 | 0 | 0 | 0 |
| Local marker evidence (broad lineage) | 5 clusters | 8 clusters | 0 | 3 clusters |
| Independent reference concordance | 5 clusters (broad) | 0 | 0 | 16 clusters (no comparator or pooled) |
| T/NK distinction | 0 | 0 | 0 | 10 clusters (4,6,8,10,11 Ambiguous; 0,2,5,9,17-20 limited) |
| Patient reproducibility | 4 clusters (7,12,13,14) | 3 clusters (0,2,5) | 5 clusters (17-20, 15 threshold) | 9 clusters |
| Malignant identity | 0 | 0 | 0 | 21 clusters |
| Exact cell identity / taxonomy | 0 | 0 | 0 | 21 clusters |
| Human review completed | 0 | 0 | 0 | 1 (Pending) |

---

## 10. AI-Assisted Assessment vs. Qualified Human Review Boundary

| Aspect | AI-Assisted Assessment (This Task) | Qualified Human Review (Required) |
|---|---|---|
| Inventory local artifacts, verify hashes/alignments | ✅ Complete | — |
| Tabulate cluster classifications from v4 report | ✅ Complete | — |
| Document T/NK ambiguity from pooled reference | ✅ Complete | — |
| Report patient concentration percentages | ✅ Complete | — |
| Identify missing GSE149614 reproduction files | ✅ Complete | — |
| **Adjudicate whether "Supported" = biologically meaningful** | ❌ Cannot | ✅ Required |
| **Interpret patient concentration (biology vs. artifact vs. selection)** | ❌ Cannot | ✅ Required |
| **Resolve T/NK/NKT/Treg with additional evidence** | ❌ Cannot | ✅ Required |
| **Validate malignant identity (CNV, pathology)** | ❌ Cannot | ✅ Required |
| **Endorse cluster cell-type identities** | ❌ Cannot | ✅ Required |
| **Approve criteria thresholds as biologically justified** | ❌ Cannot | ✅ Required |
| **Determine if GSE149614 comparison is sufficient** | ❌ Cannot | ✅ Required |
| **Assess participant overlap risk** | ❌ Cannot | ✅ Required |

---

## 11. Final Conclusion

**HCC has achieved partial broad-lineage transcriptomic marker concordance only.** The evidence supports:

- **5 clusters Supported at broad-lineage level** (7, 12, 13, 14, 15) — operational criteria passed
- **8 clusters Partially supported** — plausible local evidence but independent criteria fail
- **5 clusters Ambiguous** — credible competing signals (primarily T/NK overlap)
- **3 clusters Not assessable** — missing reference comparators (Treg, mast, cholangiocyte)
- **0 clusters Unsupported**

**Critical limitations preventing stronger claims:**
1. GSE149614 reference inputs and analysis outputs **absent from checkout** — not independently reproducible
2. **Participant overlap between GSE156625 and GSE149614 unknown**
3. **T/NK distinction unresolved** — pooled reference label, overlapping markers
4. **Patient concentration in clusters 17–20** — no cross-patient reproducibility
5. **Cluster 15 threshold-sensitive** at 59.9% (prespecified 60% flag)
6. **No orthogonal validation** (protein, histology, CNV, function)
7. **Qualified human review pending** — no reviewer response

**Decision remains:** **PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING**  
**Human review status remains:** **HUMAN SCIENTIFIC REVIEW PENDING**

No cluster identity, malignant identity, clinical efficacy, or therapeutic target-pair inference is authorized by these data. The 21-cluster partition is **not validated as a reproducible cell-type taxonomy**.

---

## 12. Artifact Inventory for Reproducibility

| Evidence | Path | Status |
|---|---|---|
| Canonical HCC H5AD | `data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad` | Present; SHA-256 verified |
| Cluster assignments | `data/processed/experiments/clustering_v1/hcc_clusters_v1.csv.gz` | Present; SHA-256 verified; exact alignment |
| Clustering sidecar | `data/processed/experiments/clustering_v1/hcc_clustering_v1.json` | Present; SHA-256 verified |
| Full-gene raw reconstruction | `data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad` | Present; SHA-256 verified |
| Reconstruction provenance | `data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_reconstruction_report.json` | Present; SHA-256 verified |
| Source MatrixMarket/genes/barcodes | `AppData/Local/Temp/opencode/gse156625_audit/` | Present; hashes match reconstruction metadata |
| Marker panel v1 | `docs/task_10d_73_hcc_marker_panel_v1.md` | Present; SHA-256 `5c540044...` |
| Validation criteria v1.1 | `docs/task_10d_73_hcc_validation_criteria.md` | Present; SHA-256 `980164b3...` (v4-bound) |
| Same-study lineage map | `data/processed/hcc_v2/cluster_lineage_map.csv` | Present; 29 legacy IDs; not direct BSPAI map |
| Sample/patient crosswalk | `data/processed/hcc_v2/sample_patient_crosswalk.csv` | Present; 58 library rows; SHA-256 `c59bb60e...` |
| Task 10D.73 v4 report | `docs/task_10d_73_hcc_final_biological_validation_report.md` | Present; complete 21-cluster table |
| Task 10D.74 limitations | `docs/task_10d_74_hcc_remaining_limitations_and_review_readiness.md` | Present; count discrepancy, T/NK, overlap documented |
| Task 10D.76 decision | `docs/task_10d_76_hcc_final_biological_validation_decision.md` | Present; PARTIALLY BIOLOGICALLY SUPPORTED |
| Task 10D.86 audit | `docs/task_10d_86_hcc_final_biological_validation_and_human_review.md` | Present; rehashed artifacts, confirmed limitations |
| Task 10D.103 readiness | `docs/task_10d_103_hcc_human_review_readiness_report.md` | Present; READY TO SHARE for bounded review |
| GSE149614 inputs/results | `reference_inputs/task_10d_73_gse149614_v1/` | **Absent from checkout**; hashes recorded only |
| Human review package | `docs/task_10d_103_hcc_human_review_questionnaire.md`, `...reviewer_response_template.md` | Present; no reviewer response recorded |

---

## 13. Preservation Statement

No source data, matrices, metadata, cluster labels, marker panels, validation criteria, training labels, model artifacts, readiness decisions, or prior reports were modified. No model training, marker-expression calculation, reconstruction restart, external data download, commit, or push was performed. All worktree changes preserved. This reassessment is a read-only synthesis of existing evidence from Tasks 10D.70–10D.86 and 10D.103.