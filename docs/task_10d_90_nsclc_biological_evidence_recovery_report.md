# Task 10D.90 — NSCLC Biological Evidence Recovery Report

**Audit date:** 2026-12-07  
**Dataset:** NSCLC, GEO `GSE131907` — Kim et al., *Nature Communications* 2020 (DOI: `10.1038/s41467-020-16164-1`; PMID: `32385277`)  
**Previous biological validation decision (UNCHANGED):** `NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED`  
**Human scientific review status (UNCHANGED):** `HUMAN SCIENTIFIC REVIEW PENDING`

---

## 1. Executive Summary

This read-only investigation assessed whether missing biological evidence for the 29 canonical NSCLC Leiden clusters (`208,505` cells × `2,000` HVGs in `data/processed/nsclc.h5ad`) can be recovered from existing local artifacts, source GEO metadata, and authoritative references without rewriting canonical data or exceeding host memory bounds.

**Key recovery findings:**
1. **Local raw-count gene availability is recovered (no multi-GB `.txt.gz` rebuild needed):** Although `nsclc.h5ad` (2,000 scaled HVGs) lacks `39` of the `122` unique Section-2 markers in `docs/task_10d_78_nsclc_marker_panel_v1.md` (including `CD3D`, `CD3E`, `CD3G`, `TRAC`, `CD2`, `CD4`, `IL7R`, `NKG7`, `CD68`, `EGFR`, `KRAS`, `TP53`), **all 38 valid HVG-dropped markers** (every gene except non-HGNC symbol `HDH`; `HDC` is present) **already exist locally in integer raw UMI CSR matrices**: `data/processed/nsclc_raw.h5ad` (`208,506 × 29,634`), `data/processed/nsclc.stage_qc.h5ad` (`208,506 × 29,634`), and `data/processed/nsclc.stage_filtered.h5ad` (`208,505 × 27,578`, missing only `HTR1B` [`1` UMI total across all cells] and `HDH`, and matching `nsclc.h5ad` cell IDs, cell order, `Sample`, `Sample_Origin`, `Cell_type*`, and `total_counts` 100%).
2. **Full 58-sample / 44-patient GEO crosswalk is recovered and verified:** Official NCBI GEO `GSE131907` sample metadata (`GSM3827114`–`GSM3827171`) resolves **58/58** canonical `Sample` aliases to **44 unique patient IDs** (`14` two-sample patients, `30` single-sample patients, `0` mismatches with the 22-sample `nsclc_v2` crosswalk or local `Sample_Origin`, `0` inferred IDs). Applying this verified map read-only reveals that **9 of 29 clusters (`11, 12, 17, 18, 19, 21, 23, 24, 25`) are heavily single-patient concentrated (`82.3%`–`100.0%` from one patient)**, and GEO protocols confirm **4 distinct tissue dissociation methods** across origins.
3. **Critical provenance & panel defects identified:** Prior reports (`Task 10D.77`/`10D.78`) misattributed `GSE131907` to Lambrechts et al. (*Nat Med* 2018) instead of **Kim et al. (*Nat Commun* 2020)**, mislabeled/misindexed multiple candidate references (`GSE127465`, `GSE135893`, `GSE122960`, `GSE149655`), and drafted a defective `marker_panel_v1.md` containing a false `52`-symbol count (`122` unique Section-2 / `123` all-table tokens), `0` of `14` claimed RP/AC/CTD loci, non-existent `HDH`, misannotated `FCER2`/`AGER`, and wrong Ensembl IDs.
4. **Validation boundary remains unchanged:** Because formal marker screening (`C1`–`C3`) was not executed on the defective unreviewed panel, host available RAM is **`0.82 GiB` (`94%` load)** below the `1.0 GB` safety floor, **0** independent NSCLC reference datasets are downloaded/compared locally (`C7` unavailable), and no qualified human review response exists, **Task 10D.84's decision remains unchanged**.

Detailed tables for every artifact, gene, sample, cluster, and reference are documented in [task_10d_90_nsclc_evidence_inventory.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_90_nsclc_evidence_inventory.md).

---

## 2. Existing Evidence Reviewed (Tasks 10D.77–10D.84 & Local Pipeline Lineage)

- **Tasks 10D.77–10D.84:** Task 10D.77 established computational clustering reproducibility (`ARI = 1.000` same-seed, `0.679` seed stability, `0.736` alternate-backend, `0.192` subsample stability) and descriptive correspondence with same-study author annotations. Task 10D.78 claimed a full-gene reconstruction (`NSCLC_raw_counts_208505x29634.h5ad`), which Task 10D.79 showed was absent on disk; Task 10D.79's own CSC reconstruction attempt stopped safely at `8,000` genes (`FAILED_OR_INCOMPLETE`, `MemoryError` <1 GB RAM), leaving a diagnostic partial file (`.NSCLC_raw_counts_20261206T214046Z_e4564f2d.partial.h5ad`, `144.4 MB`, preserved untouched) and marking all `29` clusters `Not assessable` (`123` marker rows `NOT_RUN`). Task 10D.83 compiled the human-review package (`HUMAN SCIENTIFIC REVIEW PENDING`), and Task 10D.84 issued `NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED`.
- **Previously overlooked intermediate local H5AD lineage (`data/processed/`):** Direct HDF5/AnnData inspection confirmed that the original pipeline (`nsclc-parse/1.0`, `pipeline.py`) retained full-gene raw-count CSR checkpoints alongside the scaled HVG output:
  1. `data/processed/nsclc_raw.h5ad` (`208,506 × 29,634`, CSR `int32`, `nnz = 331,860,266`, `2.68 GB`).
  2. `data/processed/nsclc.stage_qc.h5ad` (`208,506 × 29,634`, CSR `int32`, `2.69 GB`) — identical count matrix plus cell/gene QC metrics.
  3. `data/processed/nsclc.stage_filtered.h5ad` (`208,505 × 27,578`, CSR `int32`, `nnz = 331,856,673`, `2.69 GB`) — post-QC matrix matching `nsclc.h5ad` cell IDs and row order **1-to-1** after dropping 1 cell (`GGGTCTGTCATAGCAC_NS_03`) and 2,056 ultra-rare genes (`< min_cells`, including `HTR1B`).
  4. `data/processed/nsclc.stage_hvg.h5ad` (`208,505 × 2,000`, CSR `float32`, `log1p(CP10k)`, `180 MB`) — pre-scaling normalized HVG matrix.
  5. `data/processed/nsclc.h5ad` (`208,505 × 2,000`, dense `float64`, scaled/clipped, `3.48 GB`) — clustering input only; unsuitable for marker detection.
  6. `data/processed/nsclc_feat.h5ad` (`88,144 × 29,634`, CSR `int32`) & `data/processed/nsclc_v2/nsclc_log1p_norm.h5ad` (`88,144 × 29,634`, CSR `float32`) — restricted to the 22 `tLung + nLung` samples (`42.3%` of cells).

---

## 3. Missing Marker Evidence & Resource Assessment

- **Cannot recover from 2,000-HVG `nsclc.h5ad`:** Of `122` unique Section-2 tokens in `docs/task_10d_78_nsclc_marker_panel_v1.md`, **only 83 (`68.0%`)** exist in `nsclc.h5ad`; **39 (`32.0%`)** are absent, completely eliminating pan-T (`CD3D`, `CD3E`, `CD3G`, `TRAC`, `CD2`), core CD4/naive-T (`CD4`, `IL7R`, `LEF1`, `TCF7`), NK (`NKG7`), pan-myeloid (`CD68`, `C1QA`, `C1QB`, `TYROBP`), plasma (`SDC1`, `XBP1`), fibroblast/myofibroblast (`PDGFRA`, `TPM1`), GC/follicular B (`BCL6`, `BANK1`), AT1 (`PDPN`), airway/ciliated (`TP63`, `DNAH5`, `CFAP161`), microglia (`TMEM119`, `P2RY12`), and driver (`EGFR`, `KRAS`, `TP53`, `MET`, `ERBB2`, `ALK`) markers.
- **Recoverable locally from existing CSR raw-count H5ADs:**
  - `data/processed/nsclc_raw.h5ad` (`29,634` genes) contains **121 / 122** unique Section-2 tokens (**all 38 valid HVG-dropped markers**, including `HTR1B`), lacking only `HDH` (which is not an HGNC symbol in the raw matrix; Mast cell `HDC` is present).
  - `data/processed/nsclc.stage_filtered.h5ad` (`27,578` genes) contains **120 / 122** unique Section-2 tokens (`all 37 valid HVG-dropped markers except HTR1B`, which had only `1` UMI in `1` cell out of `208,506` in `stage_qc`) in **exact canonical cell alignment** (`208,505/208,505` cells).
  - Read-only HDF5 spot checks verified exact integer UMI equality between `nsclc_raw.h5ad` / `nsclc.stage_filtered.h5ad`, `nsclc.h5ad` `obs['total_counts']`, and `GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz`.
- **Resource assessment & why no expensive operation was launched:** Host telemetry recorded `15.64 GiB` total RAM, **`0.82 GiB` available (`94%` load)**, and `74.72 GiB` free disk. Because available RAM is below the `1.0 GB` safety guard, rebuilding a full `208,505 × 29,634` H5AD is unsafe and redundant. Once a panel is scientifically corrected and approved, bounded row-chunked CSR streaming (`~5,000` rows/chunk, `<100 MB` RAM) directly over `data/processed/nsclc.stage_filtered.h5ad` (or `nsclc_raw.h5ad` excluding `GGGTCTGTCATAGCAC_NS_03`) for **only** the approved marker columns avoids creating another multi-GB intermediate file altogether.
- **Panel defect gate:** `docs/task_10d_78_nsclc_marker_panel_v1.md` requires scientific re-curation before running `C1`–`C3` due to the `52` vs `122`/`123` count mismatch, `0` vs `14` claimed RP/AC/CTD loci, invalid `HDH`, misdescribed `FCER2`/`AGER`, and wrong Ensembl IDs (`CD3D`, `CD3E`, `CD4`, `EGFR`, `TP53`, `EPCAM`).

---

## 4. Patient and Sample Audit (58 Samples / 44 Patients)

- **Crosswalk recovery:** Querying official NCBI GEO `GSE131907` sample records (`GSM3827114`–`GSM3827171`) verified `!Sample_characteristics_ch1 = patient id: Pxxxx` for **all 58/58 samples** (`44` unique patients), reconciling **100%** with local `Sample`, `Sample_Origin`, cell counts (`208,505` canonical / `208,506` raw), and the existing 22-row `specimen_patient_crosswalk.csv`. No missing patient IDs were inferred.
- **Non-independence & suffix hazards:** `14` patients contribute `2` samples (`P0006, P0008, P0009, P0018, P0019, P0020, P0028, P0030, P0031, P0034` [`nLung+tLung`]; `P1006` [`tL/B+PE`]; `P1011, P1012, P1013` [`mLN+PE`]) and `30` contribute `1` sample. Sample suffixes do *not* map uniquely across origins (`06` is `P0006`, `P1006`, and `P3006`).
- **Cluster-level patient concentration impact (new finding):** Evaluating the verified 44-patient map against the unchanged 29 Leiden clusters shows:
  - **9 clusters fail patient independence/concentration (`>60%` single patient):** Clusters **21** (`100.0%` `P3017`, `mBrain`), **25** (`100.0%` `P1051`, `mLN`), **11** (`99.9%` `P3007`, `mBrain`), **12** (`99.9%` `P1028`, `tL/B`), **18** (`99.9%` `P3003`, `mBrain`), **24** (`99.8%` `P3013`, `mBrain`), **17** (`99.6%` `P3012`, `mBrain`), **19** (`99.3%` `P0034`, `tLung`), and **23** (`82.3%` `P1006`, `tL/B`+`PE`). Eight of these nine have only `1` patient with `≥20` cells (failing `C4`).
  - **18 clusters** (`0–10, 13, 14, 16, 20, 22, 26, 27`) span `11`–`42` patients with `≥20` cells and `max patient share 8.3%–32.7%`; Clusters **15** (`PE 87.8%`, `9` patients `≥20` cells, max `P1064` `44.9%`) and **28** (`mBrain 100%`, `6` patients `≥20` cells, max `P3016` `54.6%`) are multi-patient despite single-origin dominance (`C5`).
  - **Protocol confounding:** Official GEO protocols document 4 distinct tissue dissociation methods (`nLung/tLung` Miltenyi kit vs `LN/EBUS/BRONCHO` Collagenase/Hyaluronidase vs `mBrain` Collagenase/Dispase1 vs `PE` 300g spin), directly complicating `C5` origin adjudication.

---

## 5. Independent Reference Investigation

Authoritative external references were identified and verified (accession, publication, DOI, tissue composition, metadata, annotations, local status), while correcting misattributions in Tasks 10D.77 and 10D.78:

1. **Primary dataset correction:** `GSE131907` is **Kim et al., *Nature Communications* 2020** (DOI `10.1038/s41467-020-16164-1`), not Lambrechts et al. (*Nat Med* 2018).
2. **Verified independent NSCLC tumor + normal references (none downloaded/processed locally):**
   - **Lambrechts et al., *Nature Medicine* 2018** (`E-MTAB-6149`, `E-MTAB-6653`; DOI `10.1038/s41591-018-0096-5`) — 52,698 discovery + 40,250 validation cells, 52 stromal/immune/epithelial subtypes; genuinely independent cohort.
   - **Zilionis et al., *Immunity* 2019** (`GSE127465`; DOI `10.1016/j.immuni.2019.03.009`) — 7 NSCLC patients (tumor + blood) + mouse models, 25 TIM/immune states (misnamed "Han et al." in Task 10D.78).
   - **Leader et al., *Cancer Cell* 2021** (`GSE154826`; DOI `10.1016/j.ccell.2021.10.009`) — 361,929 cells from 35 early-stage NSCLC lesions (scRNA-seq + CITE-seq + TCR-seq).
   - **Bischoff et al., *Oncogene* 2021** (DOI `10.1038/s41388-021-02054-3`; Code Ocean `10.24433/CO.0121060`) — human LUAD tumor + normal lung controls.
   - **Travaglini et al., *Nature* 2020** (Synapse `syn21041850`; DOI `10.1038/s41586-020-2922-4`) — ~75,000 healthy lung + blood cells, 58 cell types (normal reference only; misattributed to `GSE135893`/`GSE122960` in Task 10D.78).
   - **Salcher et al., *Cancer Cell* 2022 (LuCA)** (DOI `10.1016/j.ccell.2022.10.008`, >1.2M cells / 309 patients) & **Sikkema et al., *Nature Medicine* 2023 (HLCA)** (DOI `10.1038/s41591-023-02327-2`) — **must exclude `GSE131907`** from LuCA before any independent `C7` evaluation.
3. **Excluded/misattributed Task 10D.78 accessions:** `GSE135893` (Habermann 2020 fibrosis), `GSE122960` (Reyfman 2019 fibrosis, DOI `10.1164/rccm.201712-2410OC`), and `GSE149655` (Dundar 2020 *Cell Stem Cell* KRAS lung organoids, DOI `10.1016/j.stem.2020.07.022`).
4. **Discovery vs. comparison:** This task completed **reference discovery only**; **0** external datasets were downloaded, harmonized, or compared (`C7` remains `UNASSESSABLE`).

---

## 6. Evidence Recovery Assessment

| Evidence Gap | Classification | Basis & Evidence |
|---|---|---|
| **Sample-to-patient mapping (`58/58` samples, `44` patients)** | **Recovered and verified** | Official NCBI GEO `GSM3827114`–`GSM3827171` metadata reconciled 100% against `nsclc.h5ad`, `nsclc_raw.h5ad`, and 22-row `specimen_patient_crosswalk.csv`; per-cluster 44-patient counts established. |
| **Primary study identity & GEO extraction protocol metadata** | **Recovered and verified** | Verified `GSE131907` = Kim et al. (*Nat Commun* 2020, DOI `10.1038/s41467-020-16164-1`), correcting Lambrechts 2018 misattribution; verified 4 tissue-specific dissociation protocols. |
| **Raw-count matrix availability (`38` HVG-dropped panel markers)** | **Recovered and verified** | `nsclc_raw.h5ad` (`208,506 × 29,634`) and `nsclc.stage_filtered.h5ad` (`208,505 × 27,578`, exact canonical cell alignment) already exist locally with verified integer UMI counts covering 121/122 (`120/122` filtered) Sec-2 markers. |
| **Candidate independent NSCLC reference catalog** | **Partially recovered** | Authoritative accessions, DOIs, tissues, and `GSE131907` overlap rules verified for 6 candidate references (correcting Task 10D.78 errors), but none are downloaded or processed locally. |
| **Pre-scaling normalized HVG matrix (`nsclc.stage_hvg.h5ad`)** | **Partially recovered** | Exists locally (`208,505 × 2,000` `log1p(CP10k)`), recovering non-scaled values for `83/122` HVG markers, but still omits `39` non-HVG markers. |
| **Per-cluster marker detection & co-detection (`C1`–`C3`, `C8`)** | **Unavailable** | Screening remains unexecuted (`NOT_RUN`); blocked by unresolved panel defects and `<1 GiB` host RAM guard (`0.82 GiB` free). |
| **Independent cohort concordance (`C7`)** | **Unavailable** | No external NSCLC reference matrix is staged locally; zero cross-study comparisons performed. |
| **Malignant cell identity proof (CNV / genotype)** | **Unavailable** | Same-study `Cell_subtype="Malignant cells"` relies on original publication inferCNV; 8 of 9 malignant/origin clusters (`11, 12, 17, 18, 19, 21, 24, 25`) are 99.3%–100.0% single-patient dominated. |
| **Marker panel v1 re-curation (`52` vs `122`/`123`, `HDH`, `FCER2`, `AGER`, Ensembl IDs)** | **Requires qualified human review** | Panel inventory, gene symbols/descriptions, and Ensembl IDs contain documented errors requiring expert correction before screening. |
| **C5 origin exceptions & biological interpretation** | **Requires qualified human review** | Adjudicating whether single-origin (`mBrain`, `PE`, `tL/B`, `mLN`) and single-patient clusters represent metastatic tumor biology vs dissociation/patient batch effects requires domain experts. |
| **Qualified human scientific review (`Task 10D.83`)** | **Requires qualified human review** | Still pending; no reviewer response exists in the repository (`HUMAN SCIENTIFIC REVIEW PENDING`). |

---

## 7. Final Decision & Interpretability Impact

- **Does recovered evidence materially improve NSCLC biological interpretability?** **Partially at the metadata/provenance level only — not at the biological validation level.** Recovering the 58-sample/44-patient GEO crosswalk materially changes technical interpretation by proving that **9 clusters (`11, 12, 17, 18, 19, 21, 23, 24, 25`) are single-patient dominated (`82.3%`–`100.0%`)** rather than cohort-replicated cell states, and proving that **integer raw UMI counts for 120–121 of 122 panel markers are already available locally** in `nsclc.stage_filtered.h5ad` / `nsclc_raw.h5ad`. However, because formal marker screening (`C1`–`C3`), corrected panel review, independent cohort concordance (`C7`), and qualified human review remain incomplete, the 29 clusters still lack biological validation.
- **Task 10D.84 decision (UNCHANGED):** **`NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED`**
- **Human review status (UNCHANGED):** **`HUMAN SCIENTIFIC REVIEW PENDING`**

---

## 8. Preservation & Verification Statement

- **Preservation compliance:** Canonical `data/processed/nsclc.h5ad`, `data/processed/nsclc_raw.h5ad`, `data/processed/nsclc.stage_filtered.h5ad`, `data/processed/nsclc_v2/specimen_patient_crosswalk.csv`, all 29 Leiden cluster assignments (`clustering_v1`), partial reconstruction outputs, HCC (`Task 10D.76`), HNSCC (`Task 10D.87`), PDAC boundaries, database state, and pre-existing worktree changes were preserved completely untouched. No synthetic labels, fabricated reviews, commits, or pushes were made.
- **Checks executed:** Read-only HDF5/AnnData alignment, spot UMI integer verification, 58/58 NCBI GEO metadata reconciliation, and per-cluster 44-patient cross-tabulation executed directly; no unit test suite was run because no code changed. `git diff --check` exited with code `0`.
- **Final `git status --short` (recorded):**

```text
 M frontend/src/App.css
 M frontend/src/App.tsx
?? "-files --others --exclude-standard"
?? build_fast.py
?? build_full.py
?? build_reconstruction_v2.py
?? build_subset.py
?? check_size.py
?? docs/task_10d_67_four_dataset_scientific_validation_report.md
?? docs/task_10d_68_biological_validation_initial_assessment.md
?? docs/task_10d_69_biological_validation_execution_plan.md
?? docs/task_10d_70_hcc_biological_validation_report.md
?? docs/task_10d_71_hcc_independent_validation_report.md
?? docs/task_10d_72_hcc_biological_evidence_audit.md
?? docs/task_10d_73_hcc_final_biological_validation_report.md
?? docs/task_10d_73_hcc_marker_panel_v1.md
?? docs/task_10d_73_hcc_validation_criteria.md
?? docs/task_10d_74_hcc_remaining_limitations_and_review_readiness.md
?? docs/task_10d_75_hcc_qualified_human_scientific_review.md
?? docs/task_10d_76_hcc_final_biological_validation_decision.md
?? docs/task_10d_77_nsclc_biological_validation_initial_assessment.md
?? docs/task_10d_78_nsclc_full_gene_reconstruction_report.md
?? docs/task_10d_78_nsclc_independent_reference_readiness.md
?? docs/task_10d_78_nsclc_marker_panel_v1.md
?? docs/task_10d_78_nsclc_validation_criteria_v1_1.md
?? docs/task_10d_79_nsclc_cluster_classifications.csv
?? docs/task_10d_79_nsclc_local_marker_screening_report.md
?? docs/task_10d_79_nsclc_marker_screening_summary.csv
?? docs/task_10d_79_nsclc_sample_origin_assessment.csv
?? docs/task_10d_83_nsclc_qualified_human_scientific_review.md
?? docs/task_10d_84_nsclc_final_biological_validation_decision.md
?? docs/task_10d_86_hcc_final_biological_validation_and_human_review.md
?? docs/task_10d_87_hnscc_evidence_provenance_inventory.md
?? docs/task_10d_87_hnscc_initial_biological_validation_report.md
?? docs/task_10d_87_hnscc_marker_panel_v1.md
?? docs/task_10d_87_hnscc_metadata_completeness.md
?? docs/task_10d_87_hnscc_validation_criteria_v1.md
?? docs/task_10d_88a_pairwise_training_data_availability_audit.md
?? docs/task_10d_89_nsclc_human_review_questionnaire.md
?? docs/task_10d_89_nsclc_human_review_readiness.md
?? docs/task_10d_89_nsclc_reviewer_response_template.md
?? docs/task_10d_90_nsclc_biological_evidence_recovery_report.md
?? docs/task_10d_90_nsclc_evidence_inventory.md
?? quick_test.py
?? "tash show --stat --include-untracked stash@{1}"
```
