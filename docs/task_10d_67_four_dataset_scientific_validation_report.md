# Task 10D.67 — Four-Dataset Scientific Validation Report

**Assessment date:** 2026-12-06  
**Scope:** Read-only review of existing BSPAI reports, artifacts, metadata, feature and label files, clustering sidecars, analysis services, and original study/accession records. No matrix was reopened or recomputed.

## Executive decision

**No dataset currently justifies supervised target-pair model training or cross-dataset generalization.** The label curation proposal contains 28 candidates, zero accepted labels, and zero accepted comparisons; the current NSCLC v2.3 pairwise table is empty. No XGBoost artifact is present.

The target list is also still a draft: the current target API reports `pending_scientific_approval`, `scientifically_approved=false`, and `gene_coverage_verified=false` for the 64-symbol draft universe. Therefore, **actual candidate-pair prioritization is NO-GO now**, even where descriptive expression measurements exist.

The latest Task 10D.66 artifacts establish computational clustering results for all four datasets. Their status is `validated_computational`, not biological validation: the reports explicitly provide no independent marker, histology, or cell-type validation. Cluster IDs cannot be used as cell types or as evidence of target suitability.

For narrow, non-ranked descriptive RNA analysis, NSCLC and HCC have the strongest existing provenance. PDAC and HNSCC have read-only sample/library-level expression code paths, but their returned population context is not sufficient for tumor-specific target-pair interpretation. None of these outputs establishes protein co-expression, target engagement, efficacy, safety, or therapeutic preference.

## Dataset comparison

| Dataset | Source and current local artifact | Provenance and biological-unit evidence | Existing expression/features | Exploratory decision |
|---|---|---|---|---|
| **NSCLC — GSE131907** | GEO reports 208,506 cells, 58 samples, 44 patients; local canonical `data/processed/nsclc.h5ad` is reported as 208,505 × 2,000, with 58 sample IDs. The one-cell difference from the GEO summary remains a source/local reconciliation item. The versioned patient-expression matrix is `data/processed/nsclc_v2/nsclc_log1p_norm.h5ad` (88,144 × 29,634). | Versioned crosswalk: 22 specimens from 12 people, including 10 matched tumor/distant-normal pairs, one tumor-only, and one normal-only person (Task 10D.40 evidence). Patient—not cell—is the appropriate independent unit. The feature estimand uses source-labeled `tLung`, a mixed tumor microenvironment, not a validated malignant-cell population. | The v2 store has 8 pair rows with 11 finite fields each; the legacy JSON has 9 numerically complete rows but is not equivalent to the v2 artifact. The NSCLC expression service exposes patient-level RNA means and same-cell RNA co-detection for stored pairs. It does **not** expose separate gene-specific tumor/reference means; its combined safety proxy is not returned as safety evidence. | **CONDITIONAL GO for descriptive RNA profiling only**, within the exact v2 scope and after target/pair approval. **NO-GO for ranking or selecting targets now.** |
| **PDAC — GSE205013** | Active checkpoint `data/processed/experiments/pdac_200k.h5ad`: 200,000 × 2,000, derived by proportional downsampling from 282,767 cells; `sample_id` has 27 source groups and `sample` denotes three processing batches. The separate clustering input is `pdac_200k_pca_test.h5ad`, with 50 PCs recorded in its sidecar. | The original study enrolled 27 PDAC patients and includes primary pancreatic resections/biopsies and liver-metastasis biopsies, with treated and untreated specimens. `data/pdac_200k_report.json` records a GEO/GSM-to-Pxx map with source tissue and treatment categories, but those fields are not attached to the active AnnData observations or applied as masks in expression summaries. Sample IDs and the three processing-batch labels must not be conflated. | No validated indication-specific feature store is present. The active 2,000-HVG matrix does not cover the full candidate universe (Task 10D.66 reports 22/64 draft symbols available; the clinical target-gene set is more restricted still). The current analysis service can calculate sample-level expression and RNA co-detection for genes retained in the checkpoint, but uses **all cells per `sample_id`**, does not join the tissue/treatment crosswalk, and does not claim independent patients or tumor-cell identity. No normal-pancreas reference is staged. | **REVIEW REQUIRED for sample-level descriptive measurements; NO-GO for tumor-specific pair prioritization.** Resolve and apply the source crosswalk, target coverage, and cell annotation before a biological comparison. |
| **HNSCC — GSE164690** | Local `data/processed/hnscc.h5ad`: 143,441 × 2,000, 51 GEO library IDs. `data/processed/hnscc_raw.h5ad` is reported as 151,680 cells; the study reports 134,606 cells. This cell-count discrepancy remains unresolved. | The original study covers 18 cases and includes tumor-derived CD45+/CD45− fractions plus peripheral-blood libraries. The current clustering uses all 51 libraries with no fraction selection. Current local sample/Leiden fields do not provide a validated library-to-case-to-fraction map. PBL is blood, not normal head-and-neck tissue. | Nine legacy feature rows are incomplete; the integrity report identifies missing `safety_score` in all nine and unresolved count-versus-log scale/population provenance. Current service code can calculate library-level means and RNA co-detection from counts after selected-gene normalization, but each library may be a different fraction and multiple libraries may belong to a case. No tissue reference or tumor-specific mask is available. | **NO-GO for tumor-specific target-pair prioritization.** At most, retain source-library RNA summaries as technical/descriptive data pending case/fraction reconciliation; do not pool them as tumor measurements. |
| **HCC — GSE156625** | The GEO series includes human HCC, healthy liver, fetal liver, and mouse liver material. Local canonical `data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad`: 73,589 × 2,000; separate all-gene raw-count reconstruction: 73,589 × 33,694. | HCC crosswalk contains 58 specimen/section rows, 14 HCC `patientno` groups plus healthy donor HN1; 43 tumor and 15 normal-labeled specimens include the separate donor. HN1 is excluded from matched summaries. Use `patientno` to group specimens; 58 sections are not 58 independent patients. | Legacy and v2 stores each have 9 numerically complete candidate rows, but feature readiness remains `REVIEW_REQUIRED`; v2 records 10 pair-patient exclusions and no clinical labels. Current HCC service uses exact symbols on the all-gene raw-count artifact to report 14 patient-group means, matched tumor/adjacent-normal contrasts, and same-cell **RNA** co-detection; 57/58 source specimens are used. The exact-symbol coverage report found 62/64 draft symbols, with VSIR and NECTIN4 unavailable in that artifact. No cell-lineage selector is applied to these measurements. | **CONDITIONAL GO for descriptive, patient-group RNA profiling only**, after target/pair approval and explicit all-cell/tissue scope. **NO-GO for target ranking or clinical interpretation.** |

**What “conditional” means here:** the existing artifact can support the narrow stated descriptive calculation. It does not waive the missing target/pair approval, nor authorize target selection. “Target-pair prioritization” is not supported by these tables unless a reviewer explicitly limits the term to hypothesis-generating RNA description and does not present it as a ranking.

## Clustering validation

Task 10D.66 created one versioned label table and JSON sidecar per indication. I checked the current files, sidecar-recorded dimensions and input sizes, and SHA-256 of each compressed label table. Every label-table hash and byte size matched its sidecar; current input file sizes also matched recorded input sizes. Large AnnData inputs were not rehashed or reopened in this assessment.

| Dataset | Cells | Samples/libraries | Clusters | Seed stability ARI | Subsample ARI | Silhouette | Cluster/sample AMI | Status / interpretation |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| NSCLC | 208,505 | 58 | 29 | 0.679 | 0.192 | 0.220 | 0.327 | `validated_computational`; subsample agreement is low |
| PDAC | 200,000 | 27 | 30 | 0.697 | n/a | 0.131 | 0.421 | `validated_computational`; separate PCA test input |
| HNSCC | 143,441 | 51 | 27 | 0.770 | 0.476 | 0.183 | 0.331 | `validated_computational`; fraction/library composition is unresolved |
| HCC | 73,589 | 58 | 21 | 0.741 | n/a | -0.001 | 0.337 | `validated_computational`; negative sampled silhouette indicates PCA-space overlap |

All four sidecars report same-seed determinism ARI 1.0 and seed stability above the report’s 0.60 threshold. The subsample ARIs for NSCLC and HNSCC are sensitivity diagnostics, not evidence of cell identity. The sample-association AMI values do not distinguish biological sample effects from technical or population composition.

The clustering inputs contain mixed populations: NSCLC includes multiple source origins; PDAC has no cell-type selection; HNSCC includes tumor-derived and PBL fractions; HCC clusters tumor, adjacent-normal, and healthy-donor cells together. No cluster-to-cell-type mapping is supplied by Task 10D.66. The original HCC and NSCLC studies have biological annotations, but those annotations do not validate the new computational clusters or automatically attach to the cluster IDs.

Artifacts:

- `data/processed/experiments/clustering_v1/nsclc_clustering_v1.json` and `nsclc_clusters_v1.csv.gz`
- `data/processed/experiments/clustering_v1/pdac_clustering_v1.json` and `pdac_clusters_v1.csv.gz`
- `data/processed/experiments/clustering_v1/hnscc_clustering_v1.json` and `hnscc_clusters_v1.csv.gz`
- `data/processed/experiments/clustering_v1/hcc_clustering_v1.json` and `hcc_clusters_v1.csv.gz`

This supersedes the older `docs/dataset_inventory.md` statement that clustering remained pending, for the separate Task 10D.66 results only. It does not make the canonical PDAC checkpoint or canonical HCC checkpoint cluster-complete.

## Feature-store and target evidence

The common 11-field feature schema includes target-expression summaries, single/double-positive fractions, a formula-based `safety_score`, KEGG overlap, Gene2Vec similarity/distance, and Pearson correlation. These fields do not have a common biological interpretation across all indications:

- `target_activity`, positive fractions, and Pearson correlation depend on which cells and expression scale were used. Mixed tumor, stromal, immune, tissue, or library composition can drive values.
- Same-cell RNA co-detection is not cell-surface protein co-expression, physical binding, bispecific engagement, or functional activity.
- The formula called `safety_score` is a tumor/reference expression contrast proxy. It is not a toxicity or therapeutic-window measurement; a normal comparator must be justified per indication.
- Pathway overlap and Gene2Vec values are annotation-derived computational features, not evidence that two targets form an effective therapeutic pair.

Current feature status (technical completeness is not scientific validity):

| Dataset | Current versioned/legacy feature evidence | Scientific assessment |
|---|---|---|
| NSCLC | Legacy 9/9 finite rows; v2 8/8 rows with all 11 fields; 11 target symbols listed in the v2 processing manifest | V2 provenance and patient aggregation are substantially improved. Mixed `tLung` TME and limited source population validation remain. Clinical labels/comparisons are absent. |
| PDAC | No validated feature store. The on-demand service is not a reusable 11-field feature store. | Sample-level expression is conditional; no reviewed pair feature table, complete candidate coverage, validated cell annotations, or normal reference. |
| HNSCC | 9/9 legacy rows are incomplete, including missing `safety_score`; no validated replacement store. | Count-scale legacy source, population/fraction uncertainty, and missing normal tissue reference block feature interpretations. |
| HCC | Legacy 9/9 numeric rows; v2 9 rows with complete numeric fields, 10 explicit patient-pair exclusions; v2 manifest states feature `REVIEW_REQUIRED`, training `BLOCKED` | Numeric reproducibility does not validate the legacy `louvain` population selection or target-pair biology. The on-demand raw-count expression service is a separate descriptive artifact. |

The draft target universe has 64 symbols and remains explicitly unapproved in `backend/app/api/routes/targets.py` and `docs/target_universe/curated_label_proposal_v1.json`. Target presence in RNA is not target approval or evidence of therapeutic suitability.

## Labels, training, and cross-dataset claims

Task 10D.37B records 28 source candidates (NSCLC 15, HCC 6, PDAC 3, HNSCC 4): 0 accepted, 20 pending review, 8 rejected for the proposed label objective, and 0 accepted pairwise comparisons. Rejected is not a negative outcome. The current `data/training/nsclc_v2_3/dataset_schema.json` records `row_count=0`, `empty_reason=NO_DEFENSIBLE_PAIRWISE_ENDPOINT`, and `grouped_folds_feasible=false`; `pairwise_comparisons.csv` is empty.

The pairwise implementation in `ml/data/pairwise.py` can form mirrored differences from distinct rows with unequal integer ranks. Those mechanics do not validate the ranks. The current training function uses the legacy `stage_rank` field, and the current candidate evidence does not support a common approved efficacy endpoint. Pair-group splitting alone would not isolate repeated patients, studies, or evidence sources. No leakage-safe independent clinical evaluation cohort is attached.

**Training decision: NO-GO for NSCLC, PDAC, HNSCC, and HCC.**  
**Cross-dataset generalization: NO-GO.** There is no shared target/pair approval, common endpoint, compatible cell/tissue estimand, harmonized feature source, or independent outcome-labeled evaluation set. Dataset-specific cluster IDs cannot be aligned across studies.

## Decisions

| Intended use | Decision | Basis |
|---|---|---|
| Descriptive, non-ranked RNA expression/co-detection | **CONDITIONAL GO** for NSCLC and HCC; **REVIEW REQUIRED** for PDAC sample-level summaries; **NO-GO** for tumor-specific HNSCC interpretation until fraction/case mapping is resolved | Exact artifact and population limits must be stated; target-specific analysis remains gated by human target/pair approval. |
| Molecular target-pair prioritization / ranking | **NO-GO now** across all four | The target universe and pairs are unapproved; RNA evidence is descriptive and cannot establish efficacy, safety, or therapeutic preference. |
| Supervised pairwise training | **NO-GO** across all four | Zero accepted labels and comparisons; no defensible endpoint or independent evaluation. |
| Cross-dataset generalization | **NO-GO** | Different tissue mixtures, sample units, annotation completeness, processing scales, feature completeness, and no external endpoint-linked evaluation. |

## Remaining scientific blockers and next task

1. Obtain documented scientific-owner and indication-specific biological-reviewer decisions for the candidate targets and **separate pair approvals**; then create a versioned canonical registry.
2. Recompute exact gene coverage against approved targets and frozen artifact versions. Do not infer approval from the current 64-symbol draft or legacy feature rows.
3. For NSCLC, retain the 10 matched patient pairs for any tumor/distant-normal estimand; report the broad `tLung` population and its non-malignant-cell mixture. Do not reuse the combined safety proxy as clinical safety.
4. For HCC, preserve `patientno` grouping, exclude HN1 from matched contrasts, disclose pair-specific exclusions, and do not assign the Task 10D.66 clusters to author lineages without a validated cell-ID map.
5. For PDAC, join the existing 27-sample tissue/treatment mapping to the active checkpoint with source-verified keys, retain primary/metastatic and treated/untreated distinctions, confirm actual biological grouping, and use a target-preserving full-gene source for any approved target missing from the 2,000-HVG checkpoint.
6. For HNSCC, reconcile the 51 library IDs and local cell counts against the source; attach the verified case/fraction map; keep PBL separate from tumor-derived fractions; use a justified normal head-and-neck reference only if one becomes available.
7. Reassess features and objective after those reviews. Revisit training only if a common, approved outcome endpoint, independent comparisons, and leakage-safe external evaluation become available.

## Repository and external evidence references

Original-source references:

- NSCLC: [NCBI GEO GSE131907](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE131907); Ahn et al., *Nature Communications* (2020), [PMID 32385277 / DOI 10.1038/s41467-020-16164-1](https://pmc.ncbi.nlm.nih.gov/articles/PMC7210975/).
- PDAC: [NCBI GEO GSE205013](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE205013); Werba et al., *Nature Communications* (2023), [DOI 10.1038/s41467-023-36296-4](https://www.nature.com/articles/s41467-023-36296-4). The original study describes 27 patients and separates primary resection/biopsy from liver-metastasis samples; its chemotherapy comparison excludes liver-metastasis specimens.
- HNSCC: [NCBI GEO GSE164690](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE164690); Kürten et al., *Nature Communications* (2021), [DOI 10.1038/s41467-021-27619-4](https://www.nature.com/articles/s41467-021-27619-4).
- HCC: [NCBI GEO GSE156625](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE156625); Sharma et al., *Cell* (2020), [PMID 32976798 / DOI 10.1016/j.cell.2020.08.040](https://pubmed.ncbi.nlm.nih.gov/32976798/).

The browser-accessible NCBI GEO pages returned an access challenge during this review; accession facts were cross-checked against indexed GEO records and original publication records. Local H5AD matrices were not reopened, so their internal contents were not independently revalidated here.

## Exact repository files inspected

**Reports and schemas**

- `docs/task_10d_66_four_dataset_clustering_report.md`
- `docs/task_10d_40_analysis_suitability_matrix.md`
- `docs/task_10d_40_scientific_validation_gaps.md`
- `docs/task_10d_40_dataset_evidence_register.md`
- `docs/task_10d_37b_real_label_curation_report.md`
- `docs/task_10d_38_pairwise_training_feasibility_report.md`
- `docs/task_10d_60_dataset_availability_and_integration_report.md`
- `docs/task_10d_60_hcc_on_demand_expression_measurement_report.md`
- `docs/task_10d_60_remaining_blockers.md`
- `docs/dataset_inventory.md`
- `docs/feature_manifest.md`
- `docs/feature_store_integrity.md`
- `docs/target_universe/README.md`
- `docs/target_universe/target_universe_draft_v3.csv`
- `docs/target_universe/curated_label_proposal_v1.json`

**Current data and implementation artifacts**

- `data/processed/experiments/clustering_v1/{nsclc,pdac,hnscc,hcc}_clustering_v1.json`
- `data/processed/experiments/clustering_v1/{nsclc,pdac,hnscc,hcc}_clusters_v1.csv.gz`
- `data/precomputed_features_{nsclc,hnscc,hcc}.json`
- `data/features/nsclc_v2/nsclc_feature_store_v2.json`
- `data/processed/nsclc_v2/processing_manifest.json`
- `data/processed/nsclc_v2/specimen_patient_crosswalk.csv`
- `data/processed/hcc_v2/feature_store.json`
- `data/processed/hcc_v2/artifact_manifest.json`
- `data/processed/hcc_v2/sample_patient_crosswalk.csv`
- `data/pdac_200k_report.json`
- `data/training/nsclc_v2_3/dataset_schema.json`
- `data/training/nsclc_v2_3/endpoint_assessment.json`
- `data/training/nsclc_v2_3/pairwise_comparisons.csv`
- `backend/app/services/expression_analysis.py`
- `backend/app/api/routes/targets.py`
- `ml/data/pairwise.py`
- `ml/training/train_pairwise.py`
- `models/xgb_pairwise_v1.pkl` (absence checked; only `models/.gitkeep` is present)

H5AD files were inspected for path and byte size only; no matrix data were loaded. The project’s `.git` path is a reparse point and Git returned “Permission denied” for `git status`/repository discovery, so the complete working-tree diff could not be verified.

## Validation status and changes

- Confirmed four clustering sidecars and four label tables exist.
- Recomputed SHA-256 for each small compressed cluster label table; each matched its sidecar’s `output_sha256` and recorded byte size.
- Confirmed current clustering input file byte sizes match sidecar-recorded input sizes; did not rehash or reopen large inputs.
- Inspected sample/feature/label manifests and the current expression-analysis service; did not call application endpoints.
- No tests were run; this was a scientific evidence assessment, not a code change.
- No datasets, features, labels, source code, models, database, or Docker state were modified. **This report is the only file created.**
- No commit or push was made.

