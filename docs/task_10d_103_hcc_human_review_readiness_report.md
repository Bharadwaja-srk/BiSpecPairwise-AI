# Task 10D.103 — HCC Human Review Readiness Report

**Authoritative scientific decision: PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING**
**Qualified human review status: PENDING**
**Purpose:** Determine whether the existing HCC biological assessment is prepared for independent expert review. This document records readiness; it is not a review or an upgrade to biological validation.

## Executive decision

The evidence package is **READY TO SHARE FOR A BOUNDED QUALIFIED HUMAN REVIEW**, provided the reviewer receives the evidence and limitations listed below. The result supports partial broad-lineage transcriptomic marker concordance only. It does not establish the 21-cluster partition as a validated cell-type taxonomy.

The GSE149614 comparison cannot be independently recomputed from this checkout because the supplementary inputs, analysis script, crosswalk, and machine-readable result referenced in prior work are absent here. This limitation must be disclosed to the reviewer. If the reviewer is expected to reproduce that comparison, those exact versioned inputs and code must first be restored and checksum-verified.

No reviewer has been identified or responded in the inspected project records. **HUMAN SCIENTIFIC REVIEW PENDING.**

## Evidence available for review

Task 10D.86 is the current consolidated source report. It records:

- 21 computational clusters and 73,589 cluster rows, aligned in order and sample identity with the canonical observations.
- 5 broad-lineage Supported, 8 Partially supported, 5 Ambiguous, 3 Not assessable, and 0 Unsupported classifications. Supported means broad-lineage marker concordance under the documented operational criteria only.
- The canonical HCC artifact is 73,589 cells × 2,000 HVGs; a separate raw-count reconstruction is 73,589 × 33,694 genes.
- The reported study metadata has 58 specimen/library groups and 14 HCC patient groups. HN1 contributes 388 cells and is a separate healthy donor, excluded from the HCC patient denominator.
- GSE149614 comparison outcomes are reported as 3 Agree, 15 Partially agree, 3 Cannot assess, and 0 Disagree. These concern broad marker-level correspondence, not one-to-one cluster identity or confirmed independent-participant replication.
- T/NK distinction remains unresolved. The external reference pools T/NK and does not separately resolve Treg, mast, or cholangiocyte/progenitor populations.
- Clusters 18–20 are strongly concentrated in individual patients: 18—P15 at 99.5%; 19—P8 at 99.5%; 20—P9 at 97.7%. Cluster 17 is 67.5% P7; cluster 15 is threshold-sensitive at 59.9% P2.
- Patient concentration is a limitation on reproducibility, not proof that the clusters are technical artifacts.
- Participant overlap between GSE156625 and GSE149614 is unknown.
- The author obs.n_counts provenance differs from full-gene reconstructed totals: the source field reflects a 19,852-gene raw-slot sum, while the reconstruction covers 33,694 genes. Do not treat these as interchangeable denominators.
- The Task 10D.73 marker criteria are operational screening thresholds, not externally validated biological cutoffs.
- No qualified human review response is recorded.

## Important scientific uncertainties and limitations

1. **Cluster identity and malignancy:** RNA marker patterns do not establish exact cell identity, malignant status, protein expression, functional state, or clinical relevance.
2. **T/NK and finer populations:** The available local and reference evidence does not resolve T versus NK/NKT in ambiguous clusters; the independent reference’s pooled label prevents that distinction. Treg, mast, biliary/progenitor, B-versus-plasma, and fibroblast-versus-HSC/CAF distinctions also remain limited as described in Task 10D.86.
3. **Patient concentration:** Clusters 18–20 have one-patient concentration. Additional patients/cohorts are needed to assess reproducibility; this finding alone does not establish artifact or cause.
4. **External reference reproducibility:** The prior GSE149614 comparison was documented, but its underlying inputs and analysis files are absent from the current checkout and were not recomputed in Task 10D.86.
5. **Participant independence:** Different study accessions do not demonstrate non-overlapping participants. Cross-study overlap remains unknown.
6. **Operational thresholds and marker provenance:** The 54-gene positive marker panel and criteria version 1.1 are documented, but thresholds are not validated biological cutoffs; the panel contains no negative/exclusion markers.
7. **Tissue and metadata interpretation:** Tumor-section context is not a malignant-cell call. Cell, specimen/library, and patient counts must remain distinct.

## Reviewer expertise required

A reviewer, or review team with complementary expertise, should be independent of the BSPAI project team and disclose conflicts. Relevant expertise includes:

- Single-cell RNA-seq methods, QC, count provenance, and cell-level versus patient-level interpretation.
- HCC/liver tumor biology or pathology, including malignant versus non-malignant hepatocytes and tumor/adjacent-normal context.
- Immunology, particularly T/NK/NKT/Treg and B/plasma distinctions.
- Computational biology, patient/sample effects, cross-study comparison, and marker-panel/threshold interpretation.

The preparation task does not identify or simulate any reviewer.

## Materials to provide

### Primary review materials

- docs/task_10d_86_hcc_final_biological_validation_and_human_review.md — current evidence summary and full 21-cluster table.
- docs/task_10d_73_hcc_final_biological_validation_report.md — corrected analysis, methods, criteria application, and evidence.
- docs/task_10d_73_hcc_marker_panel_v1.md — 54-symbol positive marker panel and provenance caveats.
- docs/task_10d_73_hcc_validation_criteria.md — operational criteria and thresholds.
- docs/task_10d_74_hcc_remaining_limitations_and_review_readiness.md — count discrepancy, patient concentration, T/NK, and participant-overlap limitations.
- docs/task_10d_76_hcc_final_biological_validation_decision.md — consolidated prior decision.
- docs/task_10d_103_hcc_human_review_questionnaire.md and docs/task_10d_103_hcc_reviewer_response_template.md — neutral assessment prompts and blank response form.

### Supporting artifacts, if access and file size permit

- Canonical HCC AnnData: data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad.
- Cluster assignment and provenance: data/processed/experiments/clustering_v1/hcc_clusters_v1.csv.gz and hcc_clustering_v1.json.
- Raw-count reconstruction and provenance: data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad and hcc_raw_counts_reconstruction_report.json.
- Same-study lineage context and sample/patient metadata: data/processed/hcc_v2/cluster_lineage_map.csv and sample_patient_crosswalk.csv.

The cluster lineage map is same-study annotation context, not a direct cluster-ID mapping to the 21 BSPAI clusters and not independent confirmation.

### Historical documents to label clearly

Task 10D.70–10D.72 and the earlier Task 10D.75 review package may be provided for audit history. The Task 10D.70 cluster classifications and early Task 10D.71 labels predate the corrected Task 10D.73 criteria and are superseded. Task 10D.75 contains historical summaries and should not replace Task 10D.86 as the current decision record. Identify the Task 10D.86 counts as authoritative.

### Missing materials for full reproduction of GSE149614 comparison

The Task 10D.86 report states that the following previously referenced items are absent from the current checkout: GEO supplementary input files, versioned crosswalk, mapping/result JSON, analysis script, and final v4 result. Supply them only if restored from the documented source and verify their recorded hashes before asking the reviewer to reproduce that analysis. No replacement results should be generated in this preparation task.

## Review questions prepared

The questionnaire asks the reviewer to assess:

1. Broad-lineage assignments.
2. Partially supported cluster evidence.
3. Ambiguous and not-assessable clusters.
4. T/NK interpretation.
5. Patient concentration in clusters 18–20.
6. Threshold sensitivity and operational criteria.
7. GSE149614 comparison and its limitations.
8. Whether any stronger biological interpretation is supported.
9. HN1 handling and patient denominator.
10. Reproducibility and provenance.
11. Additional evidence required.

The questions are open-ended and offer Supported, Partially supported, Not supported, and Cannot assess — insufficient evidence response choices. No response is selected.

## Readiness and preservation status

- **Ready to share:** Yes, for expert review of the bounded claims and documented limitations.
- **Ready for independent reproduction of GSE149614 comparison:** No, not from the currently available checkout; the source inputs and analysis files are missing.
- **Human review completed:** No.
- **Biological decision changed:** No.
- **Cluster labels, datasets, matrices, metadata, or analysis outputs changed:** No.

The authoritative status remains **PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING**. Reviewer agreement, if later received, must be documented as actual feedback and does not automatically establish full biological validation.

## Scope of Task 10D.103

This work prepares only a questionnaire, blank response template, and readiness report. It does not repeat marker analysis, validate new biology, resolve participant overlap, reproduce GSE149614, change any status, or simulate expert review.
