# Task 10D.68 — Four-Dataset Biological Validation Initial Assessment

**Assessment date:** 2026-12-06  
**Scope:** Read-only review of existing computational clustering and PDAC readiness evidence.

## Executive conclusion

None of the NSCLC, PDAC, HNSCC, or HCC clusterings is biologically validated. The Task 10D.66 sidecars mark each result as computationally validated and biological interpretation as not independently validated. They provide no marker-enrichment, histology, or independent cell-type validation of the new cluster IDs. Computational stability and separation metrics do not establish cell identity.

There is enough evidence to continue focused biological validation for NSCLC and HCC. PDAC and HNSCC have partial evidence that can support further review, but neither current cluster set has verified cell-type labels attached to it.

The PDAC sample-classification item is supported: its 27-row local manifest matches all 27 sample IDs in the active checkpoint, provides unique GEO and P01–P27 identifiers and a GEO source URL for each row, and its aggregate counts agree with the original study. Keep that item **Completed** for sample-level tissue/treatment classification. It does not represent cell-type annotation or completion of a population-specific expression analysis.

PDAC target-preserving input remains incomplete; cell annotation remains review-required; a normal-pancreas reference and an indication-specific feature store remain unavailable. The source expression archive is present, so an empty feature store does not mean expression data are absent.

The 64-symbol target universe remains a draft pending scientific approval. Gene presence or clustering cannot establish target-pair suitability, efficacy, safety, or clinical benefit.

**Git limitation:** Read-only Git status and root checks failed with “Permission denied” at the project path. Worktree status could not be confirmed; no Git write operations were attempted.

## Evidence and inspection limits

Reviewed Task 10D.66 and 10D.67 reports; PDAC Task 10D.22 and readiness documentation; dataset metadata and feature-store services; PDAC preprocessing code; current H5AD metadata; cluster sidecars and label tables; sample manifests; feature-store files; and local source annotations.

H5AD inspection was metadata-only through h5py: shapes, variable names, observation keys and selected observation identifiers. No expression matrix values in X were read. For PDAC, only the 27 small features.tsv.gz entries in GSE205013_RAW.tar were read; matrix.mtx count values were not scanned. Marker results below mean symbol availability in variable metadata, not detected expression.

A 44-symbol broad lineage marker panel was used only as a metadata availability screen. It spans epithelial, immune, stromal/endothelial, pancreatic, and hepatic markers. No marker expression, enrichment, differential expression, co-expression, or cell-type assignment was calculated.

## Computational clustering evidence

| Dataset | Clusters / cells / sample groups | Seed stability ARI | Subsample ARI | Silhouette | Cluster–sample AMI | Biological interpretation |
|---|---:|---:|---:|---:|---:|---|
| NSCLC | 29 / 208,505 / 58 | 0.679 | 0.192 | 0.220 | 0.327 | Not independently validated |
| PDAC | 30 / 200,000 / 27 | 0.697 | Not reported | 0.131 | 0.421 | Not independently validated |
| HNSCC | 27 / 143,441 / 51 | 0.770 | 0.476 | 0.183 | 0.331 | Not independently validated |
| HCC | 21 / 73,589 / 58 | 0.741 | Not reported | -0.001 | 0.337 | Not independently validated |

These figures are from docs/task_10d_66_four_dataset_clustering_report.md and data/processed/experiments/clustering_v1/. Sidecars characterize the checks as computational only. The lower NSCLC/HNSCC subsample agreement and negative HCC silhouette are cautions; sample association can reflect population composition or technical effects. It is not evidence of biological identity.

PDAC clustering used the separate PCA test artifact rather than a target-preserving full-gene input. HCC clustering used the canonical 2,000-HVG checkpoint. None of the new cluster labels should be interpreted as cell types.

## Marker-gene availability

| Dataset and representation | Marker symbols present | Interpretation |
|---|---:|---|
| NSCLC canonical, 2,000 HVGs | 27/44 | CD274, EGFR, ERBB2, ERBB3, CD3D/E, CD4 and PTPRC are absent from this reduced matrix. |
| NSCLC v2 full-gene matrix, 88,144 × 29,634 | 43/44 | All screened symbols except INS are present in this separate matrix. |
| PDAC active checkpoint, 200,000 × 2,000 HVGs | 29/44; 22/64 draft targets | Only CTLA4 of the five readiness-listed clinical targets is retained; CD274, ERBB2, ERBB3 and PDCD1 are absent. |
| PDAC GSE205013 feature tables | 44/44 markers; 64/64 draft target symbols | All 27 tables have identical 36,601 gene-ID rows. The 64 draft symbols each map uniquely in feature metadata. Count detection was not checked. |
| HNSCC canonical, 2,000 HVGs | 22/44 | CD274, PDCD1, PTPRC and CD3D/E are among absent symbols. |
| HNSCC full-gene artifact, 151,680 × 33,545 | 44/44 | Variable metadata includes the screen, but source/local cell counts disagree and populations need fraction-aware interpretation. |
| HCC canonical, 2,000 HVGs | 21/44 | CD274, CTLA4 and PDCD1 are absent from this reduced matrix. |
| HCC legacy log-count artifact, 73,589 × 19,852 | 39/44 | Includes these three symbols, but is a separate legacy artifact; its provenance and scale cannot be substituted for the canonical artifact without review. |

Presence in source feature metadata is not evidence of nonzero counts. HVG absence is not proof that the gene is absent from the original source matrix.

## Dataset-specific biological evidence

### NSCLC — sufficient_for_further_validation

The active data/processed/nsclc.h5ad includes Cell_type, Cell_type.refined, Cell_subtype and Sample_Origin. The local original annotation file, data/raw/GSE131907_Lung_Cancer_cell_annotation.txt.gz, has 208,506 rows; the active matrix has 208,505 cells. The source file contains broad author-provided cell labels, including Undetermined, and multiple tissue origins. These are study-provided annotations, not an external independent atlas. No marker or cluster-to-source-label comparison for the new clusters was found. Resolve the one-cell discrepancy and validate cluster associations against the existing labels and markers before biological interpretation.

### PDAC — partial_evidence

The active checkpoint observations contain sample_id, sample, and QC fields, but no cell type, patient_id, tissue-origin, or treatment-status fields. The external manifest provides sample-level metadata, not cell identities. The original Werba et al. paper describes cell populations and marker evidence, but no source-verified per-cell annotation crosswalk was found locally. No independent annotated pancreas reference is staged. Obtain author cell labels keyed by GSM and barcode, or use a separately reviewed annotation method and suitable reference; do not infer identities from the 30 clusters.

### HNSCC — partial_evidence

data/hnscc_geo_fraction_manifest.csv maps 51 unique GEO accessions to 18 cases and three fractions: 18 PBL, 18 CD45+ and 15 CD45− libraries. The 51 sample identifiers in data/processed/hnscc.h5ad match the manifest accessions. This local source-to-library map was overlooked by Task 10D.67 and improves sample provenance. It does not annotate cells. The original study describes tumor-derived CD45+ immune and CD45− non-immune fractions plus peripheral blood. PBL is blood, not normal head-and-neck tissue; CD45− is a mixed non-immune fraction, not a malignant-cell label. The 143,441-cell HVG and 151,680-cell raw artifacts also remain different from the study’s reported 134,606 cells.

### HCC — sufficient_for_further_validation

The canonical data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad has patient/tissue fields but no cell-type field. data/processed/hcc_v2/cluster_lineage_map.csv maps 29 original author louvain IDs to broad lineages and cites Sharma et al. Cell 2020, Table S2/Fig. 1B. The legacy data/processed/hcc_logcounts.h5ad contains those original louvain labels. Its 73,589 observation IDs exactly match the canonical artifact in the same order; the Task 10D.66 HCC label table covers the same IDs. A same-cell concordance comparison is therefore feasible, but none has been run. The lineage map is same-study evidence, not an independent atlas, and no new cluster-to-lineage annotation was created.

Task 10D.67 refers to data/processed/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad, but that exact path is absent in the inspected repository. The available broad-gene file is the separate 19,852-feature legacy log-count artifact; it should not be treated as a verified raw-count replacement.

## PDAC readiness investigation

| Item | Status | Findings | Minimum evidence/action |
|---|---|---|---|
| Target-preserving input | Incomplete | All 64 symbols in the draft target file map uniquely in the 27 identical source feature tables. The active checkpoint retains 22/64; 42 were excluded by top-2,000 HVG subsetting without target-preservation. Only CTLA4 of CD274, CTLA4, ERBB2, ERBB3 and PDCD1 remains. This is feature-table presence, not proof of detected counts. | Obtain scientific approval of the target list and sample estimand. Then use the existing guarded feature_engineering/pdac_preprocessing.py path to produce a separate versioned HVG-plus-approved-target artifact and count-detection audit. data/processed/experiments/pdac_target_preserving_v1/pdac_target_preserving.h5ad is absent. Do not replace the active checkpoint or clustering representation. |
| Sample classification | Completed | data/pdac_geo_sample_manifest.csv has 27 rows and exactly matches the 27 active checkpoint sample_id groups. GEO accession and P01–P27 patient ID are unique, with one GEO URL per row. Manifest counts: 17 primary (11 pre-treatment, 6 post-treatment), 10 liver metastases (9 pre-treatment, 1 post-treatment), total 20 pre-treatment and 7 post-treatment. This matches the original study’s totals. | Retain Completed for sample-level tissue/treatment classification. Before subset analyses, verify per-GSM details against source records and supplement and join the reviewed manifest to expression observations. Current backend completion logic checks key equality and allowed tissue/treatment values; it does not validate the manifest’s patient_id or source_url fields. |
| Cell annotation | Review required | The checkpoint has sample_id, processing batch sample, and QC metadata only. The processing batch is not a biological population. No verified cell-type label is attached to current PDAC cells. Marker-symbol availability was checked, but marker expression was not. | Reconcile author per-cell labels to exact GSM and barcode IDs or obtain qualified review of an annotation method/reference. Validate malignant identity separately from epithelial identity and retain patient groups. |
| Normal-pancreas reference | Unavailable | GSE205013 comprises primary PDAC and liver-metastasis tumor specimens, not healthy pancreas. No provenance-verified local normal-pancreas reference was found; liver metastases are not normal pancreas. | If a tumor/reference or safety-proxy feature is required, identify an independent healthy-pancreas single-cell reference with donor identifiers, tissue provenance, cell annotations, and compatible expression representation. Approve the feature and population definition first. |
| Indication-specific feature store | Unavailable (0/0) | backend/app/services/target_store.py points PDAC to data/precomputed_features_pdac.json, which is absent. The 0/0 panel reflects no registered store, not missing source expression. data/processed/pdac_v2 and a validated 11-field PDAC store are also absent. Population-dependent expression features require reviewed masks; safety_score requires normal pancreas. Local pathway/embedding resources are present for the five listed clinical targets, but no PDAC feature values have been generated. | After target approval, source/population validation and any required reference acquisition, generate a new versioned store with frozen formulas, units, cell/sample definitions, missingness and complete input/code provenance. Keep unsupported features unavailable. |

The active PDAC checkpoint has X as float32 sparse data and no raw-count layer. Its markers record inherited QC/filter/normalization/HVG stages. The generic pipeline defines total-count normalization to 10,000 followed by log1p, then top-2,000 HVG selection with subsetting. The downsampling report says those stages were inherited, not rerun on the 200,000-cell subset. GEO describes the local 10x archive as CellRanger-filtered count matrices despite “RAW” in the filename.

A target-preserving implementation exists in feature_engineering/pdac_preprocessing.py. It reads the count archive, normalizes and log-transforms, computes HVGs without subsetting, then retains the union of HVGs and required targets in a separate output. It requires a verified sample manifest and refuses to overwrite existing artifacts. It was not executed. Its default sample policy is primary_pre_treatment, which selects a specific subset rather than the full 27-sample cohort; that policy must match the intended analysis.

## Other pending and review-required items

| Dataset / component | Current evidence and remaining blocker | Smallest next action |
|---|---|---|
| All four — cluster biology | All sidecars say not_independently_validated; no marker enrichment, histology comparison, or independent cell-type validation is reported. | Compare source annotations or reviewed marker profiles to cluster labels without assigning cell types from cluster IDs. |
| NSCLC — features/populations | The v2 store has eight rows; the study labels are present but one-cell source/local reconciliation and cluster comparison remain. The tLung population is mixed, not a verified malignant-only mask. | Resolve cell IDs and compare existing source labels/markers to clusters with tissue and patient groups retained. |
| PDAC — target/annotation/reference/store | Sample classification is supported; the other four items remain unresolved as detailed above. | Follow the five-item table; no re-clustering is needed. |
| HNSCC — annotation/features | The 51-library case/fraction crosswalk is present, but no cell-type map or tumor-specific mask is attached. All nine legacy feature rows lack safety_score; no healthy head-and-neck reference is staged. | Keep PBL separate, reconcile cell counts, and validate cell identity before population-dependent features. |
| HCC — lineage/features | Exact cell IDs permit source-lineage comparison, but no concordance has been calculated. The v2 feature store remains REVIEW_REQUIRED because some pair populations are absent or sparse in patient groups. The raw reconstruction path cited in Task 10D.67 is absent. | Verify available matrix provenance and perform reviewed source-lineage/marker concordance; retain the current review status until evidence is evaluated. |
| Target governance — all indications | The 64-symbol target file is a draft; Task 10D.67 records scientific approval pending and approved-target coverage unverified. | Obtain documented scientific-owner and indication-specific biological-reviewer decisions before target-specific analysis. |

This task did not investigate or report pairwise model evaluation.

## Recommended next actions

1. **NSCLC:** Reconcile the one-cell annotation/matrix discrepancy and compare existing source-cell labels and markers to cluster labels, with origin and patient groups explicit.
2. **HCC:** Use exact cell IDs for a reviewed source-lineage concordance and marker check; confirm matrix provenance before relying on the legacy log-count file.
3. **HNSCC:** Join the existing GEO fraction manifest to cluster sample IDs, keep PBL separate, then reconcile cell counts and validate cell identities.
4. **PDAC:** Preserve Completed sample classification. Obtain target and sample-policy review, reconcile cell annotations by GSM/barcode, then use the existing versioned target-preserving implementation only in a later authorized task. Acquire a normal-pancreas reference if required by the chosen feature definitions.
5. **Cross-dataset:** Keep computational clusters, source annotations, and biological cell identities distinct. Reassess target-specific analysis only after target approval and dataset-specific provenance/coverage validation.

## Sources and evidence paths

### Existing repository evidence

- docs/task_10d_66_four_dataset_clustering_report.md
- docs/task_10d_67_four_dataset_scientific_validation_report.md
- docs/task_10d_22_pdac_scientific_remediation_report.md
- docs/pdac_readiness.md
- data/pdac_200k_report.json
- data/pdac_geo_sample_manifest.csv
- data/raw/GSE205013_RAW.tar
- data/hnscc_geo_fraction_manifest.csv
- data/raw/GSE131907_Lung_Cancer_cell_annotation.txt.gz
- data/processed/experiments/clustering_v1/{nsclc,pdac,hnscc,hcc}_clustering_v1.json
- data/processed/experiments/clustering_v1/{nsclc,pdac,hnscc,hcc}_clusters_v1.csv.gz
- data/processed/hcc_v2/cluster_lineage_map.csv
- data/processed/hcc_logcounts.h5ad
- data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad
- feature_engineering/preprocessing/pipeline.py
- feature_engineering/pdac_preprocessing.py
- backend/app/services/dataset_metadata.py
- backend/app/services/target_store.py
- frontend/src/services/datasetReadiness.ts
- frontend/src/App.tsx

### Public study records

- NSCLC: [NCBI GEO GSE131907](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE131907); Ahn et al., DOI 10.1038/s41467-020-16164-1.
- PDAC: [NCBI GEO GSE205013](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE205013); [Werba et al., Nature Communications 2023](https://www.nature.com/articles/s41467-023-36296-4), PMID 36781852.
- HNSCC: [NCBI GEO GSE164690](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE164690); [Kurten et al., Nature Communications 2021](https://www.nature.com/articles/s41467-021-27619-4), PMID 34921143.
- HCC: [NCBI GEO GSE156625](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE156625); Sharma et al., DOI 10.1016/j.cell.2020.08.040, PMID 32976798.

## Validation and preservation

- Read-only checks performed: report/code/source inspection; Python h5py checks of H5AD shapes and metadata; CSV/JSON/GZIP checks of manifests, feature tables, sidecars, and cluster label tables; public GEO/publication lookup.
- No test suites were run because no code or tests were changed. No preprocessing, clustering, feature generation, expression-value analysis, or training was run.
- Git status/root checks were attempted and failed with path permission denied. Worktree status could not be verified.
- No source code, dataset, AnnData expression matrix, feature, label, checkpoint, database, Docker resource, or existing readiness status was modified. Only this new report was created.
