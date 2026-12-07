# Task 10D.75 — HCC Qualified Human Scientific Review

**Review package compiled:** 2026-12-06  
**Status:** **HUMAN SCIENTIFIC REVIEW PENDING**  
**Scope:** Documentation of the review package, reviewer requirements, review request, and evidence of actual human expert feedback received (if any). No fabricated reviews, simulated approvals, or AI-generated endorsements.

---

## 1. Review Package Inventory

The following documents constitute the complete evidence package for independent qualified human scientific review:

| Document | Purpose | Key contents |
|---|---|---|
| `docs/task_10d_70_hcc_biological_validation_report.md` | Initial bounded biological coherence assessment of 21 computational clusters using same-study lineage map and independent marker references | 21-cluster marker table; 3 Supported / 15 Partially supported / 3 Ambiguous / 0 Unsupported; patient concentration findings; T/NK conflicts; PARTIAL VALIDATION decision |
| `docs/task_10d_71_hcc_independent_validation_report.md` | Independent GSE149614 marker-level comparison | Lu et al. GSE149614 public supplementary files verified (SHA-256); 71,915 cells, 10 patients, 6 broad labels; broad myeloid/endothelial/fibroblast/B/hepatocyte panel concordance; Agree 3 / Partially agree 15 / Cannot assess 3 |
| `docs/task_10d_72_hcc_biological_evidence_audit.md` | Read-only audit of Tasks 10D.70–10D.71 reproducibility | Local artifact hashes and cell-ID joins verified; external GEO files not independently accessible in audit environment; marker panel not fully versioned in earlier reports; recommendations for thresholds, panel provenance, reference label tracing |
| `docs/task_10d_73_hcc_final_biological_validation_report.md` | Corrected final assessment with versioned panel and explicit criteria | 54-gene panel versioned; criteria v1.1; HN1 exclusion corrected; 5 Supported / 8 Partially supported / 5 Ambiguous / 3 Not assessable / 0 Unsupported; PARTIAL BROAD-LINEAGE SUPPORT ONLY; `obs.n_counts` discrepancy noted |
| `docs/task_10d_73_hcc_marker_panel_v1.md` | Versioned 54-symbol positive marker panel with Ensembl GRCh38 IDs | Ten broad panels (hepatocyte, cholangiocyte/epithelial, endothelial, fibroblast/HSC, myeloid, T cell, NK, B/plasma, Treg, mast); no negative/exclusion markers; specificity limitations documented per gene |
| `docs/task_10d_73_hcc_validation_criteria.md` | Prespecified operational screening rules (v1.1) | 8 quantitative criteria (detection, panel prevalence, normalized expression, co-detection, competing panels, patient recurrence/concentration, tissue composition, external concordance); classification rules; explicit non-validation disclaimers |
| `docs/task_10d_74_hcc_remaining_limitations_and_review_readiness.md` | Provenance investigation, evidence gaps, and reviewer package | `obs.n_counts` = sum of author 19,852-gene raw slot; full 33,694-gene totals differ in 21,435 cells; patient concentration confirmed (clusters 15, 18–20); T/NK/Treg/mast/biliary unresolved; participant overlap between GSE156625 and GSE149614 UNKNOWN; 6 specific reviewer questions |

**All artifacts cited are read-only and preserved in their original locations.** No clustering labels, expression matrices, feature stores, database records, or readiness statuses were modified during Tasks 10D.70–10D.74.

---

## 2. Required Reviewer Expertise

A qualified human scientific review requires one or more independent experts with the following combined expertise:

| Domain | Specific competencies |
|---|---|
| **Single-cell RNA-seq methods and QC** | Gene-universe provenance (author feature set vs. full GEO reconstruction), count-normalization metadata (`n_counts` vs. `bspai_total_counts`), HVG selection and PCA scaling effects on downstream clustering, dropout and ambient RNA considerations, data integration vs. independent cohort comparison |
| **Liver tumour biology / HCC pathology** | Malignant vs. non-malignant hepatocyte distinction, tumour microenvironment cellular composition, adjacent-normal vs. healthy-donor tissue context, spatial and histological correlates of scRNA-seq clusters, HCC patient heterogeneity and tumour-state biology |
| **Immunology (T/NK/NKT/Treg/B/plasma/mast)** | Transcriptomic distinction of T, NK, NKT, Treg populations; cytotoxic marker overlap (NKG7, GNLY); CTLA4/TIGIT interpretation in activated vs. regulatory contexts; mast-cell protease/receptor signatures; B-cell vs. plasma-cell maturation states |
| **Computational biology / cross-cohort provenance** | Patient/sample grouping and concentration effects, cross-study batch and chemistry differences, marker-panel sensitivity and threshold dependence, participant overlap uncertainty in de-identified public cohorts, statistical vs. descriptive interpretation of detection fractions |

Reviewers must be independent of the BSPAI project team and must disclose any conflicts of interest. No reviewer names, affiliations, or endorsements are invented or assumed in this document.

---

## 3. Review Request

The following professional review request has been prepared for qualified experts:

---

### **Request for Qualified Human Scientific Review — HCC Cluster Biological Validation Evidence**

**To:** [Reviewer Name / Institution]  
**From:** BSPAI Project — Biological Validation Working Group  
**Date:** 2026-12-06  
**Subject:** Independent scientific assessment of HCC (GSE156625) 21-cluster computational analysis and broad-lineage marker evidence

#### **Background**

We seek your independent expert assessment of the biological evidence supporting broad-lineage marker coherence for 21 existing computational clusters derived from the HCC single-cell dataset GSE156625 (Sharma et al., Cell 2020). The clusters were produced by a reproducible Leiden pipeline on a canonical 2,000-HVG / PCA-50 artifact (73,589 cells). **No clustering was generated or modified for this review.** The question is strictly whether the current transcriptomic marker evidence, interpreted under explicit descriptive criteria, supports defensible broad-lineage statements — and what additional evidence would be required for stronger biological validation.

#### **Evidence package provided (7 documents)**

1. **Task 10D.70** — Initial marker coherence screen using same-study author-lineage map (Sharma et al. GSE156625) and independent liver atlas references (MacParland, Aizarani, HuBMAP/Azimuth).
2. **Task 10D.71** — Independent comparison to public GSE149614 (Lu et al., Nat Commun 2022): 71,915 cells, 10 patients, 6 broad labels (T/NK, Hepatocyte, Myeloid, B, Endothelial, Fibroblast). Raw-count supplementary files verified by SHA-256; marker-panel detection compared descriptively.
3. **Task 10D.72** — Audit of reproducibility: local artifacts and joins verified; external GEO files not independently accessible in audit; panel and threshold provenance gaps identified.
4. **Task 10D.73** — Corrected final assessment with versioned 54-gene panel (Ensembl GRCh38 IDs), explicit criteria v1.1, and HN1 healthy-donor exclusion. Classifications: 5 Supported, 8 Partially supported, 5 Ambiguous, 3 Not assessable, 0 Unsupported.
5. **Task 10D.73 Marker Panel v1** — 54 positive markers across 10 broad lineages; no exclusion markers; specificity limitations documented per gene.
6. **Task 10D.73 Validation Criteria v1.1** — 8 prespecified operational thresholds (detection ≥20% for ≥2 genes, panel 1.2× comparison, co-detection +20pp in ≥70% patients, patient recurrence ≥3 with expected direction in ≥70%, patient concentration ≤60%, external concordance 1.2× in ≥70% reference patients).
7. **Task 10D.74** — Remaining limitations: `obs.n_counts` provenance resolved (author 19,852-gene raw-slot total vs. full 33,694-gene totals); patient concentration confirmed (clusters 18–20 each >99% one patient); T/NK/Treg/mast/biliary unresolved; GSE156625/GSE149614 participant overlap **unknown**.

#### **Key findings for your review**

| Aspect | Summary |
|---|---|
| **21-cluster partition** | Computational Leiden output (seed stability ARI 0.741, silhouette −0.001, cluster/sample AMI 0.337). All 73,589 cells assigned; IDs exact-matched to canonical and raw matrices. |
| **Broad-lineage support (Task 10D.73)** | **Supported (5):** clusters 7 (myeloid), 12 (B/plasma), 13–14 (endothelial), 15 (fibroblast/HSC, threshold-sensitive). **Partially supported (8):** clusters 0, 2, 5, 9 (broad T); 17–20 (hepatocyte-like, patient-concentrated). **Ambiguous (5):** clusters 4, 6, 8, 10, 11 (T/NK conflicts). **Not assessable (3):** clusters 1 (Treg), 3 (mast), 16 (biliary/progenitor) — no external comparator class. |
| **Patient concentration** | Clusters 18, 19, 20: >99% from single HCC patients (P15, P8, P9) across multiple tumour sections. Cluster 15: 59.9% from P2 (just below 60% flag). HN1 excluded from cancer-patient denominators. |
| **Independent cohort (GSE149614)** | Broad myeloid, endothelial, fibroblast, B, hepatocyte panel concordance across 9–10 reference patients. Pooled T/NK label cannot resolve T vs NK, Treg, NKT. No mast, cholangiocyte/progenitor labels. Participant non-overlap not proven. |
| **Expression provenance** | Canonical X = normalized/log1p/HVG/scaled (not raw). Marker detection uses full-gene raw-count reconstruction (integer UMI counts, 33,694 genes). `obs.n_counts` = author 19,852-gene raw-slot total; canonical `bspai_total_counts` = full 33,694-gene total. |
| **Tissue composition** | All 21 clusters contain tumour + adjacent-normal + HN1 cells together. Tumour-section label ≠ malignant cell call. Hepatocyte markers in tumour sections do not prove malignancy. |

#### **Specific questions for your assessment**

1. **Broad-lineage plausibility** — Are the five Supported calls (myeloid, B/plasma, endothelial ×2, fibroblast/HSC) scientifically defensible as *descriptive marker concordance* under the disclosed panel, thresholds, and limitations? Is the threshold sensitivity of cluster 15 (fibroblast/HSC at 59.9% top-patient share) appropriately flagged?

2. **Patient concentration interpretation** — Should clusters 15 and 18–20 be interpreted *only* as patient-associated populations until independent patients reproduce the signal? What additional evidence (orthogonal assays, additional cohorts, spatial data, pathology correlation) would distinguish patient-specific biology from sample/preparation effects?

3. **Threshold framework** — Is the Task 10D.73 operational threshold framework appropriate for this descriptive purpose? Specifically: the ≥20-cell patient inclusion rule, the 60% concentration boundary, the 1.2× panel enrichment and +20pp co-detection thresholds, and the 70% patient-direction recurrence rule. Are these thresholds arbitrary, borrowed appropriately, or in need of adjustment?

4. **Finer immune/stromal distinctions** — What independent annotation or orthogonal evidence is needed to separate T, NK/NKT, Treg, mast, B/plasma, and biliary/progenitor populations in this dataset? The current reference (GSE149614) pools T/NK and lacks the other categories.

5. **Participant overlap language** — Is it acceptable to describe GSE149614 as "independent-study marker concordance" while participant overlap between GSE156625 and GSE149614 remains unknown? Should all "independent" wording be qualified or removed pending custodian confirmation of non-overlap?

6. **Metadata provenance for downstream use** — Is the author `obs.n_counts` field sufficiently documented as a 19,852-feature raw-slot count (not a full-library total) for future consumers? Should application surfaces explicitly distinguish it from `bspai_total_counts` (full 33,694-gene totals)?

#### **Claims you are NOT being asked to endorse**

- That any cluster is a validated cell type, malignant population, or therapeutic target.
- That the 21-way partition is a biologically reproducible taxonomy.
- That RNA marker detection implies protein expression, cell function, clinical relevance, or model readiness.
- That GSE149614 provides independent-participant replication (participant overlap is unknown).
- That any BSPAI global readiness status should change based on this review.

#### **Deliverable requested**

A brief written response (1–3 pages) addressing the six questions above, noting any additional concerns, and stating whether you **agree**, **partially agree**, or **disagree** with the current PARTIAL BROAD-LINEAGE SUPPORT ONLY interpretation. Please include your name, institutional affiliation, relevant expertise, date of review, and confirmation that you have no undisclosed conflict of interest.

#### **Materials access**

All seven documents, the versioned marker panel, criteria, and the corrected final result JSON (with criteria SHA-256 `980164b3192136b61a75f083370c7eda7ef75a4a363b3176a74b37a13f901989`) are available at the project repository. The external GSE149614 supplementary files (metadata and raw-count matrix) were retrieved from the official NCBI GEO FTP directory and their SHA-256 hashes are recorded in Task 10D.73.

---

## 4. Human Review Evidence

**No qualified human scientific review has been received as of the compilation date of this document.**

```
HUMAN SCIENTIFIC REVIEW PENDING
```

No reviewer name, affiliation, qualifications, review date, materials reviewed, questions addressed, comments, recommendations, or agreement/disagreement statements are recorded because no actual human expert feedback has been obtained.

**This is not a failure of the process.** The review package has been prepared and is ready for qualified experts. The project explicitly does not fabricate reviews, simulate expert approval, or convert internal AI-assisted analysis into human review evidence.

---

## 5. Outstanding Questions for Review

The following questions remain open pending qualified human review (from Task 10D.74, restated here for completeness):

1. **Broad-lineage defensibility** — Are the five Supported calls (myeloid, B/plasma, endothelial ×2, fibroblast/HSC) defensible as descriptive marker concordance under the published evidence and disclosed threshold sensitivity?

2. **Patient-enriched clusters** — Should clusters 15 and 18–20 be interpreted only as patient-associated populations until independent patients reproduce the signal? What additional evidence would distinguish biology from sample/preparation effects?

3. **Threshold appropriateness** — Is the Task 10D.73 operational threshold framework appropriate for this descriptive purpose, particularly the ≥20-cell display rule and the 60% concentration boundary?

4. **Finer immune/stromal resolution** — What independent annotation or orthogonal evidence is needed to separate T, NK/NKT, Treg, mast, B/plasma and biliary/progenitor populations in this dataset?

5. **Participant overlap language** — Is it acceptable to describe GSE149614 as independent-study marker concordance while participant overlap remains unknown, or should all "independent" wording be removed pending custodian confirmation?

6. **Metadata documentation** — Is the author `n_counts` field sufficiently documented as a 19,852-feature raw-slot count for future use, or should application/reporting surfaces explicitly distinguish it from full-gene `bspai_total_counts`?

---

## 6. Review Status

| Status | Definition | Current state |
|---|---|---|
| **HUMAN REVIEW COMPLETED** | Actual feedback from identifiable, qualified human reviewer(s) received and documented with permission | ❌ Not achieved |
| **HUMAN REVIEW IN PROGRESS** | Review request sent; reviewer(s) identified; feedback not yet received | ❌ Not initiated |
| **HUMAN SCIENTIFIC REVIEW PENDING** | Review package ready; no qualified reviewer engaged or feedback received | ✅ **CURRENT** |

**Decision:** The project status remains **PARTIAL BROAD-LINEAGE SUPPORT ONLY** (Task 10D.73 final decision). No biological validation claim, cell-type label, or readiness upgrade is authorized based on this review package alone.

---

## 7. Recommended Next Steps

1. **Identify and contact qualified reviewers** matching the expertise matrix in Section 2. Prioritize independence from the BSPAI project team and disclosure of conflicts of interest.

2. **Transmit the review request** (Section 3) with the complete 7-document package and access to versioned artifacts (marker panel, criteria, result JSON, GEO file hashes).

3. **Document all reviewer responses** verbatim in an addendum to this document, recording:
   - Reviewer identifier (name or permitted pseudonym)
   - Expertise and affiliation
   - Review date
   - Materials reviewed (confirming the 7-document package)
   - Answers to each of the six questions
   - Overall agreement level (agree / partially agree / disagree)
   - Additional recommendations or limitations

4. **Update review status** to `HUMAN REVIEW IN PROGRESS` upon reviewer engagement, and to `HUMAN REVIEW COMPLETED` only upon receipt and documentation of actual feedback.

5. **Do not change any project status, labels, or readiness indicators** until a completed qualified human review directly supports a specific change. The current `not_independently_validated` biological interpretation label for all HCC clusters remains in effect.

6. **If stronger evidence is needed**, consider:
   - A pre-registered, patient-aware pseudobulk or marker-profile concordance analysis on compatible tissue subsets of GSE149614 (after verifying GEO celltype annotation provenance)
   - Orthogonal protein/spatial/pathology validation for patient-enriched hepatocyte-like clusters
   - A reference with separately annotated T, NK, Treg, mast, and cholangiocyte/progenitor populations
   - Authorized cross-study participant linkage to resolve overlap uncertainty

---

## 8. Preservation and Compliance

This task complied with all preservation requirements:

- ✅ No canonical HCC data modified
- ✅ No clustering labels regenerated or changed
- ✅ No marker classifications modified to improve results
- ✅ No other datasets, feature stores, databases, Docker resources, or readiness statuses modified
- ✅ No evidence fabricated
- ✅ No commits or pushes performed
- ✅ All existing work and unrelated files preserved

The only file created by this task is this document: `docs/task_10d_75_hcc_qualified_human_scientific_review.md`.

---

## 9. Summary

The HCC biological validation evidence package (Tasks 10D.70–10D.74) has been compiled, versioned, and documented with explicit criteria, marker panel, independent cohort comparison, provenance corrections, and remaining limitations. The evidence supports **partial broad-lineage marker concordance only** — 5 of 21 clusters meet the operational screen, with patient concentration, T/NK ambiguity, unresolved Treg/mast/biliary populations, and unknown cross-study participant overlap as key limitations.

**A qualified human scientific review has not yet been obtained.** This document records the complete review package, the professional review request, the required expertise, the outstanding questions, and the current status of **HUMAN SCIENTIFIC REVIEW PENDING**. No further biological validation claims can be made until actual qualified expert feedback is received, documented, and explicitly supports a specific interpretation change.

---

**End of Task 10D.75 deliverable.**