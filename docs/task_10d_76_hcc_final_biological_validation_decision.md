# Task 10D.76 — Final HCC Biological Validation Decision and Documentation

**Decision date:** 2026-12-06  
**Dataset:** HCC, GSE156625 (Sharma et al., Cell 2020)  
**Scope:** Consolidation of Tasks 10D.70–10D.75 into a single evidence-based final decision.  
**Status of human review:** **HUMAN SCIENTIFIC REVIEW PENDING** (Task 10D.75)

---

## 1. Executive Decision

**FINAL DECISION: PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING**

The available computational and transcriptomic marker evidence provides **partial broad-lineage support** for 5 of 21 computational clusters. The evidence does **not** constitute full biological validation of the 21-cluster partition as a reproducible cell-type taxonomy. No cluster is independently validated as a specific cell type, malignant population, or therapeutic target. Qualified human scientific review remains pending.

**This decision explicitly accounts for the fact that no qualified human reviewer feedback has been received.** The review package is complete and ready (Task 10D.75), but until actual expert feedback is documented, the status remains conditional.

---

## 2. Evidence Summary

### 2.1 Computational Foundation (Task 10D.66, 10D.70)

| Property | Value |
|---|---|
| **Dataset** | GSE156625-derived HCC; 73,589 cells |
| **Canonical artifact** | `data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad` (SHA-256: `8bdc4a67af1fa6eb9875fc33c82345bfbd472fab2d941a0aff1196ea4215e56a`) |
| **Clustering method** | Scanpy 1.11.5, Leiden, `resolution=0.5`, `random_state=0`, `flavor='igraph'`, `n_iterations=2`, `directed=False`, `use_weights=True` on `obsm['X_pca']` (50 PCs) |
| **Neighbor graph** | `scanpy.pp.neighbors`, `n_neighbors=15`, `metric='euclidean'`, `random_state=0` |
| **Computational validation** | Same-seed determinism ARI 1.000; seed-stability ARI 0.741; silhouette −0.001; modularity 0.869; cluster/sample AMI 0.337 |
| **Cluster assignments** | `data/processed/experiments/clustering_v1/hcc_clusters_v1.csv.gz` (21 clusters; SHA-256: `6d1bc2e3d88b96d901d28db6c035a24765c076fe42c5842774ed4246b650f646`) |
| **Computational status** | `validated_computational` (separate reproducible clustering artifact; biological interpretation `not_independently_validated`) |

### 2.2 Expression Data Provenance (Tasks 10D.70, 10D.73, 10D.74)

| Artifact | Content | Role in validation |
|---|---|---|
| Canonical `X` (2,000 HVGs) | Scaled, zero-centered, log1p-normalized, HVG-selected | **Not used** for marker detection (not raw counts) |
| Full-gene raw reconstruction | 73,589 × 33,694 integer UMI counts (SHA-256: `f3c34033738ff94b967323dfa41d00a3cf63d076c6a81265a65902dcbfc38e50`) | **Primary source** for all marker detection percentages |
| Legacy `data/processed/hcc.h5ad` `.raw` | 19,852 genes, log-scale | Source of preserved `obs.n_counts` |
| `obs.n_counts` | Author QC field = rounded sum of 19,852-gene raw slot | **Not used** for CP10k denominators in Task 10D.73 |
| Canonical `bspai_total_counts` / `total_counts` | Full 33,694-gene raw totals | Match reconstructed totals for all 73,589 cells |

**Key resolution (Task 10D.74):** The `obs.n_counts` discrepancy (21,435 cells with higher full-gene totals, max difference 2,139) is a metadata-scope difference: `n_counts` = 19,852-gene author raw-slot total; full reconstruction = 33,694 genes. Task 10D.73 correctly used full-gene row sums for CP10k. No data correction applied.

### 2.3 Sample and Patient Structure (Tasks 10D.70, 10D.73, 10D.74)

| Level | Count | Description |
|---|---:|---|
| `patient_tumorsection` / `patient_id` | 58 | Library/section groups (not independent patients) |
| `patientno` (HCC) | 14 | Biological patient groups: P1–P11, P13–P15 |
| `patientno` (HN1) | 1 | Healthy donor, **excluded** from HCC-patient denominators in Task 10D.73 |
| Tumor cells | 57,254 | Canonical `NormalvsTumor=T` |
| Adjacent-normal cells | 15,947 | Canonical `NormalvsTumor=N` (excluding HN1) |
| HN1 cells | 388 | Separate healthy donor |

**All 21 clusters contain mixed tissue composition** (tumor + adjacent-normal + HN1). Tumor-section label is specimen context, **not a cell-level malignancy assay**.

---

## 3. Cluster-Level Classification Summary (Task 10D.73 Final v4)

### 3.1 Final Classification Counts

| Classification | Count | Clusters |
|---|---:|---|
| **Supported** (broad lineage only) | 5 | 7, 12, 13, 14, 15 |
| **Partially supported** | 8 | 0, 2, 5, 9, 17, 18, 19, 20 |
| **Ambiguous** | 5 | 4, 6, 8, 10, 11 |
| **Not assessable** | 3 | 1, 3, 16 |
| **Unsupported** | 0 | — |
| **Total** | **21** | |

### 3.2 Supported Clusters (Broad Lineage Only)

| Cluster | Broad Lineage | Cells | Key Evidence | Caveats |
|---|---|---:|---|---|
| 7 | Myeloid | 5,641 | Multi-gene panel (LYZ, TYROBP, C1QA, CD68); co-detection +83.9 pp; 14/14 HCC patients; external myeloid 68.1% vs 26.5% | Macrophage/Kupffer subtype not assigned |
| 12 | B/plasma | 1,398 | B/plasma panel (CD79A, MZB1, IGKC); co-detection +89.2 pp; 11/11 HCC patients; external B 60.8% vs 18.3% | B vs plasma state unresolved; low MS4A1 |
| 13 | Endothelial | 7,473 | Endothelial panel (PECAM1, VWF, PLVAP, FCN3, CLEC14A); co-detection +53.9 pp; 14/14 HCC patients; external endothelial 54.4% vs 5.9% | Subtype unassigned; P13 43.5% |
| 14 | Endothelial | 3,736 | Endothelial panel; co-detection +38.0 pp; 12/14 HCC patients; external endothelial 54.4% vs 5.9% | Mixed tumor/adjacent-normal; P15 31.9% |
| 15 | Fibroblast/HSC | 1,908 | Fibroblast panel (ACTA2, DCN, COL1A1); co-detection +76.1 pp; 11/11 HCC patients; external fibroblast 67.5% vs 7.0% | **Threshold-sensitive**: P2 59.9% (just below 60% flag); CAF/HSC identity not established |

### 3.3 Partially Supported Clusters

| Cluster | Candidate Lineage | Cells | Key Limitation |
|---|---|---:|---|
| 0 | T cell | 12,982 | Broad T markers only; no CD4/helper subtype |
| 2 | T cell | 5,653 | Broad T signal; one eligible patient lacks positive direction |
| 5 | T cell | 369 | Small cluster; patient-concentrated (P3 53.9%) |
| 9 | T cell | 449 | Small cluster; no external T subtype |
| 17 | Hepatocyte | 3,241 | Hepatocyte markers + external concordance; **P7 67.5%** (>60% flag) |
| 18 | Hepatocyte | 3,640 | **P15 99.5%** — effectively one-patient |
| 19 | Hepatocyte | 4,792 | **P8 99.5%** — effectively one-patient |
| 20 | Hepatocyte | 952 | **P9 97.7%** — effectively one-patient |

**Critical:** Hepatocyte-like clusters 17–20 have strong marker concordance with external Hepatocyte panel (69.7% vs 27.2%), but **tumor-section origin and hepatocyte RNA markers do not prove malignant identity**. Clusters 18–20 are each dominated by a single HCC patient across multiple sections.

### 3.4 Ambiguous Clusters (T/NK Conflicts)

| Cluster | Conflict | Cells | Details |
|---|---|---:|---|
| 4 | NK/T overlap | 6,361 | NKG7/GNLY + T-cell panel; mixed tumor/adjacent-normal |
| 6 | NK/T overlap | 2,248 | Adjacent-normal dominant (68.4%); external T/NK pooled |
| 8 | T > NK panel | 4,784 | Same-study NK/NKT mapping but stronger local T panel; co-detection +15.3 pp (<20 pp threshold) |
| 10 | T > NK panel | 3,674 | No dominant source lineage; co-detection +16.5 pp (<20 pp) |
| 11 | T > NK panel | 796 | Same-study NK/NKT mapping but T panel 48.5% vs NK 21.1% |

### 3.5 Not Assessable Clusters (No External Comparator)

| Cluster | Candidate Lineage | Reason |
|---|---|---|
| 1 | Treg | Local FOXP3/IL2RA/CTLA4/TIGIT signal; GSE149614 has no Treg label |
| 3 | Mast | Strong TPSAB1/CPA3/MS4A2/KIT in 131 cells; no mast label in reference |
| 16 | Cholangiocyte/progenitor | Epithelial/biliary markers; 89.5% adjacent-normal; no progenitor class in reference |

---

## 4. Independent Validation Evidence (Task 10D.71, 10D.73)

### 4.1 Reference Cohort: GSE149614 (Lu et al., Nat Commun 2022)

| Property | Value |
|---|---|
| **Study** | 10 HCC patients; primary tumor, non-tumor liver, PVTT, metastatic lymph node |
| **Public data** | GEO GSE149614 supplementary files (metadata + raw-count matrix) |
| **SHA-256 (metadata)** | `4c547861aec44be917ed2340645d6b30009fff4c77853e878fd61c037bc6e8c8` |
| **SHA-256 (counts)** | `6010d634ad9a22f30b3331d2dfbbdd7934b52aae54e25182d93c69c451ab46bf` |
| **Cells** | 71,915 (exact barcode match metadata) |
| **Samples** | 21 |
| **Patients** | 10 (HCC01–HCC10) |
| **Site labels** | Tumor 34,414; Normal 28,687; PVTT 5,971; Lymph 2,843 |
| **Celltype labels (6)** | T/NK (25,591), Hepatocyte (20,782), Myeloid (15,947), B (3,685), Endothelial (3,644), Fibroblast (2,266) |

### 4.2 Independent Marker Concordance (Task 10D.73 v4)

| Broad Lineage | GSE149614 Panel Detection (Expected vs Other) | Reference Patients with ≥20 Cells | Median Patient Panel Detection |
|---|---|---:|---|
| Myeloid | 68.1% vs 26.5% | 10/10 | 66.3% (64.0–71.7%) |
| Endothelial | 54.4% vs 5.9% | 9/10 | 50.2% (47.5–55.7%) |
| Fibroblast/HSC | 67.5% vs 7.0% | 9/10 | 65.0% (60.3–66.0%) |
| B/plasma | 60.8% vs 18.3% | 9/10 | 53.9% (49.3–65.4%) |
| Hepatocyte | 69.7% vs 27.2% | 10/10 | 68.6% (57.2–81.1%) |
| T-cell panel | 53.0% vs 9.2% | 10/10 | 51.6% (46.9–56.5%) |
| NK panel | 24.4% vs 7.3% | 10/10 | 22.3% (18.9–27.5%) |

### 4.3 Cluster-Level Correspondence (Task 10D.73 v4)

| BSPAI Clusters | GSE149614 Concordance | Status |
|---|---|---|
| 7 (myeloid) | Myeloid panel 68.1% vs 26.5%; 10/10 patients | **Supported** |
| 12 (B/plasma) | B panel 60.8% vs 18.3%; 9/9 patients | **Supported** |
| 13, 14 (endothelial) | Endothelial panel 54.4% vs 5.9%; 9/9 patients | **Supported** |
| 15 (fibroblast/HSC) | Fibroblast panel 67.5% vs 7.0%; 9/9 patients | **Supported** (threshold-sensitive) |
| 0, 2, 5, 9 (T) | T panel 53.0% vs 9.2%; pooled T/NK | **Partially supported** |
| 17–20 (hepatocyte) | Hepatocyte panel 69.7% vs 27.2%; 10/10 patients | **Partially supported** (patient concentration) |
| 4, 6, 8, 10, 11 (T/NK) | Pooled T/NK cannot resolve | **Ambiguous** |
| 1 (Treg), 3 (mast), 16 (biliary) | No matching reference label | **Not assessable** |

**Key limitation:** GSE149614's **pooled T/NK label cannot separate T, NK, NKT, or Treg**. No mast, cholangiocyte/progenitor labels exist. The three "Agree" calls in Task 10D.71 were re-evaluated under explicit criteria in Task 10D.73 and are **broad marker concordance only**, not cluster identity validation.

---

## 5. Technical and Biological Limitations

### 5.1 Computational vs. Biological Validation (Tasks 10D.66, 10D.70, 10D.72)

- **Computational validation** (`validated_computational`): Reproducible graph construction, Leiden clustering, seed stability, hash verification, observation alignment. **This is not biological validation.**
- **Biological interpretation** remains explicitly `not_independently_validated` in all backend services and frontend displays.
- Silhouette −0.001 and cluster/sample AMI 0.337 indicate the 21 groups are not clean, sample-independent populations.

### 5.2 No Orthogonal Identity Validation (Task 10D.73, 10D.74)

- No protein-level validation (flow cytometry, IHC, spatial proteomics).
- No histopathology review or spatial assay correlation.
- No validated malignancy assay (inferCNV, somatic genotyping, CNV analysis).
- RNA detection ≠ protein expression, cell function, therapeutic relevance, or clinical evidence.

### 5.3 No Malignant-Cell Determination (Tasks 10D.70, 10D.73, 10D.74)

- Tumor-section label = specimen context, **not cell-level malignancy call**.
- Hepatocyte markers (ALB, FABP1, TTR, ASGR1) in tumor sections cannot distinguish malignant hepatocytes from non-malignant hepatocytes, ambient RNA, or other liver states.
- Adjacent-normal and HN1 healthy donor cells are clustered together with tumor cells.

### 5.4 Patient Concentration and Cross-Patient Reproducibility (Tasks 10D.70, 10D.73, 10D.74)

- Clusters 18, 19, 20: >99% from single patients (P15, P8, P9) across multiple sections.
- Cluster 15: 59.9% from P2 (threshold-sensitive at 60% boundary).
- Cluster 17: P7 contributes 67.5% (>60% flag).
- **Patient and section effects remain confounded.** Cannot distinguish patient-specific biology from sample/processing effects.

### 5.5 Unresolved T/NK and Finer Immune Distinctions (Tasks 10D.70–10D.74)

- 5 clusters (4, 6, 8, 10, 11) have credible T/NK conflicts.
- GSE149614 pools T/NK; cannot adjudicate CD4 vs CD8, T vs NK, NKT, Treg.
- Cluster 1 (Treg): local signal but no external comparator.
- Cluster 3 (mast): strong local panel but no reference class.
- Cluster 12 (B/plasma): B vs plasma state unresolved (low MS4A1, high MZB1/IGKC).

### 5.6 Reference Label Granularity and Annotation Provenance (Tasks 10D.71, 10D.72, 10D.73)

- GSE149614 has only 6 broad labels (transcriptome/marker-based, not orthogonal).
- GEO metadata lists labels as "submitter-supplied processed data"; exact annotation protocol not fully specified.
- Original Lu et al. study reports 53 clusters; the 6 broad labels are a coarse reduction.
- No cross-dataset embedding, batch correction, label transfer, or formal similarity statistic was run.

### 5.7 Participant Overlap Unknown (Tasks 10D.71, 10D.74)

- GSE156625: 14 HCC patients (P1–P11, P13–P15) + HN1.
- GSE149614: 10 patients (HCC01–HCC10).
- **Different accession/label namespaces do not prove distinct participants.**
- No shared stable identifier, cross-study pseudonym, or custodian non-overlap statement.
- **Participant overlap is UNKNOWN — not confirmed, not ruled out.**
- GSE149614 must be described as "separate study/accession used for broad marker concordance," **not** as confirmed independent-participant replication.

### 5.8 Marker Panel and Threshold Limitations (Tasks 10D.73, 10D.74)

- 54-gene panel v1 is versioned and mapped to Ensembl GRCh38, but **original Task 10D.70 panel manifest was absent**; v1 records the set reproduced from existing evidence.
- Individual gene-level citations incomplete for some entries.
- Operational thresholds (20% detection, 1.2× enrichment, +20pp co-detection, 70% patient direction, 60% concentration, ≥20 cells/patient) are **descriptive screening rules, not validated biological cutoffs**.
- Cluster 15 at 59.9% demonstrates threshold sensitivity.
- No cell-level hypothesis tests, p-values, or statistical significance claimed.

### 5.9 Expression Metadata Discrepancy (Task 10D.74)

- `obs.n_counts` = sum of 19,852-gene author raw slot (exact match via `expm1`).
- Full 33,694-gene totals differ in 21,435 cells (max 2,139 counts).
- Canonical `bspai_total_counts` and `total_counts` = full 33,694-gene totals (all 73,589 cells).
- Task 10D.73 correctly used full-gene row sums for CP10k.
- **Future consumers must distinguish `n_counts` (19,852-gene) from `bspai_total_counts` (33,694-gene).**

---

## 6. Human Review Status (Task 10D.75)

| Status | Definition | Current State |
|---|---|---|
| **HUMAN REVIEW COMPLETED** | Actual feedback from identifiable, qualified human reviewer(s) received and documented with permission | ❌ Not achieved |
| **HUMAN REVIEW IN PROGRESS** | Review request sent; reviewer(s) identified; feedback not yet received | ❌ Not initiated |
| **HUMAN SCIENTIFIC REVIEW PENDING** | Review package ready; no qualified reviewer engaged or feedback received | ✅ **CURRENT** |

**The review package (7 documents) is complete and ready for qualified experts.** No reviewer names, affiliations, qualifications, review dates, comments, recommendations, or agreement statements exist because no human feedback has been obtained. The project explicitly does not fabricate reviews, simulate expert approval, or convert internal analysis into human review evidence.

---

## 7. Claims Supported and Prohibited

### 7.1 Claims Supported by Current Evidence

1. **Computational reproducibility:** The 21-cluster Leiden partition is computationally validated (determinism ARI 1.0, seed stability ARI 0.741, exact hash verification, observation alignment).
2. **Broad-lineage marker concordance (descriptive):** 5 clusters (7, 12, 13, 14, 15) satisfy the Task 10D.73 operational screen for broad myeloid, B/plasma, endothelial, and fibroblast/HSC lineages.
3. **Independent cohort marker patterns:** GSE149614 shows concordant broad myeloid, endothelial, fibroblast, B, and hepatocyte panel enrichment across 9–10 reference patients.
4. **Patient concentration is real:** Clusters 15 and 17–20 are enriched for specific HCC patients (HN1 excluded from denominators).
5. **GSE149614 is a separate public study** used for broad marker concordance at study/accession level.
6. **Participant overlap between GSE156625 and GSE149614 is unknown** — not confirmed, not ruled out.
7. **`obs.n_counts` provenance** = 19,852-gene author raw-slot total; full 33,694-gene totals are in `bspai_total_counts`.

### 7.2 Claims That Must Not Be Made (Explicitly Prohibited)

| Prohibited Claim | Reason |
|---|---|
| "The 21 clusters are validated cell types" | No orthogonal validation; computational partition only |
| "Any cluster is a malignant cell population" | Tumor-section label ≠ cell-level malignancy assay; hepatocyte RNA markers do not prove malignancy |
| "Cluster X is a [specific subtype] (e.g., CD4+ helper T, Kupffer cell, cancer-associated fibroblast, malignant hepatocyte)" | Subtype resolution not achieved; reference lacks granularity; no protein/orthogonal confirmation |
| "GSE149614 provides independent-participant replication" | Participant overlap unknown; no cross-study patient linkage |
| "RNA marker detection implies protein expression / cell function / therapeutic target validity" | RNA ≠ protein; no functional assays; no clinical evidence |
| "This assessment changes BSPAI global biological or ML readiness" | Readiness statuses unchanged; `not_independently_validated` label remains |
| "The 60% patient concentration threshold is a biological cutoff" | Operational descriptive rule only; cluster 15 at 59.9% demonstrates sensitivity |
| "Supported / Partially supported = biologically validated" | Operational descriptive labels under explicit criteria v1.1; not validation claims |
| "T/NK ambiguity is resolved" | GSE149614 pools T/NK; 5 clusters remain Ambiguous |

---

## 8. Final Decision Rationale

The decision **PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING** is the only conclusion fully consistent with the consolidated evidence because:

1. **Computational validity is established** but is distinct from biological validation (Task 10D.66, 10D.70, 10D.72).

2. **Broad-lineage marker concordance exists for 5 clusters** under explicit, versioned criteria (Task 10D.73), with independent cohort support from GSE149614 (Task 10D.71, 10D.73). This is the **maximum support the current evidence allows**.

3. **Critical gaps prevent full biological validation:**
   - No orthogonal protein/histology/spatial validation
   - No malignant-cell determination
   - T/NK/Treg/mast/biliary populations unresolved (reference lacks granularity)
   - Patient concentration in hepatocyte-like and fibroblast clusters prevents cross-patient reproducibility claims
   - Participant overlap between GSE156625 and GSE149614 unknown
   - Thresholds are operational, not biologically validated cutoffs

4. **Human scientific review is pending** (Task 10D.75). The review package is complete, but no qualified expert feedback has been received. Until such feedback is documented, the status must remain conditional.

5. **All prior task decisions are consistent** with this final decision:
   - Task 10D.70: PARTIAL VALIDATION
   - Task 10D.71: PARTIAL BIOLOGICAL SUPPORT
   - Task 10D.72: PARTIAL REPRODUCIBILITY; PARTIAL BROAD-LINEAGE MARKER SUPPORT
   - Task 10D.73: PARTIAL BROAD-LINEAGE SUPPORT ONLY
   - Task 10D.74: CONDITIONALLY READY — SPECIFIC EVIDENCE GAPS REMAIN
   - Task 10D.75: HUMAN SCIENTIFIC REVIEW PENDING

---

## 9. Conditions Required for Future Full Biological Validation

To upgrade from **PARTIALLY BIOLOGICALLY SUPPORTED** to **BIOLOGICALLY VALIDATED**, the following would be required (not exhaustive, illustrative):

| Evidence Category | Minimum Requirement |
|---|---|
| **Orthogonal identity** | Matched protein validation (flow cytometry, IHC, spatial proteomics) for each claimed lineage |
| **Malignant-cell determination** | Validated inferCNV / somatic CNV / mutation analysis linking specific clusters to malignant genotype |
| **Finer immune resolution** | Independently annotated reference with separate T, NK, NKT, Treg, mast classes; or TCR repertoire + protein validation |
| **Cross-patient reproducibility** | Same broad-lineage clusters recurrent across ≥3 independent HCC patients in independent cohort(s) |
| **Participant independence** | Custodian-confirmed non-overlap between GSE156625 and GSE149614 (or other reference) |
| **Threshold validation** | Biological/clinical correlation of operational thresholds (e.g., 60% concentration, 20pp co-detection) |
| **Qualified human review** | Documented agreement from independent experts in scRNA-seq, HCC pathology, immunology, computational biology |
| **Progenitor/biliary resolution** | Reference with curated cholangiocyte/ductal/progenitor categories + tissue context |

---

## 10. Next Steps for NSCLC, PDAC, and HNSCC

The HCC biological validation workflow (Tasks 10D.66–10D.76) establishes a template for the remaining three indications. The following steps should be applied to each:

### 10.1 NSCLC (GSE131907)

- **Current status:** 29 clusters; reused stored Leiden assignments from canonical `nsclc.h5ad`; computational validation `validated_computational`; biological interpretation `not_independently_validated`.
- **Required:** Full-gene raw-count reconstruction (if not existing); versioned marker panel for lung lineages; independent NSCLC reference cohort (e.g., Lambrechts et al. GSE127465, Kim et al. GSE131907 if separate); patient concentration analysis; T/NK/myeloid/epithelial resolution; qualified human review package.

### 10.2 PDAC (GSE205013)

- **Current status:** 30 clusters; new graph + Leiden on verified PCA artifact `pdac_200k_pca_test.h5ad`; computational validation `validated_computational`; biological interpretation `not_independently_validated`.
- **Required:** Full-gene raw-count reconstruction; versioned marker panel for pancreatic lineages (ductal, acinar, endocrine, stromal, immune); independent PDAC reference (e.g., Peng et al. GSE155698, Steele et al.); patient concentration analysis; epithelial/stromal/immune resolution; qualified human review package.

### 10.3 HNSCC (GSE164690)

- **Current status:** 27 clusters; reused stored Leiden assignments from canonical `hnscc.h5ad`; computational validation `validated_computational`; biological interpretation `not_independently_validated`.
- **Required:** Full-gene raw-count reconstruction; versioned marker panel for HNSCC lineages (epithelial, fibroblast, myeloid, T/NK, B/plasma); independent HNSCC reference (e.g., Puram et al. GSE103322, Lin et al.); patient concentration analysis; T/NK/epithelial resolution; qualified human review package.

### 10.4 Common Process for All Three

For each indication, execute the equivalent of Tasks 10D.70–10D.75:

1. **Biological coherence assessment** (same-study annotations + independent atlas markers)
2. **Independent cohort comparison** (public scRNA-seq of same cancer type; verify SHA-256, barcode joins, label provenance)
3. **Reproducibility audit** (local hashes, cell-ID joins, marker panel versioning, threshold prespecification)
4. **Final corrected assessment** (versioned panel, explicit criteria v1.1+, patient concentration, HN1-equivalent exclusion)
5. **Limitations and review readiness** (provenance discrepancies, participant overlap, unresolved populations)
6. **Qualified human scientific review package** (reviewer expertise matrix, specific questions, status tracking)
7. **Final decision document** (this template)

**Do not declare full biological validation for any indication without qualified human scientific review completion.**

---

## 11. Preservation and Compliance

This task complied with all preservation requirements:

- ✅ No canonical HCC data modified
- ✅ No clustering labels regenerated or changed
- ✅ No marker classifications altered to improve results
- ✅ No other datasets, feature stores, databases, Docker resources, or readiness statuses modified
- ✅ No evidence fabricated
- ✅ No reviewer feedback invented
- ✅ No commits or pushes performed
- ✅ All existing work and unrelated files preserved

**Only file created:** `docs/task_10d_76_hcc_final_biological_validation_decision.md`

---

## 12. Summary

The HCC biological validation evidence (Tasks 10D.70–10D.75) supports **partial broad-lineage marker concordance only**:

- **5 of 21 clusters** meet explicit operational criteria for broad myeloid, B/plasma, endothelial, and fibroblast/HSC lineages.
- **8 clusters** are partially supported (broad T, hepatocyte-like with patient concentration).
- **5 clusters** are ambiguous (T/NK conflicts unresolved by pooled reference).
- **3 clusters** are not assessable (Treg, mast, biliary/progenitor — no reference comparator).
- **No cluster** is independently validated as a cell type, malignant population, or therapeutic target.

**Qualified human scientific review is PENDING.** The review package is complete and ready, but no expert feedback has been received. Until documented qualified review supports a specific change, the status remains **PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING**.

All project-wide readiness decisions remain unchanged. The `not_independently_validated` biological interpretation label for all 21 HCC clusters remains in effect. Candidate target catalogues remain **PROPOSED CANDIDATES — NOT APPROVED**.

---

**End of Task 10D.76 Final Decision.**