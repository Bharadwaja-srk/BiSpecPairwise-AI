# Task 10D.40 — Analysis Suitability Matrix

Assessment date: 2026-12-06

Decision terms:
- **ACCEPTED** — current local evidence supports the specified analysis under the stated unit and inputs.
- **ACCEPTED WITH LIMITATIONS** — usable for a narrow, explicitly described analysis with known constraints.
- **REVIEW REQUIRED** — potentially feasible, but unresolved provenance, metadata, population or scale questions block responsible interpretation.
- **REJECTED** — current data cannot support the stated analysis as specified; a different, explicitly justified data source or objective would be required.

This table rates current BSPAI artifacts, not all possible future data from the same studies.

| Dataset | Descriptive expression | Same-cell co-expression | Tumor vs normal comparison | Cell-type-specific analysis | Target-pair biological analysis | Clinical outcome prediction |
|---|---|---|---|---|---|---|
| NSCLC — GSE131907 | **ACCEPTED WITH LIMITATIONS** — 11 tumor-bearing source patients in v2; tLung mixed TME, patient-level values. | **ACCEPTED WITH LIMITATIONS** — persisted same-cell double-positive fraction for tLung cells; threshold is log1p expression > 0, no named cell type implied. | **ACCEPTED WITH LIMITATIONS** — 10 matched tumor/distant-normal patient pairs plus one tumor-only and one normal-only person; use paired patient-level summaries and state distant normal is not healthy donor. | **REVIEW REQUIRED** — original cell annotations exist, but v2 deliberately does not use unvalidated lineage labels and no malignant-cell selector is asserted. | **ACCEPTED WITH LIMITATIONS** — expression/co-expression of the eight feature-store pairs only, not antibody compatibility, target engagement, safety or efficacy. | **REJECTED** — zero accepted labels/comparisons and no common clinical endpoint. |
| HCC — GSE156625 | **ACCEPTED WITH LIMITATIONS** — patientno-level all-cell expression, 14 HCC groups; cell-weighting and lineage mixtures must be stated. | **REVIEW REQUIRED** — not exposed in the patient-level API; legacy pair features depend on selected clusters and do not provide validated patient-level same-cell co-expression. | **ACCEPTED WITH LIMITATIONS** — 14 patient-matched tumor/adjacent-normal groups; adjacent normal is not healthy donor and T tissue does not make every cell malignant. | **ACCEPTED WITH LIMITATIONS** — original-study 29 broad marker-supported lineages map locally; use broad lineages only and avoid claiming malignant status from lineage. | **REVIEW REQUIRED** — candidate pair features and selected top clusters have variable patient coverage and target-dependent selection; per-patient missing pair exclusions remain. | **REJECTED** — zero accepted labels/comparisons; two eligible legacy groups tie at phase rank 2, and phase is not efficacy. |
| PDAC — GSE205013 | **REVIEW REQUIRED** — full matrices exist, but active local mappings lose patient/tissue/treatment annotation. | **REVIEW REQUIRED** — targets map in raw/full normalized feature table, but sample/treatment metadata and supported cell masks are unavailable in active objects. | **REJECTED** — no normal-pancreas or matched normal-tissue reference is staged. | **REVIEW REQUIRED** — source article annotations are not mapped to local processed cells. | **REVIEW REQUIRED** — current feature store absent; primary and liver-metastatic, treated and untreated contexts cannot be collapsed. | **REJECTED** — no accepted label, endpoint or feature-linked independent outcome cohort. |
| HNSCC — GSE164690 | **REVIEW REQUIRED** — raw count objects exist but local cell count differs from published cohort and processing/fraction mappings need reconciliation. | **REVIEW REQUIRED** — tumor fractions exist, but local GSM-to-case-to-fraction mapping and normalized full-gene representation must be validated first. | **REJECTED** — PBL is a blood comparator, not normal head-and-neck tissue; no normal organ reference is staged. | **REVIEW REQUIRED** — original marker annotations and InferCNV methods exist, but local 27 Leiden IDs have not been mapped to those identities. | **REVIEW REQUIRED** — current values use count scale against log feature definitions, fraction masking is unverified and no v2 store exists. | **REJECTED** — no accepted endpoint, label or comparison; no independent outcome-linked evaluation data. |

## Conditions attached to accepted or limited analyses

### NSCLC

- Restrict current expression estimand to the exact versioned v2 artifact and recorded tLung/nLung masks.
- For tumor-versus-distant-normal analyses, use only the ten source-matched patient pairs for paired inference; report unmatched samples separately or exclude them by protocol.
- Treat patient, not cell, as the independent unit. Do not interpret tLung activity as malignant-epithelial expression.
- The current API exposes stored values and does not calculate inferential statistics.

### HCC

- Use patientno to identify 14 HCC biological groups; do not use 58 specimen-level patient_id values as independent patients.
- Separate tumor T, matched adjacent N and healthy donor HN1. Do not pool HN1 into matched normal.
- Use source-supported broad lineage names only; a hepatocyte or epithelial annotation does not establish malignant status.
- Retain ten pair-patient exclusions and disclose cell-weighted versus equal-patient aggregation rules.

### PDAC

- First restore a source-backed sample/patient/site/treatment crosswalk and preserve all-cell QC provenance.
- Identify whether each matrix member is primary tumor or liver metastasis, pre- or post-chemotherapy and a patient-level biological replicate.
- Do not call the three preprocessing batches biological batches or use them as sample groups.
- No normal-pancreas contrast is supported from current files.

### HNSCC

- Reconcile local 151,680 raw / 143,441 filtered cells against the study summary of 134,606 cells and the exact source triplets and QC rules.
- Persist the 51-GSM → 18-HN case → PBL/CD45+/CD45− crosswalk. Do not treat sorting fraction as a cell type.
- Exclude PBL from tumor expression features unless explicitly analyzing blood as a separate compartment.
- Reconstruct a documented full-gene log-normalized expression layer from counts only after the cell barcode discrepancy and filters are resolved.
- Do not calculate safety_score from PBL or any other cancer’s tissue.

## Separate supervised objective

All four clinical prediction cells are REJECTED under current evidence. The 10D.37B review preserved labels as null and statuses pending/rejected; this matrix does not change them. Expression abundance, target coverage, co-expression, annotations, tissue contrasts, tumor stage, clinical development phase, regulatory approval, study status and discontinuation are distinct evidence types. None is a valid outcome label by itself.
