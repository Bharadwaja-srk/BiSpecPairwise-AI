# Task 10D.114 — NSCLC Patient-Level Scientific Evidence Validation

**Analysis date:** 2026-12-07  
**Dataset:** NSCLC — GEO `GSE131907` (Kim et al., *Nature Communications* 2020, DOI `10.1038/s41467-020-16164-1`)  
**Scope:** Reproducible patient-level evidence analysis using existing local NSCLC artifacts. No new biological validation, no scientific adjudication, no qualified human review.  
**Authoritative biological classification (UNCHANGED):** **NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED**  
**Qualified human review status (UNCHANGED):** **HUMAN SCIENTIFIC REVIEW PENDING**

---

## 1. Executive summary

This task resolved the two patient-level provenance uncertainties that could be resolved from source evidence, and quantified the remaining ones.

**Resolved:**

1. **58-sample / 44-patient mapping is verified.** All 58 `GSM3827114`–`GSM3827171` records were fetched from official NCBI GEO and parsed for `patient id`, tumor stage, and tissue-origin abbreviation. The result is **58 unique samples, 44 unique GEO patient IDs, 30 patients with one sample and 14 with two samples**, with **zero origin mismatches** against canonical `Sample_Origin` and **22/22 agreement** with the pre-existing crosswalk. A versioned 58-row crosswalk with per-sample evidence URLs was published.
2. **Patient concentration was recomputed on explicit denominators and reproduced exactly.** Every cluster cell count, sample count, patient count, patient-≥20-cell count, top patient, and top origin from Task 10D.90 was reproduced (maximum share difference 0.05 percentage points, from rounding).
3. **The earlier "9 clusters fail" wording was corrected.** **Nine** clusters exceed 60% single-patient share, but only **eight** also have fewer than three patients with ≥20 cells, which is the conjunctive flag used in Task 10D.90. Cluster 23 (82.3% P1006) has exactly three patients with ≥20 cells, so it does **not** meet the strict flag; its status is threshold-sensitive and flips if either non-top eligible patient is removed.
4. **The marker-screening resource blocker is obsolete for bounded work.** A 27-marker detection/co-detection probe streamed the full-gene filtered UMI matrix in 5,000-row blocks: **~25 s, ~117 MiB peak Python allocation**, no memory failure. All 27 markers are detectable; all 29 clusters have at least one marker above 20% detection.
5. **C1–C8 status was re-scored.** Only the crosswalk prerequisite (GAP-PV-01) and the resource-preflight prerequisite (GAP-ES-01) are genuinely closed. **C1–C4, C7, and C8 remain blocked** by the absence of an approved marker panel, expected-direction specification, independent reference, and human adjudication. C5/C6 remain descriptive only.

**Nothing in this analysis changes a cluster label, biological classification, or the authoritative decision.** The marker probe is explicitly **not** the defective 52/123 panel and **not** formal C1–C3 screening.

---

## 2. Scope, inputs, and governance

### 2.1 Inputs inspected

| Artifact | Role in this task |
|---|---|
| `data/processed/nsclc.h5ad` | canonical `obs` only: 208,505 cells, 58 `Sample`, 7 `Sample_Origin`, 29 `leiden` clusters, author labels. `X` was never loaded. |
| `data/processed/nsclc.stage_filtered.h5ad` | 208,505 × 27,578 CSR `int32` UMI counts; streamed for marker detection only |
| `data/processed/nsclc_raw.h5ad` | shape and cell-count provenance cross-check (208,506 cells) |
| `data/raw/GSE131907_Lung_Cancer_cell_annotation.txt.gz` | per-sample raw counts (208,506 rows) |
| `data/processed/nsclc_v2/specimen_patient_crosswalk.csv` | 22-row pre-existing crosswalk, used only as a consistency check |
| `data/processed/experiments/clustering_v1/nsclc_clusters_v1.csv.gz` | cluster sidecar; verified identical to canonical (208,505/208,505) |
| `docs/task_10d_90_nsclc_evidence_inventory.md` | reported 58/44 map and Table 5 values used for reproduction tests |
| `docs/task_10d_91_nsclc_evidence_reconciliation.md` (workspace) | reconciliation qualifications |
| `docs/task_10d_92_nsclc_human_review_addendum_v1.md`, `task_10d_92_nsclc_human_review_questionnaire_v2.md` | review boundaries |
| `docs/task_10d_93_nsclc_human_review_package_final_audit.md` (workspace) | package audit |
| `docs/task_10d_98_nsclc_remaining_evidence_gap_assessment.md` | current gap register |
| `docs/task_10d_107_nsclc_scientific_evidence_reassessment.md` + claim matrix | current claim status |

### 2.2 Governance boundaries

- No cluster labels, matrices, metadata, or existing classifications were modified.
- The canonical AnnData `obs` was **not** edited to add `patient_id`; the verified crosswalk is a sidecar artifact.
- No malignancy, clinical validity, therapeutic relevance, or cell-identity claim is made.
- Same-study author annotations are used only as descriptive context; they are not independent validation.
- No literature search beyond official GEO sample metadata for provenance verification.

---

## 3. Source provenance: independent GEO verification of the 58/44 mapping

### 3.1 Method

The 58 brief SOFT records for `GSM3827114`–`GSM3827171` were fetched individually from:

`https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=<GSM>&targ=self&form=text&view=brief`

The raw response for every GSM is retained under `data/processed/experiments/NSCLC_task_10d_114/geo_raw/` (58 files). Parsed fields:

- `!Sample_title` → local sample alias
- `!Sample_characteristics_ch1 = patient id:` → `patient_id`
- `!Sample_characteristics_ch1 = tumor stage:` → stage
- `!Sample_characteristics_ch1 = tissue origin abbrevation:` → origin

No patient ID was inferred from sample-name suffixes. Suffixes are demonstrably non-unique across origins (`06` = `P0006` lung, `P1006` EBUS/effusion, `P3006` brain).

### 3.2 Results

| Check | Result |
|---|---:|
| GSM records retrieved | 58 |
| Distinct sample aliases | 58 |
| Distinct GEO `patient id` values | **44** |
| Patients with 1 sample | 30 |
| Patients with 2 samples | 14 |
| Patients with >2 samples | 0 |
| Origin mismatches vs canonical `Sample_Origin` | **0 / 58** |
| Blank parsed fields | 0 |
| Agreement with 22-row pre-existing crosswalk | **22 / 22** patient IDs identical |
| Canonical cells represented | 208,505 |
| Raw annotation cells represented | 208,506 |

Sample composition by origin: nLung 11, tLung 11, nLN 10, mBrain 10, mLN 7, PE 5, tL/B 4.  
Stage composition: I 24, II 4, III 6, IV 24.

Patient-level origin structure (44 patients):

| Sample set | Patients |
|---|---:|
| nLung + tLung | 10 |
| nLN only | 10 |
| mBrain only | 10 |
| mLN only | 4 |
| mLN + PE | 3 |
| tL/B only | 3 |
| nLung only | 1 |
| tLung only | 1 |
| PE + tL/B | 1 |
| PE only | 1 |

These 58 sample records and 44 patient labels therefore match the Task 10D.90 GEO-derived table exactly. This is **provenance verification, not biological validation**: it establishes who contributed which specimen, not what any cluster is.

---

## 4. Verified patient crosswalk (deliverable)

**Published:** `docs/task_10d_114_nsclc_patient_crosswalk.csv` (58 rows × 13 columns).  
**Working copy:** `data/processed/experiments/NSCLC_task_10d_114/nsclc_patient_crosswalk.csv`.  
**SHA-256 (this retrieval):** `c2e203019817be054be39d688656dcb13639ee5c199a4bbc14c1b91d5830902c`  
(The hash changes if the GEO retrieval timestamp column is regenerated; content fields are stable.)

Columns: `sample_id`, `geo_accession`, `patient_id`, `tissue_origin`, `tumor_stage`, `canonical_cells`, `raw_annotation_cells`, `local_sample_origin`, `existing_v2_crosswalk`, `existing_v2_patient_id`, `patient_id_source`, `evidence_url`, `retrieved_utc`.

Publication gate (`crosswalk_validation.json`, all passed):

| Gate | Requirement | Result |
|---|---|---|
| Row count | 58 | 58 |
| Unique GSM / sample | 58 / 58 | 58 / 58 |
| Canonical sample set equality | exact | pass |
| Unique patient IDs | 44 | 44 |
| Patient ID pattern | `P####` | pass |
| Origin match | 0 mismatches | 0 |
| Existing crosswalk agreement | 22/22 | pass |
| Canonical cell total | 208,505 | 208,505 |
| Raw annotation total | 208,506 | 208,506 |
| >2 samples per patient | 0 | 0 |

This closes **GAP-PV-01** (persisted, independently verified 58-row crosswalk). It does **not** add `patient_id` to the canonical AnnData, which would be a source-metadata modification and is outside this task.

---

## 5. Cluster composition at sample and patient level

Denominators are explicit: every share below is **cells of that patient/sample in the cluster ÷ all cells in the cluster**. These are descriptive composition statistics, not biological identities.

| Cluster | Cells | Samples | Patients | Patients ≥20 cells | Top patient (cells; % of cluster) | Top sample | Top origin (% of cluster) | Strict patient flag | C5 origin flag | Author label (same-study; %) |
|---:|---:|---:|---:|---:|---|---|---|---|---|---|
| 0 | 38,577 | 57 | 43 | 41 | P1013 (3,196; 8.3%) | EFFUSION_13 | nLN (39.0%) | no | no | T lymphocytes (99.6%) |
| 1 | 23,162 | 56 | 42 | 37 | P1013 (2,749; 11.9%) | EBUS_10 | nLN (40.6%) | no | no | B lymphocytes (99.5%) |
| 2 | 19,126 | 58 | 44 | 42 | P0031 (1,734; 9.1%) | LUNG_T31 | tLung (31.8%) | no | no | T lymphocytes (92.6%) |
| 3 | 17,048 | 58 | 44 | 40 | P1012 (2,211; 13.0%) | EBUS_12 | tLung (28.9%) | no | no | Myeloid cells (99.7%) |
| 4 | 14,755 | 58 | 44 | 30 | P0034 (1,832; 12.4%) | LUNG_N34 | nLung (66.8%) | no | no | NK cells (67.6%) |
| 5 | 13,733 | 35 | 24 | 15 | P0020 (3,327; 24.2%) | LUNG_N20 | **nLung (86.1%)** | no | **YES** | Myeloid cells (99.8%) |
| 6 | 10,216 | 58 | 44 | 40 | P1012 (1,344; 13.2%) | EFFUSION_12 | nLung (36.5%) | no | no | Myeloid cells (99.1%) |
| 7 | 7,142 | 53 | 40 | 19 | P3013 (1,504; 21.1%) | NS_13 | nLN (62.0%) | no | no | T lymphocytes (98.8%) |
| 8 | 6,577 | 35 | 30 | 13 | P3004 (1,226; 18.6%) | NS_04 | tLung (39.5%) | no | no | Epithelial cells (99.3%) |
| 9 | 6,402 | 56 | 42 | 38 | P0020 (559; 8.7%) | LUNG_T20 | tLung (38.1%) | no | no | T lymphocytes (99.7%) |
| 10 | 5,393 | 29 | 19 | 14 | P0030 (1,037; 19.2%) | LUNG_T30 | nLung (55.6%) | no | no | Epithelial cells (99.8%) |
| **11** | 5,193 | 6 | 6 | 1 | **P3007 (5,187; 99.9%)** | NS_07 | **mBrain (99.9%)** | **YES** | **YES** | Epithelial cells (98.0%) |
| **12** | 4,623 | 7 | 7 | 1 | **P1028 (4,617; 99.9%)** | EBUS_28 | **tL/B (99.9%)** | **YES** | **YES** | Epithelial cells (100.0%) |
| 13 | 4,133 | 56 | 42 | 20 | P0031 (1,353; 32.7%) | LUNG_N31 | tLung (41.7%) | no | no | Fibroblasts (95.5%) |
| 14 | 3,826 | 58 | 44 | 29 | P0031 (428; 11.2%) | LUNG_T31 | tLung (39.9%) | no | no | B lymphocytes (96.1%) |
| 15 | 3,652 | 45 | 35 | 9 | P1064 (1,638; 44.9%) | EFFUSION_64 | **PE (87.8%)** | no | **YES** | T lymphocytes (99.5%) |
| 16 | 3,614 | 52 | 40 | 17 | P0019 (616; 17.0%) | LUNG_T30 | tLung (50.8%) | no | no | MAST cells (93.8%) |
| **17** | 2,832 | 6 | 6 | 1 | **P3012 (2,822; 99.7%)** | NS_12 | **mBrain (99.9%)** | **YES** | **YES** | Epithelial cells (99.5%) |
| **18** | 2,718 | 3 | 3 | 1 | **P3003 (2,714; 99.9%)** | NS_03 | **mBrain (99.9%)** | **YES** | **YES** | Epithelial cells (100.0%) |
| **19** | 2,433 | 9 | 8 | 1 | **P0034 (2,415; 99.3%)** | LUNG_T34 | **tLung (99.7%)** | **YES** | **YES** | Epithelial cells (99.9%) |
| 20 | 2,265 | 49 | 39 | 16 | P0019 (567; 25.0%) | LUNG_N19 | nLung (58.9%) | no | no | Endothelial cells (87.4%) |
| **21** | 2,206 | 1 | 1 | 1 | **P3017 (2,206; 100.0%)** | NS_17 | **mBrain (100.0%)** | **YES** | **YES** | Epithelial cells (50.5%) |
| 22 | 1,962 | 56 | 43 | 23 | P1013 (526; 26.8%) | EBUS_13 | mLN (41.2%) | no | no | T lymphocytes (47.7%) |
| **23** | 1,686 | 30 | 28 | **3** | **P1006 (1,388; 82.3%)** | EBUS_06 | **tL/B (80.7%)** | **no** | **YES** | Epithelial cells (93.4%) |
| **24** | 1,368 | 3 | 3 | 1 | **P3013 (1,365; 99.8%)** | NS_13 | **mBrain (99.8%)** | **YES** | **YES** | Epithelial cells (99.3%) |
| **25** | 1,290 | 1 | 1 | 1 | **P1051 (1,290; 100.0%)** | EBUS_51 | **mLN (100.0%)** | **YES** | **YES** | Epithelial cells (99.8%) |
| 26 | 960 | 29 | 22 | 11 | P0018 (171; 17.8%) | LUNG_N18 | nLung (71.2%) | no | no | Epithelial cells (97.8%) |
| 27 | 890 | 49 | 35 | 16 | P1011 (137; 15.4%) | EFFUSION_11 | PE (33.1%) | no | no | Undetermined (60.2%) |
| **28** | 723 | 8 | 8 | 6 | P3016 (395; 54.6%) | NS_16 | **mBrain (100.0%)** | no | **YES** | Oligodendrocytes (99.0%) |

**Reproduction check:** all 29 cell totals, sample counts, patient counts, ≥20-cell counts, and top-patient identities match Task 10D.90; maximum absolute difference in any top-patient or top-origin share was 0.05 percentage points (`consistency_vs_10d90.csv`).

**Author-label caveat:** the final column reproduces canonical `Cell_type` as descriptive same-study context. It is not marker evidence and is not independent validation. Re-aggregation differs from Task 10D.107 (which combined T/NK); no conclusion depends on it.

---

## 6. Patient-concentration reassessment with explicit denominators

### 6.1 Definitions used

- `top_patient_share = top-patient cells in cluster / all cluster cells`
- `patients_ge20 = number of patients with ≥20 cells in the cluster` (cluster membership, **not** panel-expressing cells)
- **Strict descriptive flag** = `top_patient_share > 0.60 AND patients_ge20 < 3` (the Task 10D.90 definition)
- **Loose concentration** = `top_patient_share > 0.60` alone
- `effective_patients = 1 / Σ p_i²` (inverse Herfindahl index; descriptive)

### 6.2 Findings

| Set | Clusters |
|---|---|
| Loose >60% single patient (9) | 11, 12, 17, 18, 19, 21, 23, 24, 25 |
| Strict flag (8) | 11, 12, 17, 18, 19, 21, 24, 25 |
| C5 origin >80% (12) | 5, 11, 12, 15, 17, 18, 19, 21, 23, 24, 25, 28 |

**Correction to prior wording:** Task 10D.107 stated "9 clusters with >60% single-patient dominance and <3 patients with ≥20 cells" but listed cluster 23, which has **3** patients with ≥20 cells. The data support **9 loose-concentration clusters** and **8 strict flags**. Cluster 23 is a genuine concentration case (82.3% one patient) but sits exactly on the eligibility boundary, so its strict flag is threshold-dependent.

**Effective patient diversity (strict-flag clusters):** 1.00–1.45 (clusters 11, 12, 18, 21, 24, 25 ≈ 1.0; 17 = 1.01; 19 = 1.01; 23 = 1.45). For comparison, dispersed clusters 0, 2, and 9 have effective patient counts of 25.2, 24.4, and 26.4.

**Interpretation guardrail:** single-patient concentration is compatible with metastatic-site biology, dissociation/batch effects, rare states, or doublet/ambient effects. This analysis distinguishes none of these and does not label any cluster an artifact.

---

## 7. Sensitivity: does the descriptive picture change when patients are excluded?

### 7.1 Leave-one-patient-out (LOPO)

Every patient was removed in turn and the cluster recomputed (`patient_sensitivity_lopo.csv`, 787 rows).

| Cluster | Baseline flag | Top share | Patients tested | Exclusions that flip the strict flag | After removing top patient: remaining cells (% of cluster) | Remaining top share |
|---:|---|---:|---:|---:|---:|---:|
| 11 | YES | 99.9% | 6 | 1 (P3007) | 6 (0.12%) | 33.3% |
| 12 | YES | 99.9% | 7 | 1 (P1028) | 6 (0.13%) | 16.7% |
| 17 | YES | 99.7% | 6 | 1 (P3012) | 10 (0.35%) | 50.0% |
| 18 | YES | 99.9% | 3 | 0 | 4 (0.15%) | 75.0% |
| 19 | YES | 99.3% | 8 | 1 (P0034) | 18 (0.74%) | 44.4% |
| 21 | YES | 100% | 1 | 0 (cluster becomes empty) | 0 | — |
| 24 | YES | 99.8% | 3 | 0 | 3 (0.22%) | 66.7% |
| 25 | YES | 100% | 1 | 0 (cluster becomes empty) | 0 | — |
| 23 | no | 82.3% | 28 | **2 (P1049, P3016)** | 1,523 (90.3%) | 91.1% |

Key points:

- For clusters 11, 12, 17, and 19, removing the single dominant patient flips the strict flag only because the cluster loses 99.3–99.9% of its cells; the residual 6–18 cells are not a meaningful cross-patient signal.
- Clusters 18 and 24 remain concentrated even after removing the top patient (75% and 67% among the remaining 3–4 cells).
- Clusters 21 and 25 vanish entirely: they are single-sample, single-patient clusters, so no cross-patient summary exists.
- Cluster 23 is the only cluster whose flag can flip without removing the dominant patient: excluding either **P1049** or **P3016** drops `patients_ge20` from 3 to 2 while the top share remains >86%. This is a criteria-threshold artifact, not a biological change.

### 7.2 Origin exclusion

Removing an entire tissue compartment (`origin_exclusion_sensitivity.csv`):

| Excluded origin | Strict-flag clusters losing >50% cells | Clusters left with <200 cells | Clusters left with 0 cells | Flags persisting |
|---|---:|---:|---:|---:|
| nLung | 0 | 0 | 0 | 8/8 |
| nLN | 0 | 0 | 0 | 8/8 |
| PE | 0 | 0 | 0 | 8/8 |
| mBrain | 5 | 4 | 1 (cluster 21) | 5/8 |
| mLN | 1 | 0 | 1 (cluster 25) | 7/8 |
| tL/B | 1 | 1 | 0 | 7/8 |
| tLung | 1 | 1 | 0 | 7/8 |

The strict concentration finding is therefore **tissue-compartment-dependent** for the brain-metastasis clusters (11, 17, 21, 24 and, at the boundary, 18), as expected from their composition. This does not adjudicate whether that concentration is metastatic biology or a technical/protocol effect.

### 7.3 Do conclusions change?

- **Descriptive concentration conclusions:** they are driven by single patients and single origins; they are not robust to removal of one dominant patient, but they are not thereby false. The correct statement is "cluster composition is dominated by one patient/origin", which remains true of the observed data.
- **Biological classifications:** unchanged. All 29 clusters remain `Not assessable` under C1–C8. No cluster gains or loses support from a composition sensitivity analysis.
- **Decision:** unchanged. Patient concentration alone cannot establish or refute identity, malignancy, or artifact.

---

## 8. Marker-expression feasibility without the defective panel

### 8.1 Design

The 52-declared/123-token panel v1 was **not used and is not approved**. Instead, a task-defined probe of 27 individual standard lineage markers was streamed from `nsclc.stage_filtered.h5ad`:

- epithelial: EPCAM, KRT8, KRT18, KRT19
- T: CD3D, CD3E, CD2, TRAC, CD4, IL7R, CD8A
- NK/cytotoxic: NKG7, GNLY
- B/plasma: MS4A1, CD79A, MZB1, JCHAIN
- myeloid: LYZ, CD68, C1QA
- stromal/endothelial: COL1A1, DCN, PECAM1, VWF
- mast: TPSAB1, HDC
- proliferation: MKI67

Method: 5,000-row CSR blocks; detection = ≥1 UMI; same-cell co-detection for 15 pre-specified pairs. Alignment was asserted first: barcodes, `Sample`, and `total_counts` are identical to canonical obs (208,505/208,505).

This is **descriptive feasibility evidence**, not C1–C3 screening, not a curated panel, and not a basis for assigning identities.

### 8.2 Performance and integrity

| Metric | Result |
|---|---|
| Runtime (full run) | 43.4 s (24.5 s in an earlier run) |
| Blocks | 42 × 5,000 rows |
| Peak Python allocation | 116.8 MiB |
| Cells processed | 208,505 |
| Rows × markers output | 29 × 27 = 783 |
| Canonical alignment | barcodes/samples/counts identical |
| Markers detected at least once | 27 / 27 |
| Clusters with ≥1 marker at ≥20% detection | 29 / 29 |
| Clusters with ≥2 markers at ≥20% detection | 28 / 29 |

The previous RAM blocker (0.82 GiB available vs 1 GiB floor for whole-matrix writes) does **not** apply to this row-streaming design.

### 8.3 Descriptive detection highlights

Overall detection fraction (cells with ≥1 UMI / 208,505): TRAC 40.0%, CD3D 36.9%, CD3E 33.1%, CD2 32.2%, LYZ 28.8%, C1QA 27.1%, IL7R 26.9%, NKG7 25.8%, CD68 24.7%, KRT18 21.1%, EPCAM 16.5%, COL1A1 8.4%, TPSAB1 2.8%, HDC 0.85%, VWF 1.25%.

Top three detected markers per cluster (fraction of cluster cells; descriptive only):

| Cluster | Top-3 detected markers |
|---:|---|
| 0 | TRAC 0.915; CD3D 0.862; CD3E 0.794 |
| 1 | CD79A 0.938; MS4A1 0.822; JCHAIN 0.327 |
| 2 | NKG7 0.866; TRAC 0.782; CD3D 0.749 |
| 3 | CD68 0.898; LYZ 0.860; C1QA 0.844 |
| 4 | NKG7 0.999; GNLY 0.865; CD2 0.449 |
| 5 | LYZ 0.996; C1QA 0.990; CD68 0.989 |
| 6 | LYZ 0.947; CD68 0.710; C1QA 0.474 |
| 7 | TRAC 0.835; CD3D 0.780; CD3E 0.675 |
| 8 | KRT18 0.924; KRT8 0.921; KRT19 0.920 |
| 9 | TRAC 0.966; CD3D 0.935; CD2 0.845 |
| 10 | KRT18 0.816; KRT19 0.783; KRT8 0.751 |
| 11 | KRT18 0.925; KRT8 0.868; KRT19 0.847 |
| 12 | KRT19 0.974; KRT8 0.944; KRT18 0.942 |
| 13 | DCN 0.941; COL1A1 0.836; C1QA 0.236 |
| 14 | MZB1 0.956; JCHAIN 0.853; CD79A 0.822 |
| 15 | TRAC 0.907; CD3D 0.870; CD3E 0.816 |
| 16 | TPSAB1 1.000; HDC 0.432; CD68 0.289 |
| 17 | KRT18 0.947; KRT19 0.907; EPCAM 0.855 |
| 18 | KRT19 0.997; KRT18 0.985; KRT8 0.970 |
| 19 | KRT18 0.954; KRT19 0.932; KRT8 0.924 |
| 20 | PECAM1 0.812; VWF 0.685; C1QA 0.267 |
| 21 | KRT19 0.669; KRT8 0.668; KRT18 0.665 |
| 22 | TRAC 0.659; MKI67 0.613; CD3D 0.508 |
| 23 | KRT18 0.838; KRT19 0.831; KRT8 0.816 |
| 24 | KRT19 0.775; KRT8 0.741; KRT18 0.721 |
| 25 | KRT18 0.990; KRT8 0.960; KRT19 0.950 |
| 26 | KRT8 0.863; KRT19 0.769; KRT18 0.760 |
| 27 | JCHAIN 0.981; MZB1 0.818; CD68 0.745 |
| 28 | C1QA 0.212; KRT18 0.108; EPCAM 0.105 |

These patterns are plausible for broad lineage mixtures, but they do **not** establish cell identity: detection is shallow (1 UMI), ambient RNA and dissociation effects are uncontrolled, the marker set is not an approved panel, and no threshold or expected-direction specification exists.

### 8.4 Same-cell co-detection and patient recurrence feasibility

- All 15 pre-specified pairs are detectable in same cells. Maximum pair co-detection fractions range from 0.043 (cluster 28) to 0.985 (cluster 5), and most clusters exceed 0.60 for at least one canonical pair (`marker_pair_codetection_by_cluster.csv`).
- Patient-level recurrence can also be computed: e.g., CD3D ≥20 detected cells in 40/44 patients for cluster 0, 40 for cluster 2, 38 for cluster 9; EPCAM ≥20 detected cells in 13 patients for cluster 8 and 14 for cluster 10; MS4A1 in 35 patients for cluster 1; COL1A1 in 20 patients for cluster 13 (`marker_patient_recurrence_feasibility.csv`).
- This demonstrates that the **mechanics** of C3/C4 are feasible once an approved panel and expected direction exist. It does not satisfy C3 or C4, which are defined on the approved panel, not on isolated markers.

---

## 9. C1–C8 gap closure assessment

| Criterion | Prior status | What Task 10D.114 establishes | Status after | Remaining requirement |
|---|---|---|---|---|
| **C1** per-gene detection | NOT ASSESSED; no approved panel | Detection fractions are technically computable for any gene (783 cluster×marker values produced) | **Still NOT ASSESSED** (technical prerequisite demonstrated) | Approved, versioned panel; scientific-owner authorization |
| **C2** panel prevalence | NOT ASSESSED | Comparison-cluster mean ratios are computable | **Still NOT ASSESSED** | Approved panel + defined comparison cluster + authorization |
| **C3** co-detection | NOT ASSESSED | Same-cell pair co-detection works; patient-level counts work | **Still NOT ASSESSED** | Approved panel, ≥70%-patient rule, expected direction |
| **C4** patient recurrence | NOT ASSESSED; crosswalk incomplete | **58/44 crosswalk closed and verified**; patient-level detection counts computable | **Prerequisite CLOSED; C4 still NOT ASSESSED** | Panel-expressing cell counts, expected direction, threshold application |
| **C5** origin concentration | 12 flags, unadjudicated | Flags recomputed exactly with explicit denominators; sensitivity quantified | **Descriptive part complete; adjudication OPEN** | Qualified expert decision on expected-origin exceptions and protocol effects |
| **C6** tumour/non-tumour context | Descriptive only | Origin composition reported separately for all 29 clusters and 44 patients | **CLOSED as descriptive reporting** (no inference) | None for descriptive use; malignancy inference still prohibited |
| **C7** independent reference | 0 references; UNASSESSABLE | Confirmed no local independent reference; no comparison performed | **Still BLOCKED** | Download/harmonize independent cohort, exclude GSE131907, approved panel |
| **C8** final classification | All 29 Not assessable | Confirmed C1–C4/C7 gaps; no classification change | **Still BLOCKED** | C1–C4 + C5 + C7 + qualified human review |

**Gap-register changes:**

- **Closed:** `GAP-PV-01` (persisted, independently verified crosswalk); `GAP-ES-01` (bounded streaming resource preflight).
- **Partially advanced:** `GAP-ES-02` (matrix choice technically validated, authorization still required); `GAP-IA-02` (patient-concentration sensitivity quantified, biology-vs-artifact adjudication still human).
- **Unchanged/blocked:** `GAP-PG-01`–`05`, `GAP-ES-03`–`04`, `GAP-PV-02`–`03`, `GAP-IV-01`–`03`, `GAP-IA-01`, `GAP-OE-01`–`03`, `GAP-GV-01`–`02`.

**No cluster is upgraded.** The maximum defensible statement remains: computational partition with descriptive patient/sample composition and descriptive marker detection; no validated cell identities.

---

## 10. Uncertainties resolved and remaining

### 10.1 Resolved

| Uncertainty | Resolution |
|---|---|
| Are there really 58 samples and 44 patients? | Yes — verified from 58 official GEO records; 30 one-sample + 14 two-sample patients |
| Is the 22-row crosswalk consistent with the full map? | Yes — 22/22 patient IDs identical |
| Do sample-name suffixes identify patients? | No — suffix reuse across origins documented; patient IDs come from GEO fields only |
| Was the reported per-cluster patient concentration reproducible? | Yes — all counts reproduced; shares within 0.05 pp |
| Do "9 concentration clusters" all meet the <3-patient clause? | No — 8 do; cluster 23 has exactly 3 patients with ≥20 cells |
| Is marker detection memory-infeasible on this machine? | No — 5,000-row streaming uses ~117 MiB and ~25–43 s |
| Can marker detection and co-detection be computed for all clusters? | Yes, technically, for the 27-marker probe; C1–C3 still require an approved panel |

### 10.2 Remaining / blocked

| Uncertainty | Status | Why it cannot be resolved here |
|---|---|---|
| Which panel is scientifically valid | **Blocked** | Requires scientific-owner + qualified reviewer curation/approval |
| Formal C4 direction and thresholds | **Blocked** | Needs approved panel and pre-specified expected direction |
| Whether concentration reflects metastasis vs protocol/batch artifact | **Blocked** | Requires expert adjudication, protocol modelling, possibly orthogonal data |
| Malignant identity | **Blocked** | Requires CNV/genotype or pathology; RNA markers alone are prohibited |
| Independent reference concordance (C7) | **Blocked** | Zero independent datasets staged locally |
| Any change to the authoritative decision | **Blocked** | Requires C1–C4, C7, and qualified human review |

---

## 11. Reproducibility and verification

### 11.1 Reproducible pipeline

Location: `scripts/task_10d_114/` (README, 7 analysis steps, runner, verifier, tests).

```powershell
python scripts/task_10d_114/run_all.py
python scripts/task_10d_114/verify_outputs.py
python -m pytest scripts/task_10d_114/test_pipeline_outputs.py -q
```

Latest full run (2026-12-07): all 7 steps returned 0 in 3 min 10 s total; environment Python 3.14.4, numpy 2.5.1, pandas 3.0.5, h5py 3.16.0, scipy 1.18.1, anndata 0.13.4, scanpy 1.11.5 (`run_manifest.json`).

### 11.2 Verification results

- `verify_outputs.py`: **all_checks_pass = true**; 24 required files present; 58 GEO raw records; crosswalk and cluster invariants hold; `MANIFEST.json` records SHA-256 for every output.
- `pytest scripts/task_10d_114/test_pipeline_outputs.py -q`: **11 passed**.
- Crosswalk publication gate: all hard checks passed (`crosswalk_validation.json`).
- Canonical cluster sidecar: 208,505/208,505 labels identical to `leiden` (no label change).
- `git diff --check`: exit 0, no whitespace errors. Because this task's files are new/untracked, `git diff --check` does not inspect their content; direct file reads and hashes were used instead.
- UTF-8: all deliverables and outputs were read back successfully with no replacement characters.

### 11.3 Output inventory

`data/processed/experiments/NSCLC_task_10d_114/`:

- `geo_raw/GSM*.txt` (58), `geo_gsm_metadata.csv`
- `nsclc_patient_crosswalk.csv`, `crosswalk_validation.json`
- `cluster_patient_counts.csv`, `cluster_sample_counts.csv`, `cluster_origin_counts.csv`, `cluster_author_label_counts.csv`
- `cluster_patient_summary.csv`, `consistency_vs_10d90.csv`, `cluster_composition_summary.json`
- `patient_sensitivity_lopo.csv`, `patient_sensitivity_summary.csv`, `patient_sensitivity_summary.json`
- `origin_exclusion_sensitivity.csv`, `origin_exclusion_summary.csv`
- `marker_detection_by_cluster.csv`, `marker_detection_overall.csv`, `marker_pair_codetection_by_cluster.csv`, `marker_patient_detection_counts.csv`
- `marker_cluster_top5.csv`, `marker_group_presence_by_cluster.csv`, `marker_patient_recurrence_feasibility.csv`
- `marker_feasibility_summary.json`, `marker_summary_stats.json`
- `run_manifest.json`, `MANIFEST.json`, `logs/`

Published deliverables: `docs/task_10d_114_nsclc_patient_crosswalk.csv`, this report.

---

## 12. Governance confirmation

- ✅ No fabricated patient identities or mappings — every patient ID comes from official GEO sample characteristics
- ✅ No invented sample-to-patient links; suffix inference explicitly rejected
- ✅ Same-study agreement not treated as independent validation
- ✅ No malignancy, clinical validity, or therapeutic relevance claimed
- ✅ No cluster labels or biological classifications changed
- ✅ No negative evidence fabricated — all values are computed from local data
- ✅ No exhaustive literature search; only official GEO provenance records
- ✅ No model training
- ✅ No source matrices, metadata, or clustering outputs modified
- ✅ No commits or pushes
- ✅ Authoritative decision unchanged: **NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED**
- ✅ Human review status unchanged: **HUMAN SCIENTIFIC REVIEW PENDING**
