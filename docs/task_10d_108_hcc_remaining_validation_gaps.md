# Task 10D.108 — HCC Remaining Validation Gaps

**Audit date:** 2026-12-07  
**Scope:** Explicit identification of what additional evidence is needed for stronger biological conclusions. Derived from Task 10D.108 scientific evidence reassessment.  
**Authoritative decision (UNCHANGED):** PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING  
**Qualified human review status (UNCHANGED):** HUMAN SCIENTIFIC REVIEW PENDING  

---

## 1. Gap Taxonomy

| Gap Category | Count | Description |
|---|---:|---|
| **Independent Reference Reproducibility** | 3 | GSE149614 inputs, analysis code, participant overlap |
| **Lineage Resolution** | 4 | T/NK distinction, Treg, mast, cholangiocyte/progenitor |
| **Patient-Level Reproducibility** | 3 | Clusters 17–20 single-patient; cluster 15 threshold; cross-patient validation |
| **Orthogonal Validation** | 4 | CNV/malignancy, protein, spatial, functional/clinical |
| **Criteria & Thresholds** | 2 | Operational vs. biological cutoffs; count provenance discrepancy |
| **Panel & Provenance** | 2 | Historical panel audit; normalized reference values |
| **Governance** | 2 | Qualified human review; scientific-owner authorization |

**Total identified gaps: 20**

---

## 2. Detailed Gap Registry

### 2.1 Independent Reference Reproducibility Gaps

| Gap ID | Gap Title | Current State | Required Action | Blocker For |
|---|---|---|---|---|
| GAP-IR-01 | **GSE149614 reference inputs missing from checkout** | Supplementary metadata, counts, versioned crosswalk, mapping JSON under `reference_inputs/task_10d_73_gse149614_v1/` are **absent**; hashes recorded but files not present | Restore exact versioned inputs from documented source (GEO FTP); verify SHA-256 hashes match Task 10D.73 records before any reproduction attempt | Independent reproduction of GSE149614 comparison |
| GAP-IR-02 | **GSE149614 analysis script and v4 result missing** | `reassess_local_hcc_clusters_v2.py` and `local_hcc_cluster_reassessment_v4.json` not in checkout; intermediate v1/v2/v3 JSON retained but superseded | Restore exact script and v4 output; rehash against recorded SHA-256 (`a79192e0...` script, `55afe209...` v4 result); do not generate replacement results | Independent verification of external concordance claims |
| GAP-IR-03 | **Participant overlap between GSE156625 and GSE149614 unknown** | Task 10D.74, 10D.76, 10D.86 all state overlap unknown; different accessions ≠ non-overlapping participants | Perform cross-study patient identity reconciliation (requires access to protected metadata or direct study coordination); document overlap status explicitly | Claim of independent cohort validation |

### 2.2 Lineage Resolution Gaps

| Gap ID | Gap Title | Current State | Required Action | Blocker For |
|---|---|---|---|---|
| GAP-LR-01 | **T/NK distinction unresolved (5 Ambiguous clusters + 4 Partially supported T clusters)** | GSE149614 pools T/NK; local markers overlap (NKG7/GNLY shared); co-detection Δ <20 pp for clusters 8, 10; same-study NK/NKT annotations conflict | Obtain reference data with separate T, NK, NKT, Treg labels (e.g., MacParland GSE115469, Aizarani GSE124395, or newer HCC immune atlases); harmonize annotations; run multigene T/NK distinction panel | Resolution of clusters 4, 6, 8, 10, 11 (Ambiguous); external validation of clusters 0, 2, 5, 9 (Partially supported T) |
| GAP-LR-02 | **No external Treg comparator (Cluster 1 Not assessable)** | GSE149614 has no separate Treg label; local FOXP3/IL2RA/CTLA4/TIGIT signal exists | Identify/reference cohort with annotated Treg population; validate Treg panel (FOXP3, IL2RA, CTLA4, TIGIT) in independent data | Cluster 1 classification upgrade |
| GAP-LR-03 | **No external mast comparator (Cluster 3 Not assessable)** | GSE149614 has no mast label; local KIT/TPSAB1/CPA3/MS4A2 signal strong but only 131 cells | Identify/reference cohort with annotated mast cells; validate mast panel in independent data; consider cluster size limitation | Cluster 3 classification upgrade |
| GAP-LR-04 | **No external cholangiocyte/progenitor comparator (Cluster 16 Not assessable)** | GSE149614 has no cholangiocyte/progenitor label; local EPCAM/KRT7/19/8/SOX9 signal mostly adjacent-normal (89.5%) | Identify/reference cohort with annotated cholangiocyte/progenitor populations (e.g., healthy liver atlases); validate panel in independent data | Cluster 16 classification upgrade; progenitor identity claims |

### 2.3 Patient-Level Reproducibility Gaps

| Gap ID | Gap Title | Current State | Required Action | Blocker For |
|---|---|---|---|---|
| GAP-PR-01 | **Clusters 18, 19, 20: single-patient concentration (99.5%, 99.5%, 97.7%)** | Each cluster has only 1 HCC patient with ≥20 cells; zero cross-patient reproducibility | Recruit additional HCC cohorts/samples; assess whether these clusters represent patient-specific states, rare biology, or technical artifacts; document tissue context (all 100% tumor-section) | Cross-patient reproducibility claims; Supported status for hepatocyte-like clusters |
| GAP-PR-02 | **Cluster 17: P7 67.5% concentration (>60% flag)** | 6 HCC patients with ≥20 cells but one dominates; fails cross-patient Supported criterion | Additional patients to dilute concentration or confirm patient-specific biology; assess if P7-specific factors drive cluster | Supported status for cluster 17 |
| GAP-PR-03 | **Cluster 15: threshold-sensitive at P2 59.9% (prespecified 60% flag)** | Immediately below 60% patient-concentration threshold; Supported status depends on threshold choice | Pre-specify threshold justification biologically; or obtain additional patients to shift concentration clearly above/below; document as threshold-sensitive | Stable Supported classification for cluster 15 |
| GAP-PR-04 | **Patient vs. specimen/library confusion** | 58 `patient_tumorsection`/library groups from 14 HCC patients; `patient_id` is library-level, not patient-level | Explicitly distinguish patient, specimen/library, and cell counts in all analyses; use `patientno` for patient-level denominators | Accurate patient recurrence and concentration metrics |

### 2.4 Orthogonal Validation Gaps

| Gap ID | Gap Title | Current State | Required Action | Blocker For |
|---|---|---|---|---|
| GAP-OV-01 | **No CNV/malignancy validation for hepatocyte-like clusters** | Tumor-section origin + hepatocyte markers ≠ malignancy; no inferCNV, copyKAT, or similar analysis; clusters 17–20 all >99% tumor-section | Perform CNV analysis on full reconstruction; validate malignant calls against patient-matched adjacent-normal; exclude single-patient clusters from malignant inference without orthogonal support | Malignant identity claims; therapeutic target inference |
| GAP-OV-02 | **No protein-level validation (CITE-seq/IHC/spatial)** | RNA markers only; no matched protein, flow cytometry, IHC, or spatial transcriptomics for any cluster | Obtain CITE-seq (e.g., from newer HCC studies), multiplex IHC, or spatial transcriptomics for key markers (hepatocyte, immune, stromal); correlate RNA detection with protein expression | Protein expression claims; cell identity validation; therapeutic target validation |
| GAP-OV-03 | **No spatial/contextual validation** | Tissue context from `NormalvsTumor` only; no spatial architecture, neighborhood analysis, or tumor-microenvironment mapping | Spatial transcriptomics (Visium, Xenium, MERFISH) or imaging mass cytometry on HCC tissue sections; map clusters to spatial locations | Spatial biology claims; TME interaction inference |
| GAP-OV-04 | **No functional/clinical outcome association** | Zero accepted pairwise labels (Task 10D.88A); no clinical endpoint; supervised pairwise training NO-GO | Identify genuine harmonized clinical outcome source (survival, treatment response, pathology); link clusters to outcomes in independent cohorts | Clinical utility; therapeutic target-pair inference; model readiness |

### 2.5 Criteria & Thresholds Gaps

| Gap ID | Gap Title | Current State | Required Action | Blocker For |
|---|---|---|---|---|
| GAP-CT-01 | **Operational thresholds not biologically validated** | 20% detection, 1.2× panel prevalence, 20 pp co-detection, 70% patient direction, 60% concentration are screening rules; cluster 15 at 59.9% shows sensitivity | Independent biological justification for thresholds (e.g., ROC against orthogonal validation); or explicitly retain as operational with sensitivity analysis documented | Claims that thresholds represent biological boundaries |
| GAP-CT-02 | **Count provenance discrepancy unexplained** | `obs.n_counts` (19,852-gene sum) differs from full-gene reconstruction totals (33,694 genes) in 21,435 cells (max diff 2,139); CP10k uses full-gene row sums | Root-cause investigation: compare legacy raw artifact vs. reconstruction; document why `obs.n_counts` used 19,852 genes; decide which denominator is correct for future work | Reproducibility of normalized expression summaries; metadata reuse |

### 2.6 Panel & Provenance Gaps

| Gap ID | Gap Title | Current State | Required Action | Blocker For |
|---|---|---|---|---|
| GAP-PP-01 | **Historical panel audit incomplete** | Original Task 10D.70 code/panel manifest absent; v1 panel (Task 10D.73) records set reproduced from existing evidence; cannot prove historical calculations used identical 54 symbols | Complete historical code/panel audit if possible; or explicitly document provenance limitation for pre-Task 10D.73 results | Full reproducibility of Task 10D.70–10D.72 marker analyses |
| GAP-PP-02 | **Reference normalized expression unavailable** | GSE149614 normalized file not retrieved; cross-cohort concordance based on raw detection only | Retrieve GSE149614 normalized expression (if available) or compute from raw counts with matched normalization; harmonize CP10k/log1p across cohorts | Normalized cross-cohort comparison; expression magnitude validation |

### 2.7 Governance Gaps

| Gap ID | Gap Title | Current State | Required Action | Blocker For |
|---|---|---|---|---|
| GAP-GV-01 | **Qualified human scientific review pending** | No reviewer name, qualifications, date, comments, recommendations, or verifiable response in repository (Tasks 10D.75, 10D.76, 10D.86, 10D.103) | Recruit qualified reviewer(s) with expertise in: scRNA-seq methods, HCC/liver tumor pathology, immunology (T/NK/Treg), computational biology, patient/sample effects; obtain verifiable response per template | Formal biological validation decision change; endorsement of cluster interpretations |
| GAP-GV-02 | **Scientific-owner authorization for criteria/panel** | Criteria v1.1 and panel v1 defined but not formally signed off by scientific owner for this specific application | Scientific owner to: approve panel scope, authorize criteria thresholds, confirm resource adequacy, sign off on provenance | Formal screening execution; threshold changes; panel modifications |

---

## 3. Gap Dependency Graph

```mermaid
flowchart TD
    IR1[IR-01: Restore GSE149614 inputs] --> IR2[IR-02: Restore script/v4 result]
    IR1 --> IR3[IR-03: Participant overlap]
    IR2 --> LR1[LR-01: T/NK resolution]
    IR3 --> LR1
    LR1 --> LR2[LR-02: Treg comparator]
    LR1 --> LR3[LR-03: Mast comparator]
    LR1 --> LR4[LR-04: Cholangiocyte comparator]
    PR1[PR-01: Clusters 18-20 patients] --> PR2[PR-02: Cluster 17]
    PR1 --> PR3[PR-03: Cluster 15 threshold]
    PR4[PR-04: Patient vs specimen] --> PR1
    OV1[OV-01: CNV analysis] --> OV2[OV-02: Protein validation]
    OV1 --> OV3[OV-03: Spatial validation]
    OV2 --> OV4[OV-04: Clinical outcomes]
    CT1[CT-01: Threshold justification] --> CT2[CT-02: Count discrepancy]
    PP1[PP-01: Historical panel audit] --> PP2[PP-02: Reference normalized]
    GV1[GV-01: Human review] --> GV2[GV-02: Owner authorization]
    LR1 --> GV1
    PR1 --> GV1
    OV1 --> GV1
```

**Critical path for upgrading any cluster classification:**
`IR-01 → IR-02 → LR-01` (for T/NK clusters) OR `PR-01 → PR-04` (for hepatocyte clusters) → `OV-01` (for malignancy) → `GV-01` (human review endorsement)

---

## 4. Minimum Evidence Package for Upgrading Classifications

### 4.1 From Partially Supported → Supported (e.g., clusters 0, 2, 5, 9, 17)

| Requirement | Gap(s) | Notes |
|---|---|---|
| Independent reference with required comparator lineage | IR-01, IR-02, LR-01 (for T clusters) / LR-04 (for cluster 16) | Must have separate T/NK/Treg labels; not pooled |
| Cross-patient reproducibility (≥3 patients, ≥70% direction, ≤60% top patient) | PR-01, PR-02, PR-03, PR-04 | Clusters 17–20 need additional patients |
| No unresolved competing signals | LR-01 (T/NK adjudication) | Co-detection Δ ≥20 pp for clusters 8, 10 |
| Qualified human review endorsement | GV-01 | Review of evidence package for specific cluster |

### 4.2 From Ambiguous → Partially Supported/Supported (clusters 4, 6, 8, 10, 11)

| Requirement | Gap(s) | Notes |
|---|---|---|
| Reference with separate T/NK/NKT/Treg labels | IR-01, LR-01 | MacParland, Aizarani, or newer immune atlases |
| Co-detection Δ ≥20 pp adjudication | LR-01 | Clusters 8, 10 currently <20 pp |
| Resolution of same-study annotation conflicts | LR-01 | Clusters 8, 10, 11 have NK/NKT source annotations |

### 4.3 From Not Assessable → Assessable (clusters 1, 3, 16)

| Requirement | Gap(s) | Notes |
|---|---|---|
| Reference with matching lineage label | LR-02 (Treg), LR-03 (mast), LR-04 (cholangiocyte) | Healthy liver atlases or HCC studies with these annotations |
| Adequate cluster size (for cluster 3: 131 cells) | LR-03 | May need larger cohort for mast validation |

### 4.4 For Malignant Identity Claims (clusters 17–20)

| Requirement | Gap(s) | Notes |
|---|---|---|
| CNV analysis on full cohort | OV-01 | inferCNV, copyKAT, or similar on reconstruction |
| Patient-matched normal validation | OV-01, PR-01 | Adjacent-normal as control for same patient |
| Orthogonal protein/histology confirmation | OV-02 | CITE-seq, IHC, spatial for hepatocyte markers |

---

## 5. Resource and Timeline Reality Check

| Activity | Estimated Effort | Dependencies | Feasibility |
|---|---|---|---|
| Restore GSE149614 inputs + script + v4 result | 1–2 weeks | Access to `reference_inputs/task_10d_73_gse149614_v1/` source; hash verification | **High** — if source archive exists |
| Participant overlap reconciliation | 2–4 weeks | Access to protected metadata; study coordination | **Low–Medium** — external dependency |
| Download/harmonize MacParland (GSE115469) + Aizarani (GSE124395) | 1–2 weeks | Data access; compute for harmonization | **High** — public GEO |
| CNV analysis on 73,589 × 33,694 matrix | 1–2 weeks compute | Adequate RAM/compute; expertise | **Medium** — memory intensive |
| CITE-seq/IHC/spatial validation | Months | External data generation or collaboration | **Low** — outside current scope |
| Qualified human review recruitment | 4–8 weeks | Reviewer availability; COI disclosure | **Medium** — external dependency |
| Historical panel audit (Task 10D.70) | 1–2 weeks | Code archaeology; may be impossible | **Low** — code may be lost |

---

## 6. Recommended Next Steps (Priority Order)

1. **Immediate (this project):** Document all gaps explicitly (this report); preserve Task 10D.86/10D.103 decisions; do not claim GSE149614 was independently reproduced; do not mark human review complete.
2. **Short-term (if resources allow):** Restore GSE149614 inputs/script/results from documented source and verify hashes; download MacParland GSE115469 and Aizarani GSE124395 for T/NK/Treg/mast/cholangiocyte resolution; schedule qualified human review.
3. **Medium-term:** Perform CNV analysis on full reconstruction; harmonize independent references with separate T/NK labels; assess cluster 15 threshold sensitivity with additional patient data.
4. **Long-term:** Protein/spatial/clinical validation; prospective cohort studies for patient concentration resolution; therapeutic target validation.
5. **Decision gate:** **No change to PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING until** (a) GSE149614 comparison independently reproducible, (b) T/NK distinction resolved with separate-label reference, (c) patient concentration addressed for clusters 17–20, (d) qualified human review with verifiable response endorses specific interpretations.

---

## 7. Explicit Non-Goals (Per Restrictions)

| Non-Goal | Reason |
|---|---|
| Claim GSE149614 was independently reproduced | Reference inputs and analysis outputs absent from checkout; Task 10D.86 explicitly states not recomputed |
| Invent participant non-overlap between GSE156625 and GSE149614 | Different accessions ≠ non-overlap; Task 10D.74/76/86 state overlap unknown |
| Invent marker expression or cell identities | RNA detection ≠ protein, function, identity; all classifications are operational concordance only |
| Modify source matrices, metadata, cluster labels, existing decisions | Preservation required |
| Modify Task 10D.103 questionnaire or response template | Preservation required |
| Claim qualified human review completed | No reviewer response exists; HUMAN SCIENTIFIC REVIEW PENDING |
| Train models or generate synthetic labels | Prohibited |
| Commit or push changes | Prohibited |

---

## 8. Summary: What Would Change the Decision

| Decision Change | Minimum Evidence Required |
|---|---|
| **PARTIALLY BIOLOGICALLY SUPPORTED → BIOLOGICALLY VALIDATED** | All of: (1) GSE149614 comparison independently reproducible, (2) T/NK/Treg/mast/cholangiocyte resolved with separate-label references, (3) clusters 17–20 cross-patient reproducibility established, (4) CNV validation for hepatocyte clusters, (5) protein/spatial orthogonal validation for key populations, (6) qualified human review with verifiable endorsement of specific cluster interpretations |
| **HUMAN REVIEW PENDING → HUMAN REVIEW COMPLETED** | Actual qualified reviewer response per template: name, affiliation, qualifications, date, conflicts, itemized assessments with reasoning, overall recommendation, signature/confirmation |

**Current state:** 0 of the above satisfied. Classifications remain: 5 Supported (broad lineage only), 8 Partially supported, 5 Ambiguous, 3 Not assessable, 0 Unsupported.

---

## 9. Preservation Statement

This gap assessment is a read-only synthesis of existing evidence from Tasks 10D.70–10D.86 and 10D.103. No source data, matrices, metadata, cluster labels, marker panels, validation criteria, training labels, model artifacts, readiness decisions, or prior reports were modified. No model training, marker-expression calculation, reconstruction restart, external data download, commit, or push was performed. All worktree changes preserved.