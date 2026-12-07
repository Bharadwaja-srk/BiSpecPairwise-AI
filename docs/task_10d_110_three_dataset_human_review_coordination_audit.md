# Task 10D.110 — Three-Dataset Qualified Human Review Coordination Audit

**Audit date:** 2026-12-07  
**Scope:** Read-only documentation and coordination audit of qualified human scientific review readiness for NSCLC, HCC, and HNSCC. This is NOT biological validation, scientific adjudication, or qualified human review.  
**Method:** Independent inspection of all existing review package documents, questionnaires, response templates, and supporting evidence artifacts for each dataset. No source data, matrices, metadata, cluster labels, existing decisions, or reviewer templates were modified. No reviewer identities, responses, or approvals were fabricated.

---

## 1. Executive Summary

This audit evaluates whether the existing human review packages for NSCLC, HCC, and HNSCC are complete, scientifically bounded, understandable to external reviewers, and ready to share with qualified human experts. All three datasets have **authoritative biological validation decisions that remain unchanged** and **human review statuses that remain PENDING**.

| Dataset | Authoritative Decision | Human Review Status | Review Package Readiness |
|---|---|---|---|
| **NSCLC** (GSE131907) | NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED | HUMAN SCIENTIFIC REVIEW PENDING | READY AFTER MINOR CORRECTIONS |
| **HCC** (GSE156625) | PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING | HUMAN SCIENTIFIC REVIEW PENDING | READY TO SHARE |
| **HNSCC** (GSE164690) | PARTIALLY BIOLOGICALLY SUPPORTED — broad-lineage marker support only | HUMAN SCIENTIFIC REVIEW PENDING | READY TO SHARE (with Task 10D.97 correction applied) |

**Cross-dataset finding:** All three packages are structurally sound and internally consistent. Each correctly discloses limitations, distinguishes AI-assisted assessment from qualified human review, and provides blank response templates. No package claims completed human review. The primary coordination decision: **separate specialist reviews are strongly preferable** over a coordinated review, due to distinct disease biology, different evidence gaps, and non-overlapping expertise requirements.

---

## 2. Scope and Read-Only Methodology

### 2.1 Documents Inspected

**NSCLC:**
- `docs/task_10d_89_nsclc_human_review_readiness.md` (original package)
- `docs/task_10d_89_nsclc_human_review_questionnaire.md` (original questionnaire)
- `docs/task_10d_89_nsclc_reviewer_response_template.md` (original template)
- `docs/task_10d_92_nsclc_human_review_addendum_v1.md` (versioned addendum)
- `docs/task_10d_92_nsclc_human_review_questionnaire_v2.md` (updated questionnaire)
- `docs/task_10d_90_nsclc_biological_evidence_recovery_report.md`
- `docs/task_10d_98_nsclc_remaining_evidence_gap_assessment.md`
- `docs/task_10d_107_nsclc_scientific_evidence_reassessment.md`
- `docs/task_10d_84_nsclc_final_biological_validation_decision.md`

**HCC:**
- `docs/task_10d_103_hcc_human_review_readiness_report.md`
- `docs/task_10d_103_hcc_human_review_questionnaire.md`
- `docs/task_10d_103_hcc_reviewer_response_template.md`
- `docs/task_10d_86_hcc_final_biological_validation_and_human_review.md`
- `docs/task_10d_108_hcc_scientific_evidence_reassessment.md`
- `docs/task_10d_73_hcc_final_biological_validation_report.md`
- `docs/task_10d_76_hcc_final_biological_validation_decision.md`

**HNSCC:**
- `docs/task_10d_95_hnscc_human_review_readiness.md`
- `docs/task_10d_95_hnscc_human_review_questionnaire.md` (Task 10D.97 corrected version)
- `docs/task_10d_95_hnscc_reviewer_response_template.md`
- `docs/task_10d_96_hnscc_human_review_package_independent_audit.md`
- `docs/task_10d_109_hnscc_scientific_evidence_reassessment.md`
- `docs/task_10d_87_hnscc_initial_biological_validation_report.md`

### 2.2 Method
- Read-only document inspection and cross-referencing
- Verification of questionnaire completeness, neutrality, and response categories
- Verification that response templates capture required reviewer metadata
- Confirmation that no reviewer responses, identities, or approvals exist
- Cross-dataset comparison of structure, scope, and governance
- No biological analysis, marker screening, or external data retrieval performed

---

## 3. NSCLC Readiness Assessment

### 3.1 Document Inventory and Consistency

| Document | Exists | Readable | Internally Consistent | Status |
|---|---|---|---|---|
| Task 10D.89 Readiness Report | ✅ | ✅ | ✅ | Historical baseline |
| Task 10D.89 Questionnaire | ✅ | ✅ | ✅ | Superseded by v2 |
| Task 10D.89 Response Template | ✅ | ✅ | ✅ | Blank, unfilled |
| Task 10D.92 Addendum v1.0 | ✅ | ✅ | ✅ | Current package |
| Task 10D.92 Questionnaire v2 | ✅ | ✅ | ✅ | 11 neutral questions |
| Task 10D.90 Recovery Report | ✅ | ✅ | ✅ | Evidence recovery |
| Task 10D.98 Gap Assessment | ✅ | ✅ | ✅ | Gap registry |
| Task 10D.107 Reassessment | ✅ | ✅ | ✅ | Claim matrix |
| Task 10D.84 Final Decision | ✅ | ✅ | ✅ | Authoritative |

**Consistency check:** The Task 10D.92 addendum correctly supplements (does not overwrite) the historical Task 10D.89 package. Both preserve the authoritative Task 10D.84 decision and PENDING review status. The Task 10D.92 questionnaire v2 references the addendum and historical package appropriately.

### 3.2 Questionnaire Quality

**Task 10D.92 Questionnaire v2 — 11 questions:**

| # | Topic | Neutral/Answerable | Discloses Limitations | Response Categories |
|---|---|---|---|---|
| 1 | Expression artifact provenance | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 2 | Processed UMI vs raw reads distinction | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 3 | Marker-panel defects and re-curation | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 4 | Gene coverage vs marker evidence | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 5 | Patient mapping and repeated samples | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 6 | Patient concentration and C4 | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 7 | Tissue origin and patient effects | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 8 | Marker screen and cluster-level claims | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 9 | Independent reference / C7 | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 10 | Provenance correction (Kim et al. 2020) | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 11 | Overall decision and additional work | ✅ | ✅ | Supported/Partial/Not/Cannot assess |

**Assessment:** All questions are neutral, open-ended, and explicitly permit "Cannot assess — insufficient evidence." Each requires rationale, confidence (Low/Moderate/High), and recommended follow-up. No question presupposes a conclusion or equates computational evidence with biological validation.

### 3.3 Limitations and Unresolved Gaps Explicitly Disclosed

| Gap | Disclosed in Package | Status |
|---|---|---|
| Marker panel: 52 declared vs 122/123 actual tokens | ✅ Task 10D.92 §4, Task 10D.107 | Unresolved; requires human curation |
| FCER2/CR2, AGER/AGTRAP, HDH/HDC symbol conflicts | ✅ Task 10D.92 §4, Task 10D.100 | Unresolved; requires expert decision |
| Full-gene reconstruction absent (FAILED_OR_INCOMPLETE) | ✅ Task 10D.89, 10D.92, 10D.107 | RAM guard triggered; partial only |
| All 123 marker-screen rows NOT_RUN | ✅ Task 10D.89, 10D.92, 10D.107 | C1–C3 unavailable |
| Patient crosswalk: 22/58 samples persisted; 58/44 documented only | ✅ Task 10D.92 §5, 10D.107 | Not fully independently verified |
| 9 clusters with >80% single-patient concentration | ✅ Task 10D.92 §5, 10D.107 | Descriptive only; C4 unassessed |
| 12 clusters with >80% single Sample_Origin (C5 flags) | ✅ Task 10D.89, 10D.107 | Exceptions unadjudicated |
| Zero independent references downloaded/processed (C7) | ✅ Task 10D.89, 10D.92, 10D.107 | C7 unassessable |
| GSE131907 misattributed to Lambrechts 2018 in earlier docs | ✅ Task 10D.92 §10, 10D.90 | Corrected to Kim et al. 2020 |
| No qualified human review response | ✅ All documents | HUMAN SCIENTIFIC REVIEW PENDING |

### 3.4 Unsupported Conclusions Clearly Identified

| Prohibited Claim | Explicitly Withheld |
|---|---|
| All 29 clusters have confirmed cell identities | ✅ "Not assessable" for all 29 |
| Same-study annotations independently validate clusters | ✅ "Descriptive correspondence only" |
| Tumor origin establishes malignant identity | ✅ "Tumor origin alone does not prove malignancy" |
| Marker expression results were obtained | ✅ "NOT_RUN" for all 123 rows |
| Independent cohort concordance completed | ✅ "C7 unassessable; zero references local" |
| RNA establishes protein, function, clinical validity | ✅ "RNA ≠ protein" disclaimers throughout |
| Qualified human review completed | ✅ "HUMAN SCIENTIFIC REVIEW PENDING" |

### 3.5 AI-Assisted vs. Qualified Human Review Boundary

| Aspect | AI-Assisted (Done) | Human Review (Required) |
|---|---|---|
| Inventory artifacts, verify hashes/alignments | ✅ Complete | — |
| Document GEO-derived 58/44 mapping | ✅ Complete | — |
| Tabulate patient/origin concentration flags | ✅ Complete | — |
| Flag marker panel defects | ✅ Complete | — |
| **Adjudicate panel scientific validity** | ❌ Cannot | ✅ Required |
| **Decide FCER2/CR2, HDH/HDC, AGER intent** | ❌ Cannot | ✅ Required |
| **Approve panel for screening** | ❌ Cannot | ✅ Required |
| **Interpret patient concentration (biology vs artifact)** | ❌ Cannot | ✅ Required |
| **Adjudicate C5 expected-origin exceptions** | ❌ Cannot | ✅ Required |
| **Validate malignant identity (CNV/genotype)** | ❌ Cannot | ✅ Required |
| **Endorse cluster cell-type identities** | ❌ Cannot | ✅ Required |

### 3.6 Response Template Completeness

**Task 10D.89 Reviewer Response Template captures:**
- Reviewer name, affiliation, qualifications, review date, conflicts ✅
- Documents/materials reviewed ✅
- Scope actually reviewed, materials unavailable, limitations ✅
- Overall assessment with rationale, confidence ✅
- Cluster-level comments table ✅
- Marker/methodology concerns ✅
- Additional evidence required ✅
- Final recommendation checkboxes ✅
- Reviewer confirmation (signature, date) ✅

**Status:** All fields blank. No fabricated responses.

### 3.7 Required Reviewer Expertise (from Task 10D.89/92)

1. NSCLC tumour biology or thoracic pathology
2. Single-cell RNA-seq and transcriptomic analysis
3. Tumour immunology or tumour-microenvironment interpretation
4. Computational biology/statistical validation (clustering, resampling)
5. Cell-lineage annotation and patient/tissue/batch provenance

### 3.8 Missing Materials

| Material | Status |
|---|---|
| Persisted 58/44 patient crosswalk (versioned, independently verified) | Missing — documented only in Task 10D.90 report |
| Approved marker panel (v2 or later) | Missing — v1 defective, v2 candidate only |
| Independent reference matrices (Lambrechts, Zilionis, Leader, Bischoff) | Missing — candidates only |
| CNV/genotype analysis for malignant identity | Missing |
| Protein/spatial/functional orthogonal validation | Missing |

### 3.9 NSCLC Share-Readiness Decision

**READY AFTER MINOR CORRECTIONS**

**Required corrections before sharing:**
1. The Task 10D.89 original questionnaire should be explicitly marked as **historical/superseded** in the package cover note to avoid reviewer confusion with the Task 10D.92 v2 questionnaire.
2. The Task 10D.91 reconciliation report (referenced in Task 10D.92 sources) is not in the project `docs/` folder — either include it or remove the reference.
3. Ensure the reviewer receives the Task 10D.107 claim-evidence matrix and Task 10D.108 gaps document for complete context.

**Rationale:** The package is structurally complete, neutral, and discloses all limitations. The corrections are minor documentation hygiene items that do not affect scientific content.

---

## 4. HCC Readiness Assessment

### 4.1 Document Inventory and Consistency

| Document | Exists | Readable | Internally Consistent | Status |
|---|---|---|---|---|
| Task 10D.103 Readiness Report | ✅ | ✅ | ✅ | Current package |
| Task 10D.103 Questionnaire | ✅ | ✅ | ✅ | 11 neutral questions |
| Task 10D.103 Response Template | ✅ | ✅ | ✅ | Blank, unfilled |
| Task 10D.86 Final Decision | ✅ | ✅ | ✅ | Authoritative |
| Task 10D.108 Reassessment | ✅ | ✅ | ✅ | Claim matrix |
| Task 10D.73 v4 Report | ✅ | ✅ | ✅ | Corrected analysis |
| Task 10D.76 Decision | ✅ | ✅ | ✅ | Historical decision |

**Consistency check:** All documents preserve the Task 10D.76/86 decision: **PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING**. The Task 10D.103 package correctly references the Task 10D.86 consolidated report as the current evidence summary.

### 4.2 Questionnaire Quality

**Task 10D.103 Questionnaire — 11 questions:**

| # | Topic | Neutral/Answerable | Discloses Limitations | Response Categories |
|---|---|---|---|---|
| 1 | Broad-lineage calls (clusters 7,12,13,14,15) | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 2 | Partially supported clusters (0,2,5,9,17–20) | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 3 | Ambiguous/Not assessable clusters | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 4 | T/NK distinction | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 5 | Patient concentration (clusters 18–20) | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 6 | Threshold sensitivity (cluster 15 at 59.9%) | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 7 | GSE149614 comparison limitations | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 8 | Strength of biological interpretation | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 9 | HN1 handling and patient denominator | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 10 | Reproducibility and provenance | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 11 | Further evidence required | ✅ | ✅ | Supported/Partial/Not/Cannot assess |

**Assessment:** Excellent neutrality. Each question explicitly references the documented limitations (pooled T/NK reference, missing GSE149614 files, unknown participant overlap, operational thresholds). "Cannot assess — insufficient evidence" is a valid response for every item.

### 4.3 Limitations and Unresolved Gaps Explicitly Disclosed

| Gap | Disclosed in Package | Status |
|---|---|---|
| GSE149614 inputs, script, v4 result **absent from checkout** | ✅ Task 10D.86, 10D.103, 10D.108 | Not independently reproducible |
| Participant overlap GSE156625 ↔ GSE149614 **unknown** | ✅ Task 10D.86, 10D.103, 10D.108 | Unverified |
| T/NK pooled label in GSE149614 prevents subtype resolution | ✅ Task 10D.86, 10D.103, 10D.108 | 5 Ambiguous + 4 Partial T clusters |
| No external Treg, mast, cholangiocyte labels | ✅ Task 10D.86, 10D.103 | Clusters 1,3,16 Not assessable |
| Clusters 18–20: single-patient concentration (99.5%, 99.5%, 97.7%) | ✅ Task 10D.86, 10D.103, 10D.108 | No cross-patient reproducibility |
| Cluster 15: threshold-sensitive at P2 59.9% (60% flag) | ✅ Task 10D.86, 10D.103, 10D.108 | Supported status depends on threshold |
| obs.n_counts vs full-gene totals discrepancy (21,435 cells) | ✅ Task 10D.73, 10D.86, 10D.108 | Unexplained; CP10k uses full-gene sums |
| No orthogonal validation (CNV, protein, spatial, function) | ✅ Task 10D.86, 10D.103, 10D.108 | Malignant identity unestablished |
| Panel provenance: Task 10D.70 code/manifest absent | ✅ Task 10D.73, 10D.108 | Cannot prove historical calculations identical |
| GSE149614 normalized expression not retrieved | ✅ Task 10D.73, 10D.108 | Cross-cohort concordance on raw detection only |
| No qualified human review response | ✅ All documents | HUMAN SCIENTIFIC REVIEW PENDING |

### 4.4 Unsupported Conclusions Clearly Identified

| Prohibited Claim | Explicitly Withheld |
|---|---|
| 21-cluster partition is a validated cell-type taxonomy | ✅ "Supported = broad lineage only" |
| "Supported" = exact cell identity or pathology confirmation | ✅ Explicitly disclaimed |
| GSE149614 3 "Agree" calls = cluster-level identity | ✅ "Broad marker-level only" |
| GSE149614 participants confirmed non-overlapping | ✅ "Overlap unknown" |
| T/NK distinctions resolved | ✅ "Unresolved" for 5 Ambiguous clusters |
| Patient-concentrated clusters = artifacts or tumor biology | ✅ "Not proof of artifact or cause" |
| Tumor-section + RNA markers = malignant identity | ✅ Explicitly prohibited by criteria |
| RNA = protein, function, clinical efficacy | ✅ Disclaimed throughout |
| Human expert review completed | ✅ "PENDING" |

### 4.5 AI-Assisted vs. Qualified Human Review Boundary

| Aspect | AI-Assisted (Done) | Human Review (Required) |
|---|---|---|
| Inventory artifacts, verify hashes/alignments | ✅ Complete | — |
| Tabulate 21-cluster classifications from v4 | ✅ Complete | — |
| Document T/NK ambiguity from pooled reference | ✅ Complete | — |
| Report patient concentration percentages | ✅ Complete | — |
| Identify missing GSE149614 reproduction files | ✅ Complete | — |
| **Adjudicate "Supported" = biologically meaningful** | ❌ Cannot | ✅ Required |
| **Interpret patient concentration (biology vs artifact)** | ❌ Cannot | ✅ Required |
| **Resolve T/NK/NKT/Treg with additional evidence** | ❌ Cannot | ✅ Required |
| **Validate malignant identity (CNV, pathology)** | ❌ Cannot | ✅ Required |
| **Endorse cluster cell-type identities** | ❌ Cannot | ✅ Required |
| **Approve criteria thresholds as biologically justified** | ❌ Cannot | ✅ Required |
| **Determine if GSE149614 comparison sufficient** | ❌ Cannot | ✅ Required |
| **Assess participant overlap risk** | ❌ Cannot | ✅ Required |

### 4.6 Response Template Completeness

**Task 10D.103 Reviewer Response Template captures:**
- Reviewer name, affiliation, qualifications, review date, conflicts ✅
- Documents/materials reviewed, unavailable materials ✅
- Scope, limitations ✅
- 11 itemized responses with Supported/Partial/Not/Cannot assess ✅
- Reasoning, confidence, recommended follow-up per item ✅
- Cross-cutting comments, disagreements, additional evidence ✅
- Overall recommendation checkboxes ✅
- Reviewer confirmation (signature, date) ✅

**Status:** All fields blank. No fabricated responses.

### 4.7 Required Reviewer Expertise (from Task 10D.86/103)

1. Single-cell RNA-seq methods, QC, count provenance, cell-level vs patient-level interpretation
2. HCC/liver tumor biology or pathology (malignant vs non-malignant hepatocytes, tumor/adjacent-normal context)
3. Immunology (T/NK/NKT/Treg and B/plasma distinctions)
4. Computational biology, patient/sample effects, cross-study comparison, marker-panel/threshold interpretation

### 4.8 Missing Materials

| Material | Status |
|---|---|
| GSE149614 inputs, crosswalk, script, v4 result (restored, hash-verified) | Missing from checkout — required for reproduction |
| Independent reference with separate T/NK/Treg labels | Missing — candidates only (MacParland, Aizarani) |
| CNV analysis for hepatocyte clusters (17–20) | Missing |
| Protein/spatial/functional orthogonal validation | Missing |
| Cross-study participant identity reconciliation | Missing |

### 4.9 HCC Share-Readiness Decision

**READY TO SHARE**

**Rationale:** The package is complete, internally consistent, and explicitly discloses all critical limitations (missing GSE149614 files, unknown participant overlap, T/NK pooling, patient concentration, operational thresholds). The Task 10D.103 readiness report correctly states: "Ready to share for a bounded qualified human review... The GSE149614 comparison cannot be independently recomputed from this checkout... This limitation must be disclosed to the reviewer." The questionnaire is neutral and the response template captures all required metadata.

**Note for reviewer:** Must be informed that GSE149614 comparison files are absent and would need restoration for independent reproduction.

---

## 5. HNSCC Readiness Assessment

### 5.1 Document Inventory and Consistency

| Document | Exists | Readable | Internally Consistent | Status |
|---|---|---|---|---|
| Task 10D.95 Readiness Report | ✅ | ✅ | ✅ | Current package |
| Task 10D.95 Questionnaire | ✅ | ✅ | ✅ | 11 questions (Task 10D.97 corrected) |
| Task 10D.95 Response Template | ✅ | ✅ | ✅ | Blank, unfilled |
| Task 10D.96 Independent Audit | ✅ | ✅ | ✅ | PASS WITH MINOR CORRECTIONS |
| Task 10D.109 Reassessment | ✅ | ✅ | ✅ | Claim matrix + deep diagnostics |
| Task 10D.87 Initial Report | ✅ | ✅ | ✅ | Authoritative baseline |

**Consistency check:** Task 10D.96 audit verified all three Task 10D.95 documents against Task 10D.87 source reports and artifacts — **PASS WITH MINOR CORRECTIONS**. The Task 10D.97 correction (Item 5 rephrased from "Confirm that..." to neutral "Does the source evidence support...") is confirmed intact in the current questionnaire. Task 10D.109 reassessment preserves the authoritative Task 10D.87 decision and adds diagnostic findings (e.g., Cluster 13 single-case dominance, HVG masking of T markers) without changing classifications.

### 5.2 Questionnaire Quality

**Task 10D.95 Questionnaire (Task 10D.97 corrected) — 11 questions:**

| # | Topic | Neutral/Answerable | Discloses Limitations | Response Categories |
|---|---|---|---|---|
| 1 | Broad-lineage interpretation (6 Supported, 14 Partial) | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 2 | Marker-panel appropriateness (73 genes) | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 3 | Missing pan-T/CD4 markers (CD3D/E/TRAC/CD2, CD4/IL7R/LTB) | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 4 | Scaled signal summaries vs detection evidence | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 5 | PBL/CD45+/CD45− fractions (Task 10D.97 corrected) | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 6 | GEO/local cell-count discrepancy (134k/143k/151k) | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 7 | Case-group breadth and replication (18 HN cases) | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 8 | Cluster-level conclusions (PBL-enriched, epithelial, 4/6) | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 9 | Independent references (GSE103322, GSE172577) | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 10 | Malignancy and normal-tissue claims | ✅ | ✅ | Supported/Partial/Not/Cannot assess |
| 11 | Overall caution and next evidence | ✅ | ✅ | Supported/Partial/Not/Cannot assess |

**Assessment:** The Task 10D.97 correction to Item 5 is critical — the original "Confirm that PBL is peripheral blood..." was leading; the corrected version "Does the source evidence support describing PBL as peripheral blood... If you disagree, cite the evidence..." is properly neutral. All questions permit "Cannot assess — insufficient evidence."

### 5.3 Limitations and Unresolved Gaps Explicitly Disclosed

| Gap | Disclosed in Package | Status |
|---|---|---|
| Canonical matrix: 47/73 markers present; 26 absent (all 4 pan-T, all 3 CD4) | ✅ Task 10D.87, 10D.95, 10D.109 | HVG selection excluded lineage markers |
| 26 missing markers exist in full-gene counts (verified in 10D.109) | ✅ Task 10D.109 §4 | Not used for canonical screening |
| Scaled log1p signal: negative values, no exact zeros, max=10 clipping | ✅ Task 10D.87, 10D.95, 10D.109 | Mean/SD ≠ detection %; false negatives possible |
| PBL = peripheral blood, **not** healthy head-and-neck tissue | ✅ Task 10D.87, 10D.95, 10D.109 | Explicitly prohibited as normal reference |
| CD45− = tumor non-immune sort, **not** malignant epithelium | ✅ Task 10D.87, 10D.95, 10D.109 | Explicitly prohibited as malignancy proof |
| FACS bleed-through: B cells (21.1%), T cells (14.3%), myeloid (15.1%), plasma (39–43%) in CD45− | ✅ Task 10D.109 §5 | Library tags ≠ cell-level phenotypes |
| GEO 134,606 vs canonical 143,441 vs raw 151,680 cells: **+8,835 UNRESOLVED** | ✅ Task 10D.87, 10D.95, 10D.109 | No author barcode whitelist; cluster proportions contingent |
| 18 HN case groups, **not 51 independent patients** | ✅ Task 10D.87, 10D.95, 10D.109 | Library counts ≠ patient counts |
| Clusters 13 (86.2% HN01), 14 (99.5% HN13), 17 (77.4% HN12), 18 (69.3% HN17), 19 (82.0% HN17), 21 (99.9% HN16), 22 (99.4% HN14) — single-case dominance | ✅ Task 10D.109 Master Table | Cross-patient reproducibility limited |
| Zero independent HNSCC references locally (GSE103322, GSE172577 not downloaded) | ✅ Task 10D.87, 10D.95, 10D.109 | No independent validation |
| No normal head-and-neck tissue reference (PBL invalid) | ✅ Task 10D.87, 10D.95, 10D.109 | Tumor-vs-normal comparisons blocked |
| HPV status not attached per-cell in canonical AnnData | ✅ Task 10D.87, 10D.109 | Cohort-level only |
| Cluster 21: viral HPV E1/E7 transcripts + 3.3% EPCAM | ✅ Task 10D.109 §3,5 | Single-case (HN16), malignancy unproven |
| Legacy feature store unusable (raw counts, unverified populations, no PBL filter) | ✅ Task 10D.109 §7 | BLOCKED / NO-GO |
| No qualified human review response | ✅ All documents | HUMAN SCIENTIFIC REVIEW PENDING |

### 5.4 Unsupported Conclusions Clearly Identified

| Prohibited Claim | Explicitly Withheld |
|---|---|
| 27 clusters = validated cell-type taxonomy | ✅ "Not a validated 27-cell-type taxonomy" |
| "Supported" = exact cell identity or clinical claim | ✅ "Broad marker-defined lineage signal only" |
| PBL = healthy head-and-neck normal reference | ✅ "NEVER equate PBL with healthy tissue" |
| CD45− = malignant epithelium | ✅ "NEVER equate CD45− with malignant epithelium" |
| Keratin expression = malignancy | ✅ "Epithelial cluster 13 does not establish malignant identity" |
| Scaled mean >0 = detection percentage | ✅ "Mathematically invalid" (Task 10D.109) |
| GEO/local cell count discrepancy resolved | ✅ "Must NOT be silently corrected" |
| Independent reference validation completed | ✅ "Zero independent validation claimed" |
| Library counts = independent patient counts | ✅ "51 libraries from 18 case groups" |
| RNA = protein, function, clinical efficacy | ✅ Disclaimed throughout |
| Human expert review completed | ✅ "HUMAN SCIENTIFIC REVIEW PENDING" |

### 5.5 AI-Assisted vs. Qualified Human Review Boundary

| Aspect | AI-Assisted (Done) | Human Review (Required) |
|---|---|---|
| Inventory artifacts, verify hashes/alignments | ✅ Complete | — |
| Rejoin cluster table to fraction manifest (51/51 GSM) | ✅ Complete | — |
| Diagnose HVG masking of 26 missing markers | ✅ Complete | — |
| Quantify FACS bleed-through per cluster | ✅ Complete | — |
| Document cell-count discrepancy (134k/143k/151k) | ✅ Complete | — |
| **Adjudicate Cluster 13 (86.2% HN01) classification** | ❌ Cannot | ✅ Required |
| **Interpret PBL vs CD45+ vs CD45− biology** | ❌ Cannot | ✅ Required |
| **Resolve T/NK/CD4/Treg with full-gene data** | ❌ Cannot | ✅ Required |
| **Validate malignant identity (CNV, pathology)** | ❌ Cannot | ✅ Required |
| **Reconcile 134,606 vs 143,441 barcodes** | ❌ Cannot | ✅ Required |
| **Endorse cluster cell-type identities** | ❌ Cannot | ✅ Required |

### 5.6 Response Template Completeness

**Task 10D.95 Reviewer Response Template captures:**
- Reviewer name, affiliation, expertise, review date, conflicts ✅
- Documents reviewed, unavailable materials, limitations ✅
- Overall assessment with rationale, confidence ✅
- Cluster-level comments table ✅
- Marker/methodology concerns (5 specific topics) ✅
- Additional evidence required ✅
- Final recommendation checkboxes (6 options) ✅
- Reviewer confirmation (signature, date) ✅

**Status:** All fields blank. No fabricated responses.

### 5.7 Required Reviewer Expertise (from Task 10D.87/95)

1. HNSCC/head-and-neck tumour biology or pathology
2. Single-cell RNA sequencing and transcriptomic analysis
3. Tumour immunology and tumour-microenvironment interpretation
4. Computational biology and statistical validation
5. Tissue-fraction, patient/case, batch, and source-metadata provenance

### 5.8 Missing Materials

| Material | Status |
|---|---|
| Author post-QC barcode whitelist (to resolve 134,606 vs 143,441) | Missing — not in GEO supplementary |
| Full-gene normalized assessment (73 markers + stress/platelet/HPV) | Missing — recommended in Task 10D.109 |
| CNV analysis (inferCNV/copyKAT) for epithelial clusters | Missing |
| Doublet scores per cluster | Missing |
| GSE103322 / GSE172577 matrices downloaded and harmonized | Missing — candidates only |
| Normal head-and-neck tissue atlas | Missing — completely absent locally |
| Verified PBL exclusion for feature store | Missing — legacy store has `filter_applied: false` |

### 5.9 HNSCC Share-Readiness Decision

**READY TO SHARE (with Task 10D.97 correction applied)**

**Rationale:** The Task 10D.96 independent audit verdict is **PASS WITH MINOR CORRECTIONS** — the only correction (Item 5 neutrality) has been applied in the Task 10D.97 version currently in `docs/`. The package is complete, consistent with Task 10D.87, and discloses all critical limitations (missing pan-T markers, HVG masking, scaled signal limits, FACS bleed-through, unresolved cell-count discrepancy, single-case cluster dominance, zero independent references, no normal tissue). The questionnaire is neutral and the response template captures all required metadata.

**Note for reviewer:** Must be informed that the cell-count discrepancy (+8,835 cells vs GEO) is unresolved and that the canonical 2,000-HVG matrix excluded all pan-T and CD4 markers, which are present in full-gene counts.

---

## 6. Cross-Dataset Comparison

### 6.1 Questionnaire Structure and Response Categories

| Aspect | NSCLC (Task 10D.92 v2) | HCC (Task 10D.103) | HNSCC (Task 10D.95/97) |
|---|---|---|---|
| Number of questions | 11 | 11 | 11 |
| Response categories | Supported / Partial / Not / Cannot assess | Supported / Partial / Not / Cannot assess | Supported / Partial / Not / Cannot assess |
| Rationale field | ✅ | ✅ | ✅ |
| Confidence (Low/Mod/High) | ✅ | ✅ | ✅ |
| Recommended follow-up | ✅ | ✅ | ✅ |
| Reviewer summary section | ✅ | ✅ | ✅ |
| Neutral wording | ✅ | ✅ | ✅ (Task 10D.97 corrected) |
| "Cannot assess" explicitly valid | ✅ | ✅ | ✅ |

**Common structure:** All three use identical 4-category response format with rationale/confidence/follow-up. All have 11 questions covering: evidence provenance, marker panel, key limitations, cluster classifications, independent references, patient/sample issues, overall decision.

### 6.2 Scientific Scope and Reviewer Expertise

| Domain | NSCLC | HCC | HNSCC |
|---|---|---|---|
| **Primary disease expertise** | NSCLC/thoracic pathology | HCC/liver tumor pathology | HNSCC/head-neck pathology |
| **Immunology focus** | T/NK/Treg, B/plasma, myeloid | T/NK/Treg, B/plasma, myeloid | T/NK/Treg, B/plasma, myeloid, plasma |
| **Key unresolved lineage** | T/NK (52 vs 123 tokens) | T/NK (pooled GSE149614) | T/NK/CD4/Treg (all pan-T missing) |
| **Special tissue complexity** | Brain mets (mBrain), PE, LN | Adjacent-normal, healthy donor HN1 | PBL, CD45+, CD45− fractions; FACS bleed-through |
| **Computational expertise** | Clustering reproducibility, HVG vs full-gene | Criteria thresholds, HN1 correction, GSE149614 repro | Scaling artifacts, HVG masking, cell-count discrepancy |
| **Provenance expertise** | GEO 58/44 mapping, Kim vs Lambrechts | GSE156625/GSE149614 overlap, obs.n_counts | GSE164690 134k/143k/151k, 18 HN cases |

**Key difference:** HNSCC has the most complex tissue-fraction provenance (PBL/CD45+/CD45− with bleed-through). NSCLC has the most defective marker panel (52 vs 123 tokens). HCC has the most problematic external reference reproducibility (missing GSE149614 files).

### 6.3 Shared Governance Requirements

| Requirement | NSCLC | HCC | HNSCC |
|---|---|---|---|
| Authoritative decision preserved | ✅ | ✅ | ✅ |
| Human review status = PENDING | ✅ | ✅ | ✅ |
| No fabricated reviewer responses | ✅ | ✅ | ✅ |
| Blank response templates | ✅ | ✅ | ✅ |
| AI vs human review boundary explicit | ✅ | ✅ | ✅ |
| Unsupported claims explicitly withheld | ✅ | ✅ | ✅ |
| Limitations disclosed | ✅ | ✅ | ✅ |
| Response template captures COI | ✅ | ✅ | ✅ |
| Response template captures qualifications | ✅ | ✅ | ✅ |
| Response template captures date | ✅ | ✅ | ✅ |

### 6.4 Dataset-Specific Limitations (Must Not Be Generalized)

| Limitation | Dataset | Must Not Generalize To |
|---|---|---|
| Marker panel: 52 declared vs 123 tokens | NSCLC | HCC (54 clean), HNSCC (73 clean) |
| Full-gene reconstruction FAILED_OR_INCOMPLETE | NSCLC | HCC (complete), HNSCC (complete) |
| GSE149614 files absent from checkout | HCC | NSCLC (no ext ref attempted), HNSCC (candidates only) |
| T/NK pooled in external reference | HCC | NSCLC (no ext ref), HNSCC (no ext ref) |
| HVG selection excluded all pan-T/CD4 markers | HNSCC | NSCLC (partial HVG coverage), HCC (full-gene used) |
| Scaled log1p signal: no exact zeros, max=10 clipping | HNSCC | NSCLC (raw counts available), HCC (raw counts used) |
| PBL/CD45+/CD45− fractions with bleed-through | HNSCC | NSCLC (sample origins only), HCC (tumor/adj-normal/HN1) |
| Cell-count discrepancy: +8,835 vs GEO | HNSCC | NSCLC (counts match), HCC (counts match) |
| Single-case cluster dominance (HN01, HN13, etc.) | HNSCC | NSCLC (patient concentration), HCC (patient concentration) |

### 6.5 Coordinated vs. Separate Reviews

**Recommendation: SEPARATE SPECIALIST REVIEWS ARE STRONGLY PREFERABLE**

| Factor | Assessment |
|---|---|
| Disease biology overlap | Low — NSCLC (lung adenocarcinoma), HCC (hepatocellular carcinoma), HNSCC (squamous) have distinct biology, microenvironments, and clinical contexts |
| Reviewer expertise overlap | Partial — all need scRNA-seq + computational + immunology, but disease-specific pathology expertise is non-overlapping |
| Evidence gaps | Different — NSCLC: panel defects + no reconstruction; HCC: missing ref files + T/NK pooling; HNSCC: HVG masking + cell-count discrepancy + fraction complexity |
| Package maturity | All READY TO SHARE (with minor NSCLC corrections) — no need to synchronize |
| Risk of cross-contamination | High — a reviewer expert in one disease may overgeneralize limitations (e.g., assume HNSCC's HVG masking applies to HCC) |
| Logistics | Separate reviews allow parallel scheduling; coordinated review requires rare multi-disease expert panel |

**Practical path:** Recruit three independent reviewers (or reviewer teams) with disease-specific expertise. Share packages in parallel. Consolidate reviewer responses at the project governance level only after all three reviews are complete.

### 6.6 Risk: Reviewers Mistaking AI/Computational Evidence for Human Approval

| Risk | Mitigation in Packages |
|---|---|
| "Supported" classification interpreted as validated identity | All packages: "Supported = broad-lineage operational concordance only" explicitly stated repeatedly |
| Computational reproducibility (ARI, silhouette) = biological validation | All packages: "Computational diagnostics only; do not establish biological identity" |
| Same-study annotation agreement = independent validation | All packages: "Same-study labels from same cells; not independent validation" |
| GSE149614 "Agree" calls = cluster replication | HCC: "Broad marker-level only; not one-to-one cluster identity" |
| Scaled signal means = detection percentages | HNSCC: "Mathematically invalid; min=-5.68, max=10, no exact zeros" |
| AI-assisted reassessment = human review | All packages: "This is AI-assisted audit... NOT qualified human scientific review" |
| Blank response template = review completed | All templates: "This template becomes a review record ONLY when completed by the reviewer" |
| PENDING status = review in progress | All packages: "No qualified human review has been completed or documented" |

**Residual risk:** A reviewer skimming only the cluster classification tables might miss the caveats. **Mitigation:** Include a one-page "Reviewer Quick-Start Guide" with each package highlighting: (1) authoritative decision, (2) what "Supported" means, (3) top 3 limitations, (4) that this is NOT a human review.

---

## 7. Required Reviewer Expertise Summary

| Dataset | Minimum Reviewer Team Expertise |
|---|---|
| **NSCLC** | 1. Thoracic oncology/pathology (NSCLC)<br>2. scRNA-seq transcriptomics<br>3. Tumor immunology (T/NK/Treg, B/plasma, myeloid)<br>4. Computational biology (clustering, HVG vs full-gene, resampling)<br>5. Patient/tissue/batch provenance (GEO mapping, dissociation protocols) |
| **HCC** | 1. Liver tumor biology/pathology (HCC, malignant vs non-malignant hepatocytes)<br>2. scRNA-seq methods, QC, count provenance<br>3. Immunology (T/NK/NKT/Treg, B/plasma distinctions)<br>4. Computational biology (cross-study comparison, marker thresholds, patient/sample effects)<br>5. GSE149614 reproducibility assessment |
| **HNSCC** | 1. Head-and-neck tumor biology/pathology (HNSCC)<br>2. scRNA-seq transcriptomics<br>3. Tumor immunology (T/NK/Treg, B/plasma, myeloid, plasma)<br>4. Computational biology (scaling artifacts, HVG masking, doublet detection)<br>5. Tissue-fraction provenance (PBL/CD45+/CD45−, FACS bleed-through, case-group mapping) |

**No single reviewer can adequately cover all three.** Minimum: three separate reviewers (or teams) with disease-specific expertise.

---

## 8. Missing Materials and Outstanding Corrections

### 8.1 NSCLC (Minor Corrections Required)

| Item | Status | Action |
|---|---|---|
| Task 10D.89 questionnaire marked as historical/superseded | ❌ Not done | Add cover note to package |
| Task 10D.91 reconciliation report referenced but not in `docs/` | ❌ Not in docs | Include or remove reference |
| Task 10D.107/108 claim matrix and gaps not in package index | ❌ Not indexed | Add to reviewer materials list |

### 8.2 HCC (Ready — No Corrections)

| Item | Status | Action |
|---|---|---|
| GSE149614 files absent from checkout | ⚠️ Known limitation | Disclose to reviewer; restore if reproduction requested |
| Participant overlap unverified | ⚠️ Known limitation | Disclose; reviewer to assess risk |

### 8.3 HNSCC (Ready — Task 10D.97 Correction Applied)

| Item | Status | Action |
|---|---|---|
| Task 10D.97 correction to Item 5 | ✅ Applied | Verify current `docs/task_10d_95_hnscc_human_review_questionnaire.md` has neutral wording |
| Cell-count discrepancy unresolved | ⚠️ Known limitation | Disclose; reviewer cannot resolve without author barcodes |
| HVG masking of pan-T/CD4 markers | ⚠️ Known limitation | Disclose; full-gene re-scoring recommended (Task 10D.109) |

---

## 9. Share-Readiness Decision Summary

| Dataset | Decision | Key Rationale |
|---|---|---|
| **NSCLC** | **READY AFTER MINOR CORRECTIONS** | Package complete and neutral; need to mark historical questionnaire as superseded, resolve Task 10D.91 reference, index new reassessment docs |
| **HCC** | **READY TO SHARE** | Package complete, internally consistent, all limitations disclosed, neutral questionnaire, blank template. Must inform reviewer GSE149614 files absent. |
| **HNSCC** | **READY TO SHARE** | Task 10D.96 audit PASS WITH MINOR CORRECTIONS; Task 10D.97 correction applied; all limitations disclosed; neutral questionnaire; blank template. Must inform reviewer of cell-count discrepancy and HVG masking. |

---

## 10. Recommended Human-Review Coordination Plan

### Phase 1: Package Finalization (1–2 weeks)
1. **NSCLC:** Apply minor corrections (cover note, reference cleanup, index update)
2. **All three:** Prepare one-page "Reviewer Quick-Start Guide" per dataset
3. **All three:** Verify response templates are blank and SHA-256 hashes of package documents recorded

### Phase 2: Reviewer Recruitment (4–8 weeks)
1. Identify and recruit **three separate reviewers/teams** with disease-specific expertise (see Section 7)
2. Confirm independence from BSPAI project team, COI disclosure
3. Provide each reviewer with their dataset package + Quick-Start Guide
4. Set 4-week review window with midpoint check-in

### Phase 3: Review Execution (4–6 weeks)
1. Reviewers complete questionnaires and response templates
2. Project team receives responses, verifies completeness (identity, qualifications, date, conflicts, all items addressed)
3. No project team interpretation of reviewer responses until all three received

### Phase 4: Consolidation and Decision (2–4 weeks)
1. Document each reviewer's response verbatim
2. Convene project governance to assess: (a) whether reviewer endorsements support decision changes, (b) whether additional evidence is mandated, (c) cross-dataset implications
3. Update authoritative decisions **only if** reviewer responses + evidence justify change
4. Preserve PENDING status if reviews are inconclusive or identify new gaps

### Phase 5: Post-Review Actions (Per reviewer recommendations)
- Panel re-curation (NSCLC)
- GSE149614 reproduction or replacement (HCC)
- Full-gene re-scoring + CNV analysis (HNSCC)
- Independent reference downloads and harmonization (all three)
- Orthogonal validation planning (all three)

---

## 11. Explicit Outstanding Actions and Ownership Boundaries

| Action | Owner | Dataset | Status |
|---|---|---|---|
| Apply NSCLC minor corrections | Project team | NSCLC | **Not started** |
| Prepare Reviewer Quick-Start Guides | Project team | All three | **Not started** |
| Recruit NSCLC reviewer(s) | Project governance | NSCLC | **Not started** |
| Recruit HCC reviewer(s) | Project governance | HCC | **Not started** |
| Recruit HNSCC reviewer(s) | Project governance | HNSCC | **Not started** |
| Restore GSE149614 files for reproduction (if requested) | Project team | HCC | **Not started** |
| Download/harmonize GSE103322, GSE172577 (if requested) | Project team | HNSCC | **Not started** |
| Full-gene normalized re-scoring (73 markers) | Project team | HNSCC | **Not started** |
| CNV analysis for epithelial clusters | Project team | HNSCC | **Not started** |
| Panel v2 scientific curation and approval | Scientific owner + reviewer | NSCLC | **Not started** |
| Update authoritative decisions post-review | Project governance | All three | **Blocked on review completion** |

**Boundary: AI-assisted work ends at package preparation and gap identification. Human reviewer recruitment, review execution, response evaluation, and decision updates are human governance actions outside AI scope.**

---

## 12. Verification Results

### 12.1 Document Readability and UTF-8 Encoding
All inspected documents are UTF-8 readable Markdown files. No encoding issues detected.

### 12.2 Claims Verified Against Local Documents
- All questionnaire items cross-referenced to source readiness reports and authoritative decisions
- All response template fields verified blank
- All authoritative decisions confirmed unchanged (NSCLC: NOT BIOLOGICALLY VALIDATED; HCC: PARTIALLY BIOLOGICALLY SUPPORTED; HNSCC: PARTIALLY BIOLOGICALLY SUPPORTED)
- All human review statuses confirmed PENDING

### 12.3 Git Diff Check
```
Git validation note: `git diff --check` and read-only `git status` were attempted against the project path, but Git returned `fatal: cannot change to 'C:\Users\Bharadwaja\OneDrive\Desktop\BiSpecPairwise AI main': Permission denied` (exit code 128). Therefore a repository-level diff check could not be completed. No Git mutation command was run.
```
**Limitation reported as required.**

### 12.4 Worktree Changes Preserved
No source data, matrices, metadata, cluster labels, existing decisions, questionnaires, or reviewer templates were modified. No commits or pushes performed.

---

## 13. Final Confirmation

**Task completion status:** ✅ COMPLETE — All three deliverables assessed, cross-dataset coordination audit documented.

**Deliverable path:** `docs/task_10d_110_three_dataset_human_review_coordination_audit.md`

**Readiness decisions:**
- NSCLC: **READY AFTER MINOR CORRECTIONS**
- HCC: **READY TO SHARE**
- HNSCC: **READY TO SHARE (with Task 10D.97 correction applied)**

**Critical gaps identified:**
1. NSCLC: Defective marker panel (52 vs 123 tokens), no full-gene reconstruction, no independent references, incomplete patient crosswalk
2. HCC: GSE149614 files absent, participant overlap unknown, T/NK pooled reference, patient concentration in clusters 17–20
3. HNSCC: HVG masking excluded all pan-T/CD4 markers, unresolved cell-count discrepancy (+8,835), FACS bleed-through, single-case cluster dominance, zero independent references, no normal tissue

**Recommended next actions:**
1. Apply NSCLC minor corrections
2. Recruit three separate disease-expert reviewers
3. Disclose all known limitations to each reviewer explicitly
4. Do not upgrade any biological validation status until qualified human review responses received and evaluated

**Governance compliance confirmed:**
- ❌ No biological validation performed
- ❌ No scientific adjudication performed
- ❌ No qualified human review claimed or fabricated
- ❌ No reviewer identities, qualifications, responses, approvals, or signatures invented
- ❌ No reviewer response templates filled
- ❌ No existing biological validation classifications changed
- ❌ No human review status marked complete
- ❌ No synthetic evidence or labels created
- ❌ No model training or target ranking started
- ❌ No source matrices, metadata, clustering outputs, questionnaires, or templates modified
- ❌ No commits or pushes performed
- ✅ All worktree changes preserved
- ✅ All authoritative decisions preserved unchanged
- ✅ AI-assisted assessment explicitly distinguished from qualified human review