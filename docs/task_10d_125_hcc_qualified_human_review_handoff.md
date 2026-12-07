# Task 10D.125 — HCC (`GSE156625` + `GSE149614`) Qualified Human Scientific Review Handoff Package

**Dataset Under Review:** Hepatocellular Carcinoma (HCC) — GEO `GSE156625` (Sharma et al., *Cell* 2020) with external reference comparator `GSE149614` (Lu et al., *Nature Communications* 2022, DOI `10.1038/s41467-022-32283-3`)  
**Preserved Biological Validation Decision:** **`PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING`**  
**Preserved Human Review Status:** **`HUMAN SCIENTIFIC REVIEW PENDING`**  
**Package Role:** Reviewer-ready handoff consolidating existing `10D.86` / `10D.103` / `10D.108` / `10D.112` HCC review documents with post-`10D.112` **`Task 10D.115` `GSE149614` recovery and reproduction**, documentation rules, and a blank executive decision form. **Does not duplicate existing `Items 1–11`, simulate human review, change cluster classifications (`5/8/5/3/0`), or approve pairwise labels.**

---

## 1. Verified Existing Review Package Inventory & `Task 10D.115` Superseding Update

All operative HCC review documents, reproduction scripts, and generated `GSE149614` validation artifacts exist on disk, decode cleanly, and keep **`0` checked boxes** across blank templates. Exact sizes and SHA-256 digests appear in [task_10d_125_handoff_verification.json](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_125_handoff_verification.json).

### 1.1 Operative Reading Core (Do Not Duplicate — Use Existing Files Together)

| Order | Verified Repository Path | Role & Status |
|---:|---|---|
| **1** | [task_10d_125_hcc_qualified_human_review_handoff.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_125_hcc_qualified_human_review_handoff.md) | **This handoff guide + blank sign-off form** (updates `10D.112` with `Task 10D.115` `GSE149614` reproducibility). |
| **2** | [task_10d_112_hcc_human_reviewer_handoff.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_112_hcc_human_reviewer_handoff.md) & [task_10d_103_hcc_human_review_readiness_report.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_103_hcc_human_review_readiness_report.md) | **Prior coordinator handoff & readiness brief** (preserved untouched; see §1.2 update superseding missing-`GSE149614` notice). |
| **3** | [task_10d_115_hcc_gse149614_reference_reproduction.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_115_hcc_gse149614_reference_reproduction.md) | **Completed `GSE149614` reproduction report** (bit-exact `71,915 × 25,712` UMI verification, site/patient slices, overlap & `T/NK res.3` audits). |
| **4** | [task_10d_86_hcc_final_biological_validation_and_human_review.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_86_hcc_final_biological_validation_and_human_review.md) | **Authoritative consolidated HCC report** (`73,589` cells, `21` clusters `5/8/5/3/0`, `HN1` `388`-cell exclusion, `11` prohibited claims). |
| **5** | [task_10d_73_hcc_marker_panel_v1.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_73_hcc_marker_panel_v1.md) & [task_10d_73_hcc_validation_criteria.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_73_hcc_validation_criteria.md) | **`54`-gene screening panel & frozen `v1.1` criteria** (`20%`, `1.2x`, `20 pp`, `70%`, `60%`). |
| **6** | [task_10d_108_hcc_scientific_evidence_reassessment.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_108_hcc_scientific_evidence_reassessment.md), [task_10d_108_hcc_claim_evidence_matrix.csv](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_108_hcc_claim_evidence_matrix.csv), [task_10d_108_hcc_remaining_validation_gaps.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_108_hcc_remaining_validation_gaps.md) | **Independent AI-assisted reassessment, `50`-claim matrix, and gap register** (not qualified human review). |
| **7** | [task_10d_103_hcc_human_review_questionnaire.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_103_hcc_human_review_questionnaire.md) & [task_10d_103_hcc_reviewer_response_template.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_103_hcc_reviewer_response_template.md) | **Operative `11`-item questionnaire & blank itemized response template** (**`0` checked boxes**; complete Item 7 alongside `Task 10D.115`). |

### 1.2 Critical Update Since `Task 10D.112` (`GSE149614` Now Reproduced)

- `Task 10D.112` and `Task 10D.103` previously flagged `reference_inputs/task_10d_73_gse149614_v1/` as absent and non-reproducible. Those files are preserved unmodified, while **`Task 10D.115` recovered, hashed, and end-to-end reproduced `GSE149614` locally** under `data/processed/experiments/hcc_reference_gse149614_v1/` and `scripts/task_10d_115/`:
  - **Closed gaps:** `GAP-IR-01` (source matrices recovered; exact SHA-256 matches `Task 10D.71/73` across `71,915 × 25,712` UMI counts) and `GAP-IR-02` (reproducible code and JSON outputs regenerate `5` Supported / `8` Partially supported / `5` Ambiguous / `3` Not assessable / `0` Unsupported identically across all-sites, `Tumor+Normal`, and `Tumor`-only external slices).
  - **Still-open limits revealed by reproduction:** Same-study Sharma `louvain` (`29` clusters) vs BSPAI `leiden` (`21`) yields `ARI = 0.437` (not independent validation); **`GAP-IR-03` participant non-overlap remains `UNKNOWN_NOT_EXCLUDED`** (`0` shared IDs, no donor SNP/EGA linkage); and `14` anonymous `res.3` subclusters inside `25,591` pooled `T/NK` cells cannot substitute for annotated `CD4`/`CD8`/`Treg`/`NK`/`NKT` labels (`GAP-LR-01`/`02`).

---

## 2. Qualified Reviewer Requirements

Review must be conducted independently of the BSPAI team across these competencies:

| Required Expertise Domain | Specific Competencies Required |
|---|---|
| **Hepatopathology** | Distinguishing hepatocellular carcinoma (`HCC`) parenchyma from non-malignant/adjacent-normal hepatocytes, cholangiocytes (`C16`, `89.5%` AdjN), hepatic stellate cells/CAFs (`C15`), and liver sinusoidal vs vascular endothelial compartments (`C13`/`C14`). |
| **Liver Cancer Biology & Genomics** | Interpreting single-patient hepatocyte dominance (`C17`–`C20`), recognizing that `>99% Tumor`-section origin + hepatocyte RNA (`ALB`, `TTR`, `FABP1`, `ASGR1`) never proves malignancy without CNV/genotype/histology, and assessing multi-etiology HCC (`HBV`/`HCV`/non-viral). |
| **Single-Cell Transcriptomics & Computational Validation** | `10x` raw UMI counts vs CP10k/`log1p`, legacy `obs.n_counts` (`19,852`-gene) vs reconstructed `33,694`-gene UMI total discrepancy (`21,435` cells, max diff `2,139.0`), negative sampled Euclidean silhouette (`-0.001`), operational cutoff sensitivity (`C15` at `59.895% P2` vs `60%` flag), and cross-study cohort overlap limits (`GSE156625` vs `GSE149614`). |
| **Hepatic / Tumor Immunology *(recommended complement)*** | Assessing `T`/`NK`/`NKT`/`Treg` ambiguity (`C0, C2, C4–C6, C8–C11, C1`) and mast-cell cluster `C3` (`131` cells) where `GSE149614` pools `T/NK` and omits minor classes. |

---

## 3. Concise Summary of Unresolved Scientific Questions

Full `11` open-ended prompts remain in [task_10d_103_hcc_human_review_questionnaire.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_103_hcc_human_review_questionnaire.md). Core unresolved decisions:

1. **Broad-Lineage vs Subtype Sufficiency (`C7, C12–C15`):** Are the `5` broad-lineage calls defensible as broad transcriptomic marker concordance only, and how should Cluster `15` (`Fibroblast_HSC`, `P2 = 59.895%` immediately below `60%`) and Cluster `14` (`53.0%` AdjN, `6/8` Tumor patients positive) be qualified?
2. **`T/NK` & Missing Minor-Lineage References (`GAP-LR-01..04`):** Given `GSE149614`'s pooled `T/NK` label across `14` anonymous `res.3` subclusters and zero Treg (`C1`), mast (`C3`), or cholangiocyte (`C16`) classes, what external CITE-seq/annotated HCC references are required before resolving `C0, C1, C2, C4–C6, C8–C11`?
3. **Single-Patient Hepatocyte Concentration & Malignancy (`C17–C20`, `GAP-PR-01`, `GAP-OV-01`):** Clusters `18` (`99.51% P15`), `19` (`99.50% P8`), `20` (`97.69% P9`), and `17` (`67.53% P7`) lack CNV/genomic/IHC confirmation—what evidence is strictly required to distinguish tumor-specific clonal programs from inter-patient variation or batch effects?
4. **Cross-Study Independence (`GAP-IR-03`) & Normalized Matrix (`GAP-PP-01`):** How should Item 7 weight `GSE149614` now that raw UMI counts reproduce bit-for-bit (`3 Agree, 15 Partially agree, 3 Cannot assess`), given unresolved donor independence (`participant_non_overlap_proven = False`), unretrieved author-normalized `GSE149614` values, and the `21,435`-cell `obs.n_counts` mismatch?
5. **Downstream Feature-Store & Label Separability:** `hcc_v2/feature_store.json` (`9/9` complete numerically) carries `feature_readiness = review_required` (pair patient exclusions documented in `patient_coverage_provenance_v1_1.json`) and `0` approved pairwise clinical endpoints/labels ([task_10d_123_pairwise_endpoint_and_label_decision_package.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_123_pairwise_endpoint_and_label_decision_package.md)).

---

## 4. Evidence References & Reproducibility Information

- **Primary Cohort (`GSE156625`):** Sharma *et al.*, *Cell* 2020 — `73,589` cells (`57,254` Tumor, `15,947` Adjacent_normal, `388` `HN1` healthy donor excluded from patient denominators), `14` HCC patients (`P1–P11, P13–P15`), `58` specimens, `21` Leiden clusters (`hcc_raw_counts_73589x33694.h5ad`, `hcc_bspai_2000hvg_pca50.h5ad`, `hcc_clusters_v1.csv.gz`, `sample_patient_crosswalk.csv`).
- **External Reference (`GSE149614`):** Lu *et al.*, *Nature Communications* 2022 (`DOI: 10.1038/s41467-022-32283-3`) — staged under `data/processed/experiments/hcc_reference_gse149614_v1/` (`GSE149614_HCC.metadata.updated.txt.gz` SHA-256 `4c547861...`; `GSE149614_HCC.scRNAseq.S71915.count.txt.gz` SHA-256 `6010d634...`; `71,915 × 25,712`, `10` patients `HCC01–HCC10`, `4` sites).
- **Reproducible Verification Commands:**
  ```powershell
  python scripts\task_10d_115\reproduce_gse149614_reference.py
  python scripts\task_10d_115\reproduce_hcc_local_concordance.py
  python -m pytest -v -o addopts="" tests/feature_engineering/test_hcc_gse149614_reference_repro.py
  python scripts\task_10d_125\verify_human_review_handoff.py
  ```

---

## 5. Governance Standard: Documenting Identity, Qualifications, COI, Rationale & Final Decision

Before any review response changes HCC status from `HUMAN SCIENTIFIC REVIEW PENDING`:
1. **Reviewer Identity & Qualifications:** Record full name (or panel ID), institutional affiliation, ORCID/academic ID *(optional)*, degrees/board or domain credentials across hepatopathology / HCC biology / scRNA-seq, and exact ISO review date (`YYYY-MM-DD`).
2. **Conflict of Interest (COI):** Disclose any financial, advisory, authorship, or project-team relationship to BSPAI, `GSE156625` (Sharma *et al.*), or `GSE149614` (Lu *et al.*).
3. **Rationale & Non-Assessment Transparency:** Cite exact document names, cluster IDs, and hashes; select **`Cannot assess — insufficient evidence`** freely whenever evidence is insufficient; archive reviewer wording immutably without editorial smoothing.
4. **Scope Boundary:** Human biological validation of the `21`-cluster HCC screening results does **not** certify clinical endpoint eligibility (`G2`), resolve HCC phase-rank label ties (`G3`), or authorize model training (`G10`).

---

## 6. Blank HCC Reviewer Decision Form (Summary Sign-Off — Pair With `10D.103` Template `Items 1–11`)

> **Instructions:** Do **not** alter pre-existing source files. Complete [task_10d_103_hcc_reviewer_response_template.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_103_hcc_reviewer_response_template.md) (`Items 1–11`) **and** this executive sign-off form (incorporating `Task 10D.115` `GSE149614` reproduction). Zero options are preselected.

### A. Reviewer Identity, Qualifications & Conflicts of Interest
- Reviewer Full Name & Credentials: ________________________________________________
- Institution / Department / Role: ________________________________________________
- ORCID or Professional Identifier *(optional)*: ____________________________________
- Qualifying Expertise Domains (check all applicable — leave blank until reviewer checks):
  - [ ] Hepatopathology
  - [ ] Liver Cancer / HCC Biology
  - [ ] Single-Cell Transcriptomics & Computational Genomics
  - [ ] Hepatic / Tumor Immunology
- Conflict of Interest Statement (`None` or itemized disclosure): ________________________________________________
- Independence Confirmation:
  - [ ] Confirmed independent of BSPAI engineering/curation team
  - [ ] Potential conflict disclosed above
- Review Completion Date (`YYYY-MM-DD`): ________________________________________

### B. Evidence Package Verification Checklist (Mark What Was Actually Inspected)
- [ ] `docs/task_10d_86_hcc_final_biological_validation_and_human_review.md` (`5/8/5/3/0`, `HN1` exclusion)
- [ ] `docs/task_10d_73_hcc_marker_panel_v1.md` & `docs/task_10d_73_hcc_validation_criteria.md`
- [ ] `docs/task_10d_115_hcc_gse149614_reference_reproduction.md` (`GSE149614` hashes, site slices, `T/NK res.3`, `GAP-IR-03`)
- [ ] `docs/task_10d_108_*` (AI-Assisted Reassessment, Claim Matrix, Remaining Validation Gaps)
- [ ] `docs/task_10d_103_hcc_human_review_questionnaire.md` & completed `docs/task_10d_103_hcc_reviewer_response_template.md` (`Items 1–11`)
- Items unavailable / not reviewed: ________________________________________________

### C. Executive Scientific Decisions (Select Exactly One Per Question)
1. **Bounded Current Biological Classification (`PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING`):**
   - [ ] Endorse bounded broad-lineage wording as written (`5` broad-lineage, `8` partially supported, `5` ambiguous, `3` not assessable)
   - [ ] Endorse only with specified cluster/claim revisions (detail in Section D)
   - [ ] Downgrade / reject classification (detail in Section D)
   - [ ] Cannot assess — insufficient evidence
2. **Sufficiency of Reproduced `GSE149614` Reference Evidence (`Task 10D.115`) for Broad-Lineage Concordance (Item 7):**
   - [ ] Reproduced metrics support broad-lineage marker concordance only, subject to `GAP-IR-03` & `T/NK` limits
   - [ ] Insufficient even for broad-lineage marker concordance (explain in Section D)
   - [ ] Cannot assess — insufficient evidence
3. **Completed `Items 1–11` Attached via `task_10d_103_hcc_reviewer_response_template.md`:**
   - [ ] Yes   [ ] No (explain missing items in Section D)

### D. Written Rationale, Required Conditions & Signature
- **Scientific Rationale & Supporting Citations:**

- **Essential Preconditions Before Upgrading `T/NK` Subtypes, `C17–C20` Malignancy Claims, or HCC Feature Readiness (`review_required`):**

- **Signature / Electronic Attestation:** _______________________________  **Date (`YYYY-MM-DD`):** _____________
