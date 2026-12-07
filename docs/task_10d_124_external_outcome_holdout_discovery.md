# Task 10D.124 — External Outcome-Labelled Holdout Discovery

**Document date:** 2026-12-07  
**Project:** BiSpecPairwise AI (BSPAI)  
**Task type:** Read-only, metadata-only discovery and candidate inventory  
**Overall verdict:** **NO-GO — NO VERIFIED EXTERNAL HOLDOUT IDENTIFIED**  
**Training status:** **BLOCKED** (`scientific_endpoint_registry = NONE_APPROVED`; `0 / 30` accepted v2 labels; `0` verified pairwise comparisons; `models/` contains only `.gitkeep`)  
**Companion artifact:** [`task_10d_124_external_holdout_candidates.csv`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_124_external_holdout_candidates.csv)

> [!IMPORTANT]
> This document is a discovery audit only. It does **not** authorize training, create or infer labels, approve an endpoint, claim dataset independence, download or integrate data, modify a feature store, or train a model. No candidate below is approved for BSPAI evaluation. All external facts are taken from public NCBI GEO/PubMed metadata queried on 2026-12-07; no expression matrix, raw archive, or supplementary data file was downloaded.

---

## 1. Executive summary

### 1.1 Bottom line

**No identified public dataset satisfies all six criteria in §3 for a BSPAI external outcome-labelled holdout.** In particular, no dataset combines:

1. single-cell RNA-seq compatible with the current canonical 11-feature contract;
2. patient-level treatment outcomes with a usable outcome definition;
3. a treatment regimen that can be attributed to **one** canonical BSPAI target pair (rather than monotherapy, chemotherapy, radiotherapy, or an unmapped combination);
4. verified patient-level non-overlap with the four BSPAI development cohorts.

A true **pairwise** holdout — multiple target-pair regimens with patient outcomes in one external cohort — was not found at all.

### 1.2 Counts

| Classification | Count | Meaning |
|---|---:|---|
| **Potentially suitable** | **0** | Meets all six criteria with verified evidence |
| **Requires further investigation** | **6** | Single-cell cohorts with outcomes worth deeper review, but each fails at least one criterion today |
| **Unsuitable** | **16** | `10` reference-only cohorts (no treatment outcome) and `6` outcome cohorts incompatible with the current single-cell contract or design |
| **Total GEO series screened** | **22** | `6` NSCLC, `8` HNSCC, `8` HCC |
| **PDAC series screened** | **0** | PDAC has no feature store in the current project and is outside the validated feature-store scope |

### 1.3 The six candidates requiring further investigation

| Accession | Indication | Why it is the strongest available match | Why it is not usable today |
|---|---|---|---|
| **GSE235863** | HCC | scRNA-seq + scTCR; anti-PD-1 + lenvatinib; GEO-level response (`PR`/`R`/`PD`); maps conceptually to `PDCD1__VEGFA`, which **is** a complete 9-pair store row | Single-arm combination; lenvatinib is multi-kinase, so the VEGFA axis is an approximation; patient count and response criteria unverified; raw data deposited at GSA; overlap unverified |
| **GSE207422** | NSCLC | scRNA-seq; neoadjuvant PD-1 + chemotherapy; GEO-level `pathologic_response` (`MPR`/`NMPR`); clear labels | Combination therapy cannot be attributed to one target pair; small (15 patients); no canonical pair; overlap unverified |
| **GSE301741** | HNSCC | scRNA-seq + scTCR; neoadjuvant pembrolizumab; 16 patients; peer-reviewed 2026 publication | Pembrolizumab is monotherapy, so there is no pair; response labels are publication-only, not in GEO sample metadata; overlap unverified |
| **GSE179994** | NSCLC | Largest NSCLC single-cell ICI cohort identified (36 patients / 47 biopsies); PD-1 blockade + chemotherapy | No patient-level response field in GEO; labels are publication/design-level; combination therapy; overlap unverified |
| **GSE296954** | HNSCC | Bintrafusp alfa (anti-PD-L1/TGF-β bispecific) ± Tri-Ad5, the closest conceptual bispecific regimen found | T-cell-sorted libraries prevent tumor-cell feature computation; no indexed PMID; `CD274__TGFB1` is not in the 9-pair feature store; patient count and response labels unknown |
| **GSE349540** | HCC | scRNA-seq; atezolizumab + bevacizumab; responder/non-responder in sample titles; 5 R + 5 NR | Unpublished; very small; post-treatment only; `CD274__VEGFA` is **not** in the 9-pair feature store; no response definition |

---

## 2. Method and scope

### 2.1 Project sources reviewed first

| Source | What was checked | Result relevant to this task |
|---|---|---|
| [`task_10d_88a_pairwise_training_data_availability_audit.md`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_88a_pairwise_training_data_availability_audit.md) | Existing training-data availability | 0 genuine pairwise comparison records; 0 accepted labels; external cohort absent |
| [`task_10d_119_training_blocker_resolution_plan.md`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_119_training_blocker_resolution_plan.md) | G1–G10 blockers; external cohort is G8 | No external holdout staged; training remains blocked |
| [`task_10d_119_metadata_remediation.md`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_119_metadata_remediation.md) | Remediated label records | 30 records: 22 pending, 8 rejected, 0 accepted, 0 non-null labels, 0 endpoints, 0 patient IDs |
| [`task_10d_123_pairwise_endpoint_and_label_decision_package.md`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_123_pairwise_endpoint_and_label_decision_package.md) | Endpoint and prediction-unit decision context | `NONE_APPROVED`; patient-level clinical linkage absent |
| [`docs/dataset_inventory.md`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/dataset_inventory.md) | Four development datasets | NSCLC `GSE131907`, HCC `GSE156625`, HNSCC `GSE164690`, PDAC `GSE205013` |
| [`task_10d_40_dataset_evidence_register.md`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_40_dataset_evidence_register.md) | Source publications and accessions | Confirms development-cohort identity and provenance |
| [`task_10d_107_nsclc_remaining_validation_gaps.md`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_107_nsclc_remaining_validation_gaps.md) | NSCLC reference candidates | Lambrechts, Zilionis, Leader, Bischoff, Travaglini, LuCA/HLCA; outcome gap `GAP-OE-03` |
| [`task_10d_108_hcc_remaining_validation_gaps.md`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_108_hcc_remaining_validation_gaps.md) | HCC reference candidates and GSE149614 limits | No outcome-labelled external HCC cohort identified in prior work |
| [`task_10d_109_hnscc_remaining_validation_gaps.md`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_109_hnscc_remaining_validation_gaps.md) | HNSCC external-reference gaps | Candidate accessions and outcome gap |
| [`task_10d_121_hnscc_safety_score_normal_reference_assessment.md`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_121_hnscc_safety_score_normal_reference_assessment.md) | HNSCC external dataset suitability | No local external normal reference; HNSCC `safety_score` remains missing 9/9 |
| [`task_10d_119_metadata_remediation_checks.json`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_119_metadata_remediation_checks.json) | Readiness, feature-contract, leakage evidence | All stores fail validation gates; training blocked |
| [`ml/data/feature_contract.py`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/ml/data/feature_contract.py), [`feature_engineering/feature_schema.py`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/feature_engineering/feature_schema.py) | Canonical 11-feature contract | Features are computed from single-cell expression vectors and aligned per canonical pair |
| `data/precomputed_features_{nsclc,hcc,hnscc}.json` | Current 9-pair stores | Same 9 pairs in all three stores; HCC/NSCLC/HNSCC completeness differs |

### 2.2 External metadata queried

Only public metadata were queried:

- NCBI E-utilities `esearch`/`esummary` for GEO DataSets and PubMed;
- GEO series and sample text views (`acc.cgi?targ=self&form=text&view=brief`) for titles, designs, institutions, sample counts, and sample characteristics;
- PubMed abstracts for source publications.

No GEO supplementary file, SRA run, GSA deposit, processed matrix, or publication supplement was downloaded. No feature store, label file, training input, or model was modified.

### 2.3 Current 11-feature contract

The canonical feature order is:

`target_activity_1`, `target_activity_2`, `single_ratio_max`, `single_ratio_min`, `double_positive`, `safety_score`, `pathway_similarity`, `pathway_shared_count`, `gene_embedding_similarity`, `gene_embedding_distance`, `pearson_correlation`.

The contract is built from single-cell expression vectors and per-cell co-expression/target activity. Bulk RNA-seq, TempO-Seq targeted panels, spatial spot data, and PBMC-only data cannot produce the current feature set without a new scientific-owner-approved feature definition. This is the single largest exclusion criterion in this audit.

---

## 3. Decision criteria for an external holdout

| ID | Requirement | Why it matters | Test applied |
|---|---|---|---|
| **C1** | Indication is NSCLC, HCC, or HNSCC | The model and stores are indication-specific | v2 label proposal + feature stores |
| **C2** | Assay yields the canonical 11 features | Otherwise the fitted model cannot score the cohort | `feature_contract.py`, `feature_schema.py` |
| **C3** | Patient-level outcome with a usable definition | Supervised evaluation needs labels at the same unit as the model | GEO sample characteristics + publication |
| **C4** | Regimen maps to one canonical target pair | The model estimates a pair effect, not a regimen effect | 9-pair store list |
| **C5** | Adequate sample size / events | Stable evaluation and uncertainty estimates | Patient/event counts |
| **C6** | Verified non-overlap with the BSPAI development cohort | Independence is required for a holdout | Institution + patient IDs |

### 3.1 Outcome-status vocabulary used below

| Status | Definition |
|---|---|
| **VERIFIED_IN_GEO** | A patient-level outcome field is present in GEO sample metadata (characteristics or sample title; for example `response`, `pathologic_response`, `pfs`). The field's presence is verified; its clinical definition may still be in the publication. |
| **PUBLICATION_ONLY** | The outcome exists in the article/design/supplement, but not as a patient-level GEO field. Mapping to GEO samples is not verified. |
| **NONE** | No treatment outcome is reported. |
| **UNKNOWN** | The outcome could not be verified from the sources queried. |

> No outcome below is an approved BSPAI endpoint. The scientific endpoint registry remains `NONE_APPROVED`. Labels such as MPR, responder/non-responder, PFS, and ORR are candidate measures only.

---

## 4. Candidate inventory

### 4.1 NSCLC

| Accession | Publication | Assay | Samples / patients | Regimen | Outcome evidence | Candidate endpoint measure | Map to canonical pair | Verdict |
|---|---|---|---|---|---|---|---|---|
| **GSE207422** | PMID 36869384 | scRNA-seq (10x, GPL24676) | 39 / 15 (3 pre, 12 post) | Neoadjuvant anti-PD-1 + chemotherapy | **VERIFIED_IN_GEO**: `pathologic_response` `MPR`/`NMPR`; publication MPR 4 / NMPR 8 | Pathologic response | None (PD-1 + chemo) | **REQUIRES FURTHER INVESTIGATION** |
| **GSE179994** | PMID 35121991 | scRNA-seq + scTCR (10x) | 47 / 36 | PD-1 blockade + chemotherapy | **PUBLICATION_ONLY**: responsive/non-responsive groups in design/publication | Response | None (PD-1 + chemo) | **REQUIRES FURTHER INVESTIGATION** |
| **GSE126044** | PMID 32879421 | Bulk RNA-seq (TruSeq RNA Access; fresh + FFPE) | 16 / 16 | Anti-PD-1 | **VERIFIED_IN_GEO**: `patient response` responder/non-responder | Objective response | None | **UNSUITABLE** (bulk) |
| **GSE135222** | PMID 31537801 | Bulk RNA-seq | 27 / 27 | Anti-PD-1/PD-L1 | **VERIFIED_IN_GEO**: `pfs` 0/1 and `pfs.time` | PFS | None | **UNSUITABLE** (bulk) |
| **GSE154826** | PMID 34767762 | CITE-seq (RNA + protein) | 166 / 35 lesions | No ICI regimen; resection specimens | **NONE** | None | None | **UNSUITABLE** (reference only) |
| **GSE127465** | PMID 30979687 | scRNA-seq | 40 / 7 | No ICI regimen; tumor + blood | **NONE** | None | None | **UNSUITABLE** (reference only) |

**Notes.**

- `GSE207422` is the cleanest NSCLC label set at the GEO level, but the regimen is PD-1 **plus chemotherapy**. A pairwise model cannot attribute the outcome to `PDCD1` alone, and there is no second target in the regimen that maps to a BSPAI pair.
- `GSE179994` is the largest NSCLC single-cell ICI cohort found, but response is not a per-sample GEO field. The series design states 33 treatment-naïve, 9 responsive post-treatment (8 tumours), and 5 non-responsive post-treatment specimens following PD-1 blockade plus chemotherapy. Mapping these groups to individual GEO samples requires the publication/supplement.
- `GSE126044` and `GSE135222` are useful outcome-association references but cannot be scored by the current single-cell model.
- `GSE154826` has a CITE-seq RNA modality, so the 11 features might be computable, but it has no treatment outcome and is therefore reference-only.
- `GSE127465` is myeloid-focused and has only 7 patients; it is a reference cohort.

### 4.2 HNSCC

| Accession | Publication | Assay | Samples / patients | Regimen | Outcome evidence | Candidate endpoint measure | Map to canonical pair | Verdict |
|---|---|---|---|---|---|---|---|---|
| **GSE301741** | PMID 41923630 | scRNA-seq + scTCR | 58 / 16 | Neoadjuvant pembrolizumab | **PUBLICATION_ONLY**: response associated with malignant IFN/MHC-II | Response | None (PD-1 monotherapy) | **REQUIRES FURTHER INVESTIGATION** |
| **GSE296954** | No PMID | scRNA-seq + VDJ of sorted T cells | 44 / unknown | Bintrafusp alfa (anti-PD-L1/TGF-β) ± Tri-Ad5; NCT04247282 | **UNKNOWN**: treatment arm in GEO, no response field; no indexed publication | Response | `CD274__TGFB1` conceptually; absent from 9-pair store | **REQUIRES FURTHER INVESTIGATION** (low priority) |
| **GSE301720** | PMID 41837744 | Spatial transcriptomics (10x Visium) | 8 / 8 spatial (23 in related study) | Immune checkpoint blockade (agent not specified in GEO) | **PUBLICATION_ONLY**: responder/non-responder; design describes the contrast | Response | None | **UNSUITABLE** (spatial) |
| **GSE210287** | PMIDs 36434392, 36385142, 38363297 | TempO-Seq Human Full Transcriptome FFPE (bulk targeted) | 22 / 21 | SBRT + durvalumab (anti-PD-L1) | **VERIFIED_IN_GEO**: `response` `NR`/`R`, `timepoint` Pre/Post; publication MPR/CR, PFS, OS, LRC | Pathologic/radiographic response; PFS; OS | None (RT + PD-L1) | **UNSUITABLE** (bulk) |
| **GSE179730** | PMID 34755131 | Bulk RNA-seq | 23 / 12 | Neoadjuvant nivolumab | **PUBLICATION_ONLY**: response and recurrence | Response; recurrence | None | **UNSUITABLE** (bulk) |
| **GSE103322** | PMID 29198524 | scRNA-seq | 5,901 cell-level GEO entries / 18 | No ICI regimen | **NONE** | None | None | **UNSUITABLE** (reference only) |
| **GSE172577** | PMID 34044317 | scRNA-seq | 6 / 6 | No ICI regimen | **NONE** | None | None | **UNSUITABLE** (reference only) |
| **GSE181919** | PMID 36828832 | scRNA-seq | 37 / not verified | No ICI regimen; progression atlas | **NONE** | None | None | **UNSUITABLE** (reference only) |

**Notes.**

- `GSE301741` is the strongest HNSCC single-cell cohort: 16 patients, pre/post pembrolizumab, peer-reviewed in 2026. But pembrolizumab is monotherapy, and the GEO sample characteristics contain only `timepoint`, `tissue`, `library type`, `cell type`, and `disease` — no response field. Response must be extracted from the publication and mapped to patients.
- `GSE296954` is conceptually the closest to a BSPAI bispecific pair: bintrafusp alfa is an anti-PD-L1/TGF-β trap. However, the GEO design says "sorted T cells", so tumor-cell target activity cannot be computed; the series has no indexed PMID; and `CD274__TGFB1` is not one of the nine stored pairs. This is a low-priority investigation until an unsorted/whole-tumor dataset and a peer-reviewed outcome table exist.
- `GSE301720` is spatial (Visium), not single-cell suspension RNA-seq; it also has only 8 spatial samples.
- `GSE210287` has the best-documented HNSCC outcome metadata (explicit `response: NR`/`R` and `timepoint: Pre/Post`), but TempO-Seq FFPE bulk targeted transcriptome cannot produce the 11 features.
- `GSE179730` has response and recurrence in the publication, but not in GEO sample metadata; the assay is bulk RNA-seq.
- `GSE103322`, `GSE172577`, and `GSE181919` are expression references with no ICI outcome.

### 4.3 HCC

| Accession | Publication | Assay | Samples / patients | Regimen | Outcome evidence | Candidate endpoint measure | Map to canonical pair | Verdict |
|---|---|---|---|---|---|---|---|---|
| **GSE235863** | PMID 39889705 | scRNA-seq + scTCR + dextramer | 69 / unverified (sample IDs extend to P58) | Anti-PD-1 + lenvatinib | **VERIFIED_IN_GEO**: `response` `PR`/`R`/`PD` | Objective response | `PDCD1__VEGFA` (present in 9-pair store) | **REQUIRES FURTHER INVESTIGATION** (highest priority) |
| **GSE349540** | No PMID | scRNA-seq | 10 / 10 (5 R + 5 NR) | Atezolizumab + bevacizumab | **VERIFIED_IN_GEO**: responder/non-responder in sample titles | Response | `CD274__VEGFA` conceptually; absent from 9-pair store | **REQUIRES FURTHER INVESTIGATION** (low priority) |
| **GSE243572** | PMID 38374347 | scRNA-seq of PBMC | 53 / unverified | Regorafenib + nivolumab (RENOBATE) | **PUBLICATION_ONLY**: early-progressor vs long-term-responder grouping in design/publication | Response/duration benefit | None (PBMC only) | **UNSUITABLE** (PBMC only) |
| **GSE149614** | PMID 35933472 | scRNA-seq | 21 / 10 | No ICI regimen | **NONE** | None | None | **UNSUITABLE** (reference only) |
| **GSE151530** | PMIDs 34216724, 31588021 | scRNA-seq | 46 / unverified | No ICI regimen | **NONE** | None | None | **UNSUITABLE** (reference only) |
| **GSE125449** | PMID 31588021 | scRNA-seq | 19 / unverified | No ICI regimen | **NONE** | None | None | **UNSUITABLE** (reference only) |
| **GSE115469** | PMID 30348985 | scRNA-seq | 5 / 5 | Healthy liver | **NONE** | None | None | **UNSUITABLE** (reference only) |
| **GSE124395** | PMID 31292543 | scRNA-seq | 319 / unverified | Healthy liver atlas | **NONE** | None | None | **UNSUITABLE** (reference only) |

**Notes.**

- `GSE235863` is the only candidate found that combines (a) single-cell data, (b) GEO-level patient response labels, and (c) a regimen conceptually mappable to a pair that is **already** a complete feature-store row (`PDCD1__VEGFA`). It still fails the ready-to-use test: the trial is single-arm, lenvatinib is a multi-kinase inhibitor rather than a VEGFA-specific agent, patient count is not stated, response criteria are not verified, and the series says raw sequence data are at GSA with an accession to follow.
- `GSE349540` maps to `CD274__VEGFA`, which is **not** in the nine-pair store. It is unpublished, has 10 post-treatment samples, and has no response definition. It cannot be used without a new pair row and a peer-reviewed endpoint.
- `GSE243572` is PBMC-only; it cannot produce tumor-tissue features even though it has a response contrast.
- `GSE149614`, `GSE151530`, `GSE125449`, `GSE115469`, and `GSE124395` are expression/normal references. `GSE149614` was already used in prior HCC comparison work with unknown participant overlap; it remains reference-only.

### 4.4 PDAC

No PDAC external candidate was assessed. The current project has no PDAC feature store (`data/precomputed_features_pdac.json` is absent), and PDAC is outside the validated feature-store scope used for the pairwise model. PDAC records exist in the v2 label proposal, but there is no expression store against which an external cohort could be scored. Screening PDAC would require a separate scientific-scope decision and a new feature store.

### 4.5 Non-GEO reference resources noted by prior audits

| Resource | Accession | Role | Status |
|---|---|---|---|
| Lambrechts et al. (Nat Med 2018) | E-MTAB-6149, E-MTAB-6653 | NSCLC expression reference | Not local; no outcome; reference-only |
| LuCA / HLCA integrated atlases | Public atlases | NSCLC expression reference | Conditional; must exclude GSE131907; reference-only |
| Travaglini et al. (Nature 2020) | Synapse syn21041850 | Healthy lung reference | Healthy only; no tumor outcome |

These were not treated as holdout candidates because they lack treatment outcomes and, for the atlases, carry explicit development-cohort contamination risk.

---

## 5. Detailed assessment of the six candidates requiring further investigation

### 5.1 GSE235863 — HCC, anti-PD-1 + lenvatinib (highest-priority HCC candidate)

**Verified facts.**

- GEO title: "T cell populations correlate with response and resistance to anti-PD-1 plus lenvatinib combination therapy in hepatocellular carcinoma."
- PMID 39889705; Cancer Cell 2025.
- 69 GEO samples; scRNA-seq, scTCR-seq, and dCODE-Dextramer-seq; HBV+ HCC; paired tumor and blood.
- Sample characteristics include `response` values `PR, responder`, `PD, non-responder`, and `R`.
- Contact institution: Westlake University, Hangzhou, China.
- The HCC feature store contains a complete `PDCD1__VEGFA` row (9/9 HCC rows complete per Task 10D.119 checks).

**Unknown / unverified.**

- Exact patient count (sample titles extend to P58; not confirmed from a publication table).
- Whether the response labels are RECIST-based, and at what timepoint.
- Whether processed expression matrices are available in GEO, versus raw data only at GSA.
- Whether any patient overlaps with `GSE156625` (Genome Institute of Singapore); no shared institution was detected, but patient-level identity is not comparable from metadata.
- Whether the scientific owner will accept lenvatinib as a `VEGFA`-axis proxy for `PDCD1__VEGFA`.

**Why it is not usable today.** The cohort is a single-arm combination. The model estimates a target-pair effect; the trial estimates a regimen effect. Attribution of response to `PDCD1__VEGFA` requires an explicit, approved rule. The patient count, response definition, processed-data availability, and independence are all unverified.

**What would change the assessment.** A publication supplement with patient-level response criteria and IDs; processed matrices; a documented attribution rule approved by the scientific owner; and a patient-level non-overlap check against `GSE156625`.

### 5.2 GSE207422 — NSCLC, neoadjuvant PD-1 + chemotherapy

**Verified facts.**

- PMID 36869384; Genome Medicine 2023.
- 39 GEO samples; ~92,000 single cells; 3 pre-treatment and 12 post-treatment patients.
- Post-treatment patients split into MPR (n=4) and NMPR (n=8).
- GEO sample characteristics include `pathologic_response: MPR` / `NMPR`, `patient`, `sampling_time`, and treatment group.
- Contact institution: Shanghai Pulmonary Hospital, Tongji University, China.

**Unknown / unverified.**

- Exact MPR definition and assessment method (publication only).
- Whether the 3 pre-treatment patients overlap with the 12 post-treatment patients (paired vs unpaired).
- Patient-level overlap with `GSE131907` (Catholic University of Korea, Seoul).

**Why it is not usable today.** PD-1 plus chemotherapy has no second target that maps to a BSPAI pair. The outcome cannot be attributed to a pair without an approved regimen-level endpoint. The cohort is small.

**What would change the assessment.** A scientific-owner-approved regimen-level endpoint that explicitly permits single-agent-plus-chemotherapy cohorts as single-axis checks (not pairwise training), plus a patient-level overlap reconciliation.

### 5.3 GSE301741 — HNSCC, neoadjuvant pembrolizumab

**Verified facts.**

- PMID 41923630; Cell Reports Medicine 2026.
- 58 GEO samples; 16 patients with locally advanced HPV-negative HNSCC; pre/post neoadjuvant pembrolizumab; scRNA-seq + scTCR-seq; 137,020 high-quality cells.
- Contact institution: Washington University in St. Louis, USA.
- GEO sample characteristics contain `timepoint`, `tissue`, `library type`, `cell type`, and `disease`; no response field.

**Unknown / unverified.**

- Patient-level response labels and the response definition (pathologic vs radiographic) are in the publication, not the GEO metadata queried.
- Whether the GEO samples can be mapped one-to-one to publication response groups.
- Patient-level overlap with `GSE164690` (University of Pittsburgh). No shared institution was detected. The shared senior author with `GSE103322` (Weizmann) is an author-level connection, not evidence of patient overlap.

**Why it is not usable today.** Pembrolizumab is monotherapy. Even if the response labels are extracted, the cohort can support at most a single-axis PD-1 check, not a pairwise target-combination evaluation.

**What would change the assessment.** Publication/supplement patient-level response labels mapped to GEO samples, and a scientific-owner decision that monotherapy cohorts may be used as single-axis external checks.

### 5.4 GSE179994 — NSCLC, PD-1 blockade + chemotherapy

**Verified facts.**

- PMID 35121991; Nature Cancer 2022.
- 47 tumor biopsies from 36 patients; scRNA-seq + scTCR-seq.
- Series design: 33 treatment-naïve, 9 site-matched post-treatment responsive (from 8 tumours), 5 post-treatment non-responsive specimens following PD-1 blockade plus chemotherapy.
- Contact institution: Peking University (Zemin Zhang lab), Beijing, China.

**Unknown / unverified.**

- Per-sample response labels are not in the GEO sample characteristics (only `condition: Pre-treatment` / `On-treatment`).
- Exact response definition and timepoint.
- Patient-level overlap with `GSE131907` (Korea).

**Why it is not usable today.** Combination therapy and publication-only labels. The design gives group counts, not a verified patient-level label vector.

**What would change the assessment.** A publication supplement with patient-level response and treatment arm, plus a scientific-owner-approved attribution rule.

### 5.5 GSE296954 — HNSCC, bintrafusp alfa ± Tri-Ad5

**Verified facts.**

- No PMID indexed at the time of query.
- 44 GEO samples; scRNA-seq + scVDJ-seq of **sorted T cells**; pre/post treatment; HPV-unrelated HNSCC; NCT04247282.
- GEO sample characteristics include `treatment: treatment-naïve` / `bintrafusp alfa + Tri-Ad5`; no response field.
- Contact institution: NIH, Bethesda, USA.
- Bintrafusp alfa is an anti-PD-L1/TGF-β bispecific, conceptually close to `CD274__TGFB1`.

**Unknown / unverified.**

- Patient count.
- Response labels and definitions; no peer-reviewed publication was indexed.
- Whether unsorted or whole-tumor data exist elsewhere.

**Why it is not usable today.** T-cell sorting removes the tumor-cell compartment needed for `target_activity` and co-expression features. `CD274__TGFB1` is not in the nine-pair feature store. There is no indexed publication to verify outcomes.

**What would change the assessment.** A peer-reviewed publication with patient-level response, unsorted/whole-tumor expression data, and a scientific-owner-approved `CD274__TGFB1` feature row.

### 5.6 GSE349540 — HCC, atezolizumab + bevacizumab

**Verified facts.**

- No PMID indexed at the time of query; GEO submission date 2026-10-03.
- 10 GEO samples; scRNA-seq; 5 responders (`HCC-R01`–`R05`) and 5 non-responders (`HCC-NR01`–`NR05`); all post-treatment tumor.
- Contact institution: Zhongshan Hospital, Fudan University, Shanghai, China.
- Atezolizumab is anti-PD-L1; bevacizumab is anti-VEGF-A. The conceptual axis is `CD274__VEGFA`.

**Unknown / unverified.**

- Response definition and timepoint.
- Whether any peer-reviewed publication or supplement exists.
- Patient-level overlap with `GSE156625` (Singapore).

**Why it is not usable today.** Very small, post-treatment only, unpublished, and `CD274__VEGFA` is absent from the nine-pair store. A new pair row and an approved endpoint would be required.

**What would change the assessment.** Peer review, a response definition, pre-treatment or paired samples, and a new approved `CD274__VEGFA` feature row.

---

## 6. Overlap assessment

### 6.1 Development-cohort institutions

| Indication | Development cohort | Institution | Country | Samples / patients |
|---|---|---|---|---|
| NSCLC | `GSE131907` | College of Medicine, Catholic University of Korea, Seoul | South Korea | 58 / 44 |
| HCC | `GSE156625` | Genome Institute of Singapore | Singapore | 78 GEO samples / 14 tumor patients (crosswalk) |
| HNSCC | `GSE164690` | University of Pittsburgh / UPMC Hillman | USA | 51 / 18 (6 HPV+, 12 HPV−) |
| PDAC | `GSE205013` | UCSD Health, San Diego | USA | 27 / 27 (sample manifest; no feature store) |

### 6.2 Candidate institutions

| Indication | Candidate | Institution | Country | Same institution as development cohort? | Patient-level overlap |
|---|---|---|---|---|---|
| NSCLC | GSE207422 | Shanghai Pulmonary Hospital, Tongji University | China | No | **Unverified** |
| NSCLC | GSE179994 | Peking University | China | No | **Unverified** |
| NSCLC | GSE126044 | Hanyang University, Seoul | South Korea | No, but same city/country as GSE131907 | **Unverified; elevated risk** |
| NSCLC | GSE135222 | KAIST, Daejeon | South Korea | No, but same country | **Unverified** |
| NSCLC | GSE154826 | Icahn School of Medicine at Mount Sinai, New York | USA | No | **Unverified** |
| NSCLC | GSE127465 | Vilnius University / Harvard | Lithuania / USA | No | **Unverified** |
| HNSCC | GSE301741 | Washington University in St. Louis | USA | No | **Unverified** |
| HNSCC | GSE296954 | NIH, Bethesda | USA | No | **Unverified** |
| HNSCC | GSE301720 | University of Wisconsin–Madison | USA | No | **Unverified** |
| HNSCC | GSE210287 | University of Colorado Denver, Anschutz | USA | No | **Unverified** |
| HNSCC | GSE179730 | UCLA / Medical University of South Carolina | USA | No | **Unverified** |
| HNSCC | GSE103322 | Weizmann Institute / MGH | Israel / USA | No | **Unverified** |
| HNSCC | GSE172577 | Sun Yat-sen Memorial Hospital, Guangzhou | China | No | **Unverified** |
| HNSCC | GSE181919 | Ajou University, Suwon | South Korea | No | **Unverified** |
| HCC | GSE235863 | Westlake University, Hangzhou | China | No | **Unverified** |
| HCC | GSE349540 | Zhongshan Hospital, Fudan University, Shanghai | China | No | **Unverified** |
| HCC | GSE243572 | Genome Insight, Seoul | South Korea | No | **Unverified** |
| HCC | GSE149614 | Beijing Institute of Radiation Medicine | China | No | **Unverified** |
| HCC | GSE151530 | National Cancer Institute, Bethesda | USA | No | **Unverified** |
| HCC | GSE125449 | National Cancer Institute, Bethesda | USA | No | **Unverified** |
| HCC | GSE115469 | University Health Network, Toronto | Canada | No | **Unverified** |
| HCC | GSE124395 | MPI-IE, Freiburg | Germany | No | **Unverified** |

### 6.3 Independence conclusion

- **No candidate is verified independent.** Different GEO accessions, different institutions, and different countries are risk-reducing observations, not proof of patient-level non-overlap.
- The highest overlap concern is **GSE126044** (Seoul, South Korea) against **GSE131907** (Seoul, South Korea). Different institutions were detected, but same-city ICI cohorts can share referral networks. Patient IDs and source hospitals are not comparable from public metadata.
- **GSE135222** (KAIST, Daejeon) is in the same country as `GSE131907` but a different city/institution; risk is lower but unverified.
- The Chinese HCC cohorts (`GSE235863`, `GSE349540`, `GSE149614`) are in a different country from the Singapore development cohort, but independence is not proven.
- The US HNSCC cohorts (`GSE301741`, `GSE296954`, `GSE301720`, `GSE210287`, `GSE179730`) are in a different institution from Pittsburgh; no shared patient identifiers were found. Independence remains unverified.
- Author overlap (for example, Tirosh on both `GSE103322` and `GSE301741`) is **not** patient overlap and must not be presented as such.

---

## 7. Verified facts versus unknown information

### 7.1 Verified from public metadata

- GEO accession, title, platform, sample count, treatment description, contact institution, and submission date for all 22 series.
- Patient/sample counts where the series design or publication states them: `GSE207422` (15), `GSE179994` (36/47), `GSE126044` (16), `GSE135222` (27), `GSE301741` (16/58), `GSE210287` (21/22), `GSE179730` (12/23), `GSE235863` (69 samples), `GSE349540` (10), `GSE243572` (53), `GSE149614` (10/21), `GSE154826` (35 lesions/166 samples), `GSE127465` (7/40), `GSE103322` (18 patients), `GSE172577` (6), `GSE115469` (5).
- Sample-level outcome fields:
  - `GSE207422`: `pathologic_response` `MPR`/`NMPR`.
  - `GSE126044`: `patient response` responder/non-responder.
  - `GSE135222`: `pfs` 0/1 and `pfs.time`.
  - `GSE210287`: `response` `NR`/`R`, `timepoint` Pre/Post, `treatment` SBRT + Durvalumab.
  - `GSE235863`: `response` `PR`/`R`/`PD`.
  - `GSE349540`: responder/non-responder in sample titles.
- The canonical 11-feature contract and the nine stored pairs in the NSCLC/HCC/HNSCC feature stores.
- The development-cohort institutions and accessions.

### 7.2 Unknown or unverified

- Patient-level non-overlap between any candidate and any BSPAI development cohort.
- Whether publication-only response labels (`GSE179994`, `GSE301741`, `GSE296954`, `GSE179730`) can be mapped one-to-one to GEO samples.
- Exact response criteria, assessment timepoints, and evaluability rules for most cohorts.
- Exact patient counts for `GSE296954`, `GSE235863`, `GSE151530`, `GSE125449`, `GSE181919`, and `GSE124395`.
- Whether `GSE235863` processed matrices are available in GEO, versus raw data only at GSA.
- Whether `GSE349540` and `GSE296954` have peer-reviewed publications.
- Whether `GSE301741` response is pathologic or radiographic.
- Whether the 11 features can be computed from T-cell-sorted (`GSE296954`) or spatial (`GSE301720`) data. For tumor-cell features, the answer is no under the current contract.
- Whether any regimen-level label is scientifically valid for a pairwise target model. This is a scientific-owner decision, not a metadata fact.

---

## 8. Suitability matrix for the six candidates

| Candidate | C1 indication | C2 assay | C3 patient outcome | C4 pair mapping | C5 sample size | C6 independence | Result |
|---|---|---|---|---|---|---|---|
| **GSE235863** | PASS | PASS | PASS (GEO response; definition partial) | PARTIAL (`PDCD1__VEGFA` in store; attribution unapproved) | MODERATE (69 samples; patient n unverified) | UNVERIFIED | **REQUIRES FURTHER INVESTIGATION** |
| **GSE207422** | PASS | PASS | PASS (GEO MPR/NMPR; definition partial) | FAIL (PD-1 + chemo) | WEAK (15 patients) | UNVERIFIED | **REQUIRES FURTHER INVESTIGATION** |
| **GSE301741** | PASS | PASS | PARTIAL (publication only) | FAIL (pembrolizumab monotherapy) | MODERATE (16 patients) | UNVERIFIED | **REQUIRES FURTHER INVESTIGATION** |
| **GSE179994** | PASS | PASS | PARTIAL (publication only) | FAIL (PD-1 + chemo) | MODERATE (36 patients) | UNVERIFIED | **REQUIRES FURTHER INVESTIGATION** |
| **GSE296954** | PASS | FAIL (T-cell sorted) | UNKNOWN (no PMID) | PARTIAL (`CD274__TGFB1` absent) | UNKNOWN | UNVERIFIED | **REQUIRES FURTHER INVESTIGATION** (low priority) |
| **GSE349540** | PASS | PASS | PARTIAL (sample titles; no definition) | FAIL (`CD274__VEGFA` absent) | WEAK (10 patients) | UNVERIFIED | **REQUIRES FURTHER INVESTIGATION** (low priority) |

No candidate reaches "potentially suitable."

---

## 9. Recommendation

### 9.1 Decision

1. **Maintain the NO-GO / BLOCKED status.** Do not train, do not create labels, and do not treat any external dataset as an independent holdout.
2. **Do not download or integrate any candidate.** This task is metadata-only. The next step, if authorized, is a separate read-only feasibility review with an approved endpoint.
3. **Do not claim independence for any candidate.** Institutional separation is not patient-level evidence.
4. **Do not assume an endpoint.** MPR, responder/non-responder, PFS, and ORR are candidate measures, not approved BSPAI endpoints.

### 9.2 If the scientific owner elects to pursue an external check

The only defensible sequence is:

1. **Approve an endpoint definition** that states whether an external cohort may be used at the regimen level (single-axis check) or must be at the target-pair level. The current registry is `NONE_APPROVED`.
2. **Approve an attribution rule** for single-arm combinations. For example: may `anti-PD-1 + lenvatinib` be mapped to `PDCD1__VEGFA`? May `anti-PD-L1 + bevacizumab` be mapped to `CD274__VEGFA`? Without this, no combination cohort is usable.
3. **Prioritize `GSE235863`** for a deeper read-only review: obtain the publication supplement, verify patient IDs and response criteria, confirm processed-data availability, and check overlap with `GSE156625`.
4. **Then review `GSE207422` and `GSE301741`** for single-axis checks: extract patient-level labels from the publications, verify the response definitions, and check overlap with `GSE131907`/`GSE164690`.
5. **Treat `GSE179994`, `GSE296954`, and `GSE349540` as lower priority** until their label/publication/pair gaps are resolved.
6. **Keep the bulk cohorts (`GSE126044`, `GSE135222`, `GSE210287`, `GSE179730`) as outcome-association references only.** They cannot score the current model.

### 9.3 What this means for "pairwise" evaluation

Even the best candidate (`GSE235863`) contains **one** regimen. A single-regimen cohort can support at most a single-axis, regimen-level sanity check. It cannot support pairwise target-combination **ranking**, because it provides no contrast between two target pairs under a common endpoint. A genuine pairwise holdout would require a dataset with multiple target-pair regimens, patient-level outcomes, and single-cell expression. **No such dataset was found.**

### 9.4 What would change the verdict

The verdict would move from NO-GO to a conditional external-evaluation plan only if all of the following occur:

- a scientific-owner-approved endpoint and attribution rule;
- a candidate with verified patient-level labels and a complete feature-store pair;
- verified patient-level non-overlap with the relevant development cohort;
- adequate sample size and a documented analysis plan;
- a separate authorization to download and integrate data.

Until then, the correct output is this inventory and a documented NO-GO.

---

## 10. Non-actions and artifact status

- **No labels created.** The v2 proposal remains at 0 accepted, 22 pending, 8 rejected, 0 non-null label values, 0 endpoints, 0 patient IDs.
- **No endpoint assumed or approved.** `scientific_endpoint_registry = NONE_APPROVED`.
- **No data downloaded or integrated.** No GEO supplementary file, SRA run, GSA deposit, matrix, or supplement was retrieved.
- **No feature store modified.** The NSCLC/HCC/HNSCC stores and the missing PDAC store are unchanged.
- **No model trained.** `models/` contains only `.gitkeep`; `data/training/nsclc_v2_3/pairwise_comparisons.csv` contains only its header (0 data rows).
- **No independence claim made.** All overlap entries are `Unverified`.
- **Worktree preserved.** This task added only the two documentation artifacts below; existing modifications were not touched and nothing was committed.

### Artifacts added by this task

| Artifact | Purpose |
|---|---|
| [`docs/task_10d_124_external_outcome_holdout_discovery.md`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_124_external_outcome_holdout_discovery.md) | This report |
| [`docs/task_10d_124_external_holdout_candidates.csv`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_124_external_holdout_candidates.csv) | Machine-readable candidate inventory (22 GEO series) |

---

## 11. Source references

### 11.1 Development cohorts

- NSCLC `GSE131907`: Ahn et al., Nat Commun 2020, PMID 32385277.
- HCC `GSE156625`: Sharma et al., Cancer Cell 2020, PMID 32976798.
- HNSCC `GSE164690`: Kürten et al., Nat Commun 2021, PMID 34921143.
- PDAC `GSE205013`: PMID 36781852 (primary), per GEO series record.

### 11.2 External candidates

- `GSE207422`: Hu et al., Genome Med 2023, PMID 36869384.
- `GSE179994`: Liu et al., Nat Cancer 2022, PMID 35121991.
- `GSE126044`: Cho et al., Exp Mol Med 2020, PMID 32879421.
- `GSE135222`: PMID 31537801; secondary PMID 32762727.
- `GSE154826`: Leader et al., Cancer Cell 2021, PMID 34767762.
- `GSE127465`: Zilionis et al., Immunity 2019, PMID 30979687.
- `GSE301741`: Mints et al., Cell Rep Med 2026, PMID 41923630.
- `GSE296954`: no indexed PMID; GEO series only; NCT04247282.
- `GSE301720`: Golfinos-Owens et al., Clin Cancer Res 2026, PMID 41837744.
- `GSE210287`: Darragh et al., Nat Cancer 2022, PMID 36434392; related PMIDs 36385142 and 38363297.
- `GSE179730`: Liu et al., Cell Rep Med 2021, PMID 34755131.
- `GSE103322`: Puram et al., Cell 2017, PMID 29198524.
- `GSE172577`: PMID 34044317.
- `GSE181919`: PMID 36828832.
- `GSE235863`: Guo et al., Cancer Cell 2025, PMID 39889705.
- `GSE349540`: no indexed PMID; GEO series only.
- `GSE243572`: RENOBATE biomarker analysis, PMID 38374347.
- `GSE149614`: PMID 35933472.
- `GSE151530`: PMIDs 34216724, 31588021.
- `GSE125449`: PMID 31588021.
- `GSE115469`: PMID 30348985.
- `GSE124395`: PMID 31292543.

---

**Prepared by:** AI-assisted read-only discovery audit  
**Status:** Metadata verified on 2026-12-07; all candidate eligibility and independence claims remain **unverified** pending scientific-owner review and patient-level reconciliation.
