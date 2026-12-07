# Task 10D.89 — NSCLC Human Review Readiness

**Prepared:** 2026-12-07  
**Review status:** HUMAN SCIENTIFIC REVIEW PENDING  
**Authoritative biological decision:** NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED

## 1. Purpose and scope

This document organizes the existing NSCLC evidence for a qualified human scientific reviewer. It is a review-preparation package, not a new biological validation, evidence-recovery exercise, or scientific approval. It does not represent that a reviewer has been contacted or that review has occurred. Task 10D.90 is independently addressing NSCLC biological evidence recovery; this package neither duplicates nor changes that work.

The authoritative decision remains the one in `docs/task_10d_84_nsclc_final_biological_validation_decision.md`. Neither that decision nor the pending human-review status is changed here.

## 2. Dataset and clustering overview

The existing reports identify the dataset as NSCLC GSE131907. The canonical AnnData artifact is reported as 208,505 cells × 2,000 highly variable genes (HVGs), with 58 `Sample` groups and 29 stored Leiden clusters. The source raw UMI table is reported as 208,506 cell identifiers and 29,634 genes. Task 10D.79 found every canonical cell ID in the raw input, plus one raw-only barcode (`GGGTCTGTCATAGCAC_NS_03`); the row orders differ and require explicit identifier joins.

The canonical expression matrix is described as scaled/log-normalized HVG data, not a full-gene raw-count matrix. The expected full-gene reconstruction artifact was not present at the later audit. The reconstruction run stopped below its 1 GiB RAM safety threshold after 8,000 genes. Its partial output is diagnostic and incomplete, not a valid marker-analysis input.

## 3. What the existing evidence supports

- A 29-cluster computational partition and the reported clustering metrics exist in the project evidence.
- Task 10D.79 reports that 208,505 cell records joined to the canonical artifact and source annotations by exact cell ID, with no reported order, sample-ID, or Leiden-label mismatches.
- Same-study author annotation and sample-origin distributions can be described as metadata. Task 10D.77 reported broad-lineage correspondence for 10 of 29 clusters; those labels come from the same study and cells.
- The computational result and the metadata join can be reviewed as computational/provenance evidence, subject to the limitations below.

These points do not establish a validated cell-type taxonomy or independent biological validation.

## 4. What remains unvalidated

- Marker-based biological assessment: the prior Task 10D.79 classification table records all 29 clusters as not assessable; the marker summary has 123 entries marked `NOT_RUN`.
- Independent reference concordance: candidate external references were not processed for direct comparison.
- Malignant-cell identity, cell-type identity, protein expression, functional activity, and clinical or therapeutic relevance.
- Patient-level recurrence or independence for the full cohort: the crosswalk maps only 22 of 58 `Sample` groups to 12 patient labels; 36 groups remain unmapped.
- Biological interpretation of sample-origin concentration flags. These are review prompts, not proof of artifact, malignancy, or identity.

## 5. Known technical and interpretive limitations

### Marker panel and expression input

The marker-panel document declares 52 markers, while the later inventory reports 143 table occurrences and 123 distinct tokens, including composite `S100A8/A9` alongside separate genes. This discrepancy is unresolved. The canonical 2,000-HVG matrix may not contain all markers required for the planned interpretation. No marker detection, normalized expression, distribution, co-detection, or patient-recurrence calculations were completed in Task 10D.79.

### Reconstruction and reproducibility

Task 10D.78 reported a completed full-gene reconstruction, but the later Task 10D.79 live artifact inspection did not find the expected final artifact. The reconstruction status records `FAILED_OR_INCOMPLETE`; the incomplete partial file must not be used as evidence. The reported clustering reproducibility is mixed: same-seed determinism ARI 1.000, seed stability ARI 0.679, alternate-backend ARI 0.736, silhouette 0.220, modularity 0.888, and subsample ARI 0.192. These values describe computational behavior, not biological identity; interpretation depends on the methods and resampling design in the cited source report.

### Patient and tissue context

Only part of the `Sample`-to-patient crosswalk is available. Per-cluster patient counts derived from that partial mapping are not full-cohort independent-patient counts. Twelve clusters have a reported >80% single-`Sample_Origin` flag; exceptions and biological meaning were not adjudicated. The seven source-origin categories include tumor, normal, lymph-node, brain-metastasis, and other labels that require source-context interpretation.

## 6. Computational clustering versus biological validation

Clustering partitions cells according to the chosen representation, graph construction, and algorithm. Computational stability or separation does not identify cell types. Same-study annotation agreement is descriptive corroboration from related data, not independent validation. Marker evidence, compatible external reference evidence, metadata provenance, and expert interpretation are needed before assigning biological identities. Tumor origin alone does not prove malignancy.

## 7. Why independent validation remains important

The local marker screen was not run, the proposed marker list is internally inconsistent, and the full-gene reconstruction needed for a defensible screen is absent. In addition, no compatible independent reference comparison has been completed. Therefore a reviewer cannot assess observed marker-expression results that do not exist. A reviewer can assess whether the current claims are appropriately limited and what evidence should be required next; definitive cluster-identity review should wait for valid marker results and compatible independent evidence.

## 8. Recommended reviewer expertise

The review should be performed by one or more qualified people whose documented experience collectively covers:

- NSCLC tumour biology or thoracic pathology.
- Single-cell RNA-seq and transcriptomic analysis.
- Tumour immunology or tumour-microenvironment interpretation.
- Computational biology/statistical validation, including clustering and resampling.
- Cell-lineage annotation and patient/tissue/batch confounding.

Reviewer identity, qualifications, affiliation, conflicts, date, comments, and conclusions must be supplied by the reviewer, not inferred or generated for them.

## 9. Documents and evidence for reviewer inspection

Primary decision and package:

- `docs/task_10d_84_nsclc_final_biological_validation_decision.md`
- `docs/task_10d_83_nsclc_qualified_human_scientific_review.md`

Supporting evidence trail:

- `docs/task_10d_77_nsclc_biological_validation_initial_assessment.md`
- `docs/task_10d_78_nsclc_full_gene_reconstruction_report.md` (read alongside the later failed/incomplete status; do not rely on its completion claim alone)
- `docs/task_10d_78_nsclc_marker_panel_v1.md`
- `docs/task_10d_78_nsclc_validation_criteria_v1_1.md`
- `docs/task_10d_78_nsclc_independent_reference_readiness.md`
- `docs/task_10d_79_nsclc_local_marker_screening_report.md`
- `docs/task_10d_79_nsclc_cluster_classifications.csv`
- `docs/task_10d_79_nsclc_marker_screening_summary.csv`
- `docs/task_10d_79_nsclc_sample_origin_assessment.csv`
- `data/processed/experiments/NSCLC_task_10d_79/run_status_20261206T214046Z_e4564f2d.json`
- `data/processed/nsclc.h5ad`, source inputs, clustering sidecars, and `data/processed/nsclc_v2/specimen_patient_crosswalk.csv`, if the reviewer is given authorized access and can inspect them safely.

The report and CSV summaries are not substitutes for inspecting source artifacts where that is necessary and feasible.

## 10. Review-readiness conclusion

**READY FOR A LIMITED, QUALIFIED HUMAN REVIEW OF THE EVIDENCE BOUNDARIES AND VALIDATION PLAN.** The package can be used to ask whether the current wording is appropriately cautious and what evidence should be required next. It is not ready to support expert endorsement of specific cluster identities because marker-expression screening was not performed and independent-reference comparison remains incomplete.

No qualified human review has been completed or documented. The formal project status remains **HUMAN SCIENTIFIC REVIEW PENDING**, and the biological decision remains **NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED**.
