# Task 10D.69 — Biological Validation Execution Plan

**Plan date:** 2026-12-06  
**Status:** Plan only. No biological validation analysis has been run.

## Recommendation

Select **HCC** as the first dataset for a limited, same-study cluster-concordance and marker-consistency analysis.

This recommendation rests on direct artifact alignment: the HCC canonical matrix, legacy author-louvain labels, and Task 10D.66 cluster table have the same 73,589 cell identifiers in the same order. The source lineage map covers the 29 author louvain groups and is tied to the cited HCC study. HCC also has patient and tissue metadata. NSCLC has a richer cell annotation table and somewhat broader marker availability, but its source annotation file contains 208,506 rows versus 208,505 cells in the canonical matrix, and its full-gene v2 matrix covers 88,144 cells rather than the full 208,505-cell clustering input. HCC is therefore the smaller and more directly crosswalkable first validation case.

This does **not** establish HCC as biologically validated or provide an independent reference. Its available lineage annotations are from the same study, and its canonical 2,000-HVG matrix contains only 21 of the 44 symbols in the Task 10D.68 marker screen. The first analysis must be scoped to supported broad lineages and reported as same-study concordance. It must not assign biological names to the new cluster IDs.

## Evidence-based comparison

| Criterion | NSCLC | HCC | Decision implication |
|---|---|---|---|
| Marker availability | 27/44 markers in the 208,505 × 2,000 canonical matrix; 43/44 in the separate 88,144 × 29,634 v2 matrix. The broader matrix is a subset and cannot be assumed to cover every new cluster. | 21/44 in the canonical 73,589 × 2,000 matrix; 39/44 in the separate 73,589 × 19,852 legacy log-count matrix. The legacy matrix has all cell IDs but its expression provenance/scale must be verified before use. | NSCLC has more markers in its v2 matrix. HCC has a smaller canonical matrix and a same-cell broad-gene artifact, but that artifact cannot be used for expression until provenance passes. |
| Suitable expression data | Canonical matrix covers all new cluster labels but lacks several screened markers. The v2 full-gene matrix is not the same cell set as the clustering input. | Canonical matrix covers all new cluster labels and has gene-symbol metadata. Its available markers support selected broad lineages. | HCC offers a simpler all-cell analysis if the canonical matrix scale is verified; otherwise marker-expression claims must be narrowed or stopped. |
| Reference annotations | Study-provided Cell_type, Cell_type.refined and Cell_subtype fields are in the canonical matrix; a separate annotation file has one more row than the matrix. Same study, not an external atlas. | A 29-group original author louvain-to-lineage map exists. Its source louvain labels share exact cell IDs with all new cluster labels. Same study, not an external atlas. | HCC has the more direct, exact cell-ID bridge to the new clusters. Neither dataset has an independent local atlas/reference according to Task 10D.68. |
| Sample/tissue metadata | Sample origin is available; the source/local one-cell mismatch and patient-level mapping need to be handled before treating observations as independent groups. | The canonical artifact has patient/specimen and tissue fields; the report documents 14 HCC patient groups plus HN1, with HN1 kept separate. Repeated sections must be grouped by patient. | HCC has a clear patient-grouped validation path; it is the preferred first dataset. |
| Cell-population interpretation | Detailed original study labels are available but the cell-level join needs reconciliation. | Original lineage categories can be compared to new clusters by exact cell ID, but these labels do not independently validate the new clusters. | HCC supports a bounded concordance analysis, not an independent biological validation claim. |
| Computational scope | Canonical matrix: 208,505 cells, 3,482,003,494 bytes. New label table: 1,286,755 bytes. The v2 full-gene matrix has 88,144 cells. | Canonical matrix: 73,589 cells, 1,206,307,251 bytes. New label table: 400,690 bytes. Legacy log-count artifact: 405,610,707 bytes. | HCC has about one-third as many cells. Use backed/sparse access; no dense matrix copy is needed. These are file sizes, not measured RAM requirements. |

Evidence is from docs/task_10d_68_biological_validation_initial_assessment.md and the artifacts listed below. Both clustering sidecars remain computationally validated only. Neither source annotation set is an independent external atlas.

## Objective and scope

The first analysis will ask:

1. Do the new 21 computational HCC clusters align consistently with original author lineage labels when compared by cell ID?
2. For broad lineages with adequate markers present in the canonical matrix, do marker detection/expression summaries support the same broad biological interpretation across patient groups?
3. Are apparent patterns driven by a single patient, tissue category, or the HN1 normal-donor group?

It will not produce cell-type labels, therapeutic target rankings, target-pair evidence, efficacy/safety claims, or changes to dataset readiness. A cluster remains a computational cluster even when it is enriched for a source lineage.

## Required inputs

### Primary expression and metadata

- data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad  
  73,589 × 2,000 canonical expression artifact. Use read-only backed/sparse access. Confirm normalization and gene-symbol provenance from the artifact metadata, data/processed/experiments/hcc_canonical/qc_hcc_canonical.json, and data/processed/experiments/hcc_canonical/hcc_canonical_preprocessing.log before interpreting values.

- data/processed/experiments/clustering_v1/hcc_clusters_v1.csv.gz  
  New computational clusters, keyed by cell_id, with cluster and sample_id fields.

- data/processed/hcc_logcounts.h5ad  
  Use only the observation identifier and original louvain label fields for the same-study annotation crosswalk. Do not use its expression values unless a separate provenance/scale review passes.

- data/processed/hcc_v2/cluster_lineage_map.csv  
  Maps original author louvain identifiers to broad lineage names and cites Sharma et al. Cell 2020, Table S2/Fig. 1B.

- Task 10D.66 clustering sidecar: data/processed/experiments/clustering_v1/hcc_clustering_v1.json  
  Use for recorded clustering provenance, input/output hashes, cluster counts and computational limitations.

### Marker/reference evidence

Use only canonical marker symbols confirmed present in the canonical HCC variable metadata. From the 44-symbol availability screen, examples include:

- Hepatocyte-associated: ALB, AFP, ASGR1.
- Epithelial: EPCAM, KRT8, KRT18, KRT19.
- Fibroblast/stromal: ACTA2, COL1A1, COL1A2, DCN.
- Endothelial: VWF (PECAM1 is absent from the canonical 2,000-HVG matrix).
- Myeloid: LYZ, S100A8, S100A9.
- NK/cytotoxic: GNLY, with limited lineage-specific support alone.

The canonical matrix does not contain several screened T-cell markers (CD3D, CD3E, CD4, CD8A), B-cell markers (CD79A, MS4A1), or CTLA4/CD274/PDCD1. Do not claim these cell populations or target genes were marker-validated from this representation.

The author lineage map is same-study reference evidence, not independent validation. No independent local HCC atlas or orthogonal histology/flow reference is established in the Task 10D.68 report. Do not use the absent data/processed/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad path as an input.

## Planned analysis steps

### 1. Read-only preflight

- Confirm all primary inputs exist and record file size, SHA-256, schema/version metadata, and observation/variable dimensions.
- Open H5AD files read-only and backed; do not materialize X as a dense array.
- Confirm the canonical matrix’s expression scale, transformation history, zero semantics, gene-symbol mappings and duplicate-symbol status from available provenance.
- Verify the 21-cluster label table has unique cell IDs, no missing assignments, and exactly the same 73,589 cell IDs as the canonical matrix.
- Verify legacy observation IDs and louvain values match canonical cells; verify every louvain category maps exactly once in cluster_lineage_map.csv.
- Confirm patient_tumorsection, patientno, NormalvsTumor and other tissue labels have no unexplained missing/conflicting values. Treat HN1 separately and group repeated sections by patientno.

**Abort** any comparison if identifiers are duplicated, missing, misaligned, or lineage categories fail to map. Do not repair IDs by barcode guessing.

### 2. Source-lineage concordance

- Join the new cluster labels to original louvain IDs and their source lineage labels by cell ID, not row order.
- Produce a cluster-by-source-lineage contingency table and per-cluster/per-lineage cell fractions.
- Report a pre-specified descriptive agreement statistic such as adjusted Rand index, but do not choose a cutoff after seeing results and do not rename clusters by their majority lineage.
- Report composition by patient group and tissue category so a single specimen or the HN1 group cannot silently determine the apparent agreement.
- Use patient/specimen-aware summaries as the unit for interpretation; cells are not independent biological replicates.

### 3. Marker consistency on the canonical matrix

Only proceed if the canonical matrix’s scale and gene mapping are sufficiently documented.

- Use the present marker genes listed above and any other pre-specified markers confirmed in the canonical var metadata.
- Calculate per-cluster marker detection fractions and expression summaries with sparse/chunked access.
- Summarize the same quantities by patient group and tissue category; show the number of contributing patients/specimens for each result.
- Do not treat expression of a single marker as sufficient cell identity. Avoid conclusions for lineages whose essential markers are absent.
- Do not use the legacy hcc_logcounts expression values as a substitute unless its processing and scale are independently resolved.

### 4. Interpretation

Keep separate conclusions for:
- exact technical alignment;
- same-study annotation concordance;
- marker consistency for supported broad lineages;
- independent biological validation.

The first two may be assessed from available labels. The last requires an independent reference or orthogonal evidence and is not currently available.

## Validation criteria and outcome rules

Agree with a qualified biological reviewer on any numeric agreement or marker thresholds before examining results. Do not create post hoc cutoffs.

- **Scoped PASS:** IDs and annotations reconcile exactly; relevant lineage categories have complete source mappings; pre-specified markers show coherent patterns across multiple independent patient groups; no single patient/tissue group explains the result. Report this only as same-study source-lineage concordance and marker support. It does not permit the label “independently biologically validated.”
- **PARTIAL VALIDATION:** technical joins pass but marker coverage is limited, the legacy matrix scale is unresolved, some lineages have too few patient groups, or results are consistent only for selected broad lineages. State which populations remain untested.
- **NO-GO:** cell IDs or source lineage mappings fail; canonical matrix scale/gene mapping cannot be established for marker calculations; metadata conflicts prevent patient-aware assessment; or no pre-specified marker set is sufficiently represented. Stop without assigning cell types or changing readiness.
- **Independent validation:** remains unmet in this plan under all outcomes unless a suitable independent atlas, pathology, flow-cytometry, or other orthogonal evidence is obtained and reviewed.

A high agreement statistic alone is not a biological PASS. No status changes should be made as part of the planned analysis.

## Expected output report

For a later approved execution, create a new report such as:

docs/task_10d_70_hcc_cluster_biological_validation_report.md

It should include the exact input hashes and versions; identifier-join results; cluster-by-source-lineage tables; marker availability and summaries; patient/tissue-group results; exclusions and missingness; resource usage actually measured; reviewer-approved criteria; outcome classification; and limitations. It must state whether the findings are same-study concordance, partial validation, or independent validation. Do not create new cell annotations or overwrite the canonical data, source lineage map, cluster labels, or readiness metadata.

## Stop conditions and limitations

- Stop if input hashes/provenance do not identify the intended HCC artifacts.
- Stop label concordance if any observation IDs fail exact matching.
- Skip marker-expression conclusions if expression scale is not verified.
- Mark unsupported lineages untested where canonical HVGs omit required markers.
- The existing author lineage map is not independent of the source study and may share the study’s original analytical choices.
- No normal HCC reference, independent atlas, or orthogonal validation evidence is established here.
- The separate all-gene reconstruction cited by Task 10D.67 is absent at its reported path.
- This plan does not authorize analysis execution, feature generation, annotation, model training, or readiness-status changes.

## Actions performed for this plan

- Read Task 10D.68 and compared its documented NSCLC and HCC evidence.
- Inspected artifact file sizes and confirmed the new plan destination did not already exist.
- No biological analysis, preprocessing, source-code change, data change, status change, test run, database operation, or Docker operation was performed.
