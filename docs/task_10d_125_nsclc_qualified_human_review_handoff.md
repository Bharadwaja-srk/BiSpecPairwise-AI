# Task 10D.125 — NSCLC (`GSE131907`) Qualified Human Scientific Review Handoff Package

**Dataset Under Review:** Non-Small Cell Lung Cancer (NSCLC) — GEO `GSE131907` (Kim et al., *Nature Communications* 2020, DOI `10.1038/s41467-020-16164-1`)  
**Preserved Biological Validation Decision:** **`NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED`**  
**Preserved Human Review Status:** **`HUMAN SCIENTIFIC REVIEW PENDING`**  
**Package Role:** Concise reviewer-ready onboarding brief, verification inventory, post-`10D.111` update index (`Task 10D.100` & `Task 10D.114`), documentation standard, and blank executive decision form. **Does not duplicate existing questionnaires (`Questionnaire v2`), simulate review, modify source matrices/cluster labels, or approve pairwise training labels.**

---

## 1. Verified Existing Review Package Inventory & Post-`10D.111` Updates

All operative review documents below exist intact on disk, decode cleanly as UTF-8, and retain **`0` checked boxes** (`[x]`). Exact byte counts and SHA-256 checksums are recorded in [task_10d_125_handoff_verification.json](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_125_handoff_verification.json).

### 1.1 Operative Review Core (Do Not Duplicate — Read Together)

| Order | Verified Repository Path | Role & Status |
|---:|---|---|
| **1** | [task_10d_125_nsclc_qualified_human_review_handoff.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_125_nsclc_qualified_human_review_handoff.md) | **This handoff guide + blank sign-off form** (links operative `10D.111` package with post-`10D.111` `10D.100`/`10D.114` updates). |
| **2** | [task_10d_84_nsclc_final_biological_validation_decision.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_84_nsclc_final_biological_validation_decision.md) | **Authoritative decision anchor** (`208,505` cells, `29` clusters, `NOT BIOLOGICALLY VALIDATED`). |
| **3** | [task_10d_92_nsclc_human_review_addendum_v1.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_92_nsclc_human_review_addendum_v1.md) | **Operative index & limitations (§10–§11)** summarizing recovered full-gene matrices and the 6 consolidated limitations. |
| **4** | [task_10d_92_nsclc_human_review_questionnaire_v2.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_92_nsclc_human_review_questionnaire_v2.md) | **Authoritative operative questionnaire (`Items 1–11`)** — neutral prompts, **`0` preselected answers**. |
| **5** | [task_10d_89_nsclc_reviewer_response_template.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_89_nsclc_reviewer_response_template.md) | **Authoritative operative blank itemized response form (`Items 1–11`)** — **`0` checked boxes** (`100%` blank). |
| **6** | [task_10d_98_nsclc_remaining_evidence_gap_assessment.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_98_nsclc_remaining_evidence_gap_assessment.md), [task_10d_107_nsclc_scientific_evidence_reassessment.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_107_nsclc_scientific_evidence_reassessment.md), [task_10d_107_nsclc_claim_evidence_matrix.csv](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_107_nsclc_claim_evidence_matrix.csv), [task_10d_107_nsclc_remaining_validation_gaps.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_107_nsclc_remaining_validation_gaps.md) | **Independent AI-assisted reassessment, claim matrix, and gap register** (explicitly **not** qualified human review). |
| **7** | [task_10d_111_nsclc_human_review_package_implementation_report.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_111_nsclc_human_review_package_implementation_report.md) | **Task `10D.111` verification report** confirming `10D.89` v1 questionnaire supersession and path resolution. |

### 1.2 Post-`10D.111` Updates & Historical Boundary

- **Post-`10D.111` Update A — Remediated Candidate Panel v2 (`Task 10D.100`):** [task_10d_100_nsclc_marker_panel_remediation_report.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_100_nsclc_marker_panel_remediation_report.md), [task_10d_100_nsclc_marker_panel_v2.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_100_nsclc_marker_panel_v2.md), and [task_10d_100_nsclc_marker_reconciliation.csv](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_100_nsclc_marker_reconciliation.csv) reconcile the defective `52`-vs-`123` legacy token inventory into an **`18`-gene provisional core** (`18/18` in full-gene matrices, `12/18` in `2,000`-HVG `nsclc.h5ad`), fix `AGER`/`RTKN2`, leave `FCER2`/`HDH` `UNRESOLVED`, and reject composite `S100A8/A9`. **Not yet cleared for `C1–C3` screening.**
- **Post-`10D.111` Update B — GEO-Verified `58/44` Patient Crosswalk (`Task 10D.114`):** [task_10d_114_nsclc_patient_level_scientific_validation.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_114_nsclc_patient_level_scientific_validation.md) and [task_10d_114_nsclc_patient_crosswalk.csv](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_114_nsclc_patient_crosswalk.csv) persist the `58`-GSM / `44`-patient GEO crosswalk (`0` origin mismatches; `22/22` agreement with `nsclc_v2/specimen_patient_crosswalk.csv`), close `GAP-PV-01` and `GAP-ES-01` (~25 s streamed 27-gene probe, ~117 MiB peak), and clarify that **`9` clusters exceed `60%` single-patient share** while **`8` meet the strict conjunctive `<3` patients `>=20` cells flag** (Cluster `23` at `82.3%` `P1006` has `3` patients `>=20` cells). Note: [task_10d_89_nsclc_reviewer_response_template.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_89_nsclc_reviewer_response_template.md) §Scope still contains the pre-`10D.114` statement (*"only 22/58 persisted"*); that template is preserved untouched and superseded on crosswalk persistence by `Task 10D.114`.
- **Historical Superseded Questionnaire (Preserve Intact, Do Not Score):** [task_10d_89_nsclc_human_review_questionnaire.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_89_nsclc_human_review_questionnaire.md) is explicitly marked `HISTORICAL RECORD — SUPERSEDED`.

---

## 2. Qualified Reviewer Requirements

Review must be conducted by an independent specialist (or panel) who did **not** author BSPAI pipelines, clustering, or AI assessments:

| Required Expertise Domain | Specific Competencies Required |
|---|---|
| **Thoracic Pathology / Lung Oncology** | Distinguishing NSCLC (`LUAD`/`LUSC`) parenchymal/epithelial states from non-malignant `nLung` epithelium (`AT1` `AGER`/`RTKN2`, `AT2` `SFTPC`), normal/metastatic lymph node (`nLN`/`mLN`), pleural effusion (`PE`), brain metastasis (`mBrain`), and tumor-microenvironment stromal/immune compartments without inferring malignancy from RNA alone. |
| **Single-Cell Transcriptomics & Preprocessing** | `10x` scRNA-seq raw UMI count vs `normalize_total(1e4)+log1p` vs HVG-subset PCA scaling (`2,000`-HVG gene loss), cross-origin batch/dissociation effects across `7` `Sample_Origin` categories, patient-level pseudo-replication (`14` patients have paired samples), and thresholded marker-screening design (`C1–C8`). |
| **Tumor Immunology** | Evaluating `T`/`NK`/`B`/plasma/myeloid lineage specificity across `18` candidate markers (`CD2/3D/3E/3G/TRAC`, `MS4A1/CD79A/79B`, `MZB1/JCHAIN`, `CD14/TYROBP`) where subsets/states remain unresolved. |

---

## 3. Concise Summary of Unresolved Scientific Questions

Full open-ended prompts remain in [task_10d_92_nsclc_human_review_questionnaire_v2.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_92_nsclc_human_review_questionnaire_v2.md) (`Items 1–11`). Key unresolved questions requiring human scientific adjudication:

1. **Panel Approval Before `C1–C3` (`Task 10D.100`):** Are the `18` provisional core markers, corrected `AGER`/`RTKN2` definitions, and exclusion of `FCER2`/`HDH`/`S100A8/A9` appropriate and sufficient to authorize bounded full-gene screening, or must additional lineage/exclusion markers be curated first?
2. **Cluster Validation Block (`C1–C8`):** With `123` legacy screening rows `NOT_RUN` and all `29` Leiden clusters unvalidated against biological markers, which descriptive same-study author-annotation statements remain acceptable vs requiring replacement?
3. **Patient & Origin Confounding (`C4` & `C5`):** How should the `8` strict (or `9` `>60%`-share) single-patient-dominated clusters across `mBrain`/`PE`/`nLN` and the `14` paired-sample patients be modeled to separate anatomical origin and dissociation-protocol effects from patient-specific artifact?
4. **Independent External Reference Gap (`C7`):** `0` external NSCLC scRNA-seq cohorts have been compared locally. Which external human lung/NSCLC atlas is suitable, and what overlapping-`GSE131907` exclusion and gene/batch harmonization rules are required?
5. **Downstream Feature & Label Limits:** Even with numeric completion (`8/8` pairs in `nsclc_feature_store_v2.json`), `tLung` TME expression is not tumor-cell malignancy, and **`0` approved clinical pairwise labels/endpoints** exist ([task_10d_123_pairwise_endpoint_and_label_decision_package.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_123_pairwise_endpoint_and_label_decision_package.md)).

---

## 4. Evidence References & Reproducibility Information

- **Primary GEO & Publication:** NCBI GEO [`GSE131907`](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE131907); Kim et al., *Nature Communications* 2020 (`DOI: 10.1038/s41467-020-16164-1`), `58` GSM samples (`GSM3827114`–`GSM3827171`), `44` patients, `7` `Sample_Origin` compartments (`nLung`, `tLung`, `nLN`, `mBrain`, `mLN`, `PE`, `tL/B`).
- **Staged Local Matrices (Read-Only):** `data/processed/nsclc_raw.h5ad` (`208,506 × 29,634`), `data/processed/nsclc.stage_filtered.h5ad` (`208,505 × 27,578` `int32` UMI), `data/processed/nsclc.h5ad` (`208,505 × 2,000` scaled HVGs), `data/processed/experiments/clustering_v1/nsclc_clusters_v1.csv.gz`, and [task_10d_114_nsclc_patient_crosswalk.csv](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_114_nsclc_patient_crosswalk.csv).
- **Reproducible Verification Commands:**
  ```powershell
  python scripts\task_10d_114\verify_outputs.py
  python -m pytest scripts\task_10d_114\test_pipeline_outputs.py -q
  python scripts\task_10d_125\verify_human_review_handoff.py
  ```

---

## 5. Governance Standard: Documenting Identity, Qualifications, COI, Rationale & Final Decision

Before any submitted review alters project status from `HUMAN SCIENTIFIC REVIEW PENDING`:
1. **Reviewer Identity & Qualifications:** Record full legal/professional name (or institutional panel identifier), primary affiliation, ORCID/academic identifier (if provided), relevant terminal degrees/specialty credentials covering Thoracic/Lung Biology and scRNA-seq, and exact ISO review date (`YYYY-MM-DD`).
2. **Conflict of Interest (COI) Disclosure:** Explicitly declare any financial, advisory, authorship, data-ownership, or project-team relationship to BSPAI or `GSE131907`/`Kim et al.` authors (`None declared` vs itemized conflict). Reviewers with direct pipeline implementation conflicts cannot serve as sole independent sign-off.
3. **Rationale & Evidence Traceability:** Cite exact document names, file versions/hashes, and cluster/gene/patient observations supporting every selection (`Cannot assess — insufficient evidence` is explicitly encouraged wherever data are absent; never edit or smooth reviewer prose).
4. **Final Decision & Preservation:** Archive signed forms immutably; a biological-validation review never authorizes clinical endpoints (`G2`), pairwise labels (`G3`), or XGBoost training (`G10`) by itself.

---

## 6. Blank NSCLC Reviewer Decision Form (Summary Sign-Off — Pair With `10D.89` Template `Items 1–11`)

> **Instructions:** Do **not** alter pre-existing files unless returning your completed review copy. Complete [task_10d_89_nsclc_reviewer_response_template.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_89_nsclc_reviewer_response_template.md) (`Items 1–11`) **and** this executive sign-off form (which captures `Task 10D.100` / `10D.114` updates). Zero options are preselected.

### A. Reviewer Identity, Qualifications & Conflicts of Interest
- Reviewer Full Name & Credentials: ________________________________________________
- Institution / Department / Role: ________________________________________________
- ORCID or Professional Identifier *(optional)*: ____________________________________
- Qualifying Expertise Domains (check all applicable — leave blank until reviewer checks):
  - [ ] Thoracic Pathology / NSCLC Biology
  - [ ] Single-Cell Transcriptomics & Computational Genomics
  - [ ] Tumor / Pulmonary Immunology
  - [ ] Biostatistics / Clinical Biomarkers
- Conflict of Interest Statement (`None` or itemized disclosure): ________________________________________________
- Independence Confirmation (`[ ] Independent of BSPAI engineering/curation team`):
  - [ ] Confirmed independent
  - [ ] Potential conflict disclosed above
- Review Completion Date (`YYYY-MM-DD`): ________________________________________

### B. Evidence Package Verification Checklist (Mark What Was Actually Inspected)
- [ ] `docs/task_10d_84_nsclc_final_biological_validation_decision.md` & `docs/task_10d_92_nsclc_human_review_addendum_v1.md`
- [ ] `docs/task_10d_92_nsclc_human_review_questionnaire_v2.md` & completed `docs/task_10d_89_nsclc_reviewer_response_template.md` (`Items 1–11`)
- [ ] `docs/task_10d_98_*` & `docs/task_10d_107_*` (Gap Assessment, Reassessment, Claim Matrix)
- [ ] `docs/task_10d_100_*` (Remediated `18`-Gene Marker Panel v2)
- [ ] `docs/task_10d_114_*` (`58`-Sample / `44`-Patient GEO Crosswalk & Patient-Concentration Audit)
- Items unavailable / not reviewed: ________________________________________________

### C. Executive Scientific Decisions (Select Exactly One Per Question)
1. **Bounded Current Biological Decision (`NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED`):**
   - [ ] Endorse as appropriately bounded (`NOT BIOLOGICALLY VALIDATED`)
   - [ ] Endorse with specified wording revisions (state in Section D)
   - [ ] Reject / propose alternative classification (state evidence in Section D)
   - [ ] Cannot assess — insufficient evidence
2. **Authorization Posture for Next-Step `Task 10D.100` (`18`-Marker Panel) Bounded Full-Gene Screening (`C1–C3`):**
   - [ ] Recommend proceeding with `18`-marker panel after stated additions/fixes
   - [ ] Do not approve `18`-marker panel without panel expansion/revision
   - [ ] Cannot assess — insufficient evidence
3. **Completed `Items 1–11` Attached via `task_10d_89_nsclc_reviewer_response_template.md`:**
   - [ ] Yes   [ ] No (explain missing items in Section D)

### D. Written Rationale, Required Conditions & Signature
- **Scientific Rationale & Supporting Citations:**

- **Essential Preconditions Before Any Biological Upgrade or Clinical Feature Use:**

- **Signature / Electronic Attestation:** _______________________________  **Date (`YYYY-MM-DD`):** _____________
