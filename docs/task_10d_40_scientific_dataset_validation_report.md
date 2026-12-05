# Task 10D.40 — Scientific Validation of Four BSPAI Datasets

Assessment date: 2026-12-06
Scope: source fidelity, sample provenance, expression processing, annotations, target coverage, reproducibility, and analysis-specific suitability. No model training or clinical ranking was performed.

## Executive decision

| Dataset | Overall scientific decision | What the current evidence supports |
|---|---|---|
| NSCLC — GSE131907 | **ACCEPTED WITH LIMITATIONS** | Descriptive expression and same-cell co-expression in the verified tumor-origin subset; paired tumor-versus-distant-normal analysis at patient level is supportable with explicit sample masks and caveats. Broad tumor-microenvironment measurements are not malignant-cell-specific. |
| HCC — GSE156625 | **ACCEPTED WITH LIMITATIONS** | Descriptive expression and paired tumor-versus-adjacent-normal analysis with source patientno grouping; broad original-study lineages can support carefully scoped cell-type descriptions. Patient-pair feature coverage and selected-cluster interpretation remain limited. |
| PDAC — GSE205013 | **REVIEW REQUIRED** | The archive and count matrices support a future descriptive analysis after tissue, treatment, sample identity and cell annotation crosswalks are completed. Current local checkpoints do not preserve enough information for those comparisons. |
| HNSCC — GSE164690 | **REVIEW REQUIRED** | Source case and library-fraction structure is known and raw count objects exist. The local raw object differs in cell count from the publication summary; original QC/annotation mapping and a case-fraction crosswalk must be resolved before cell-specific comparisons. PBL is not normal head-and-neck tissue. |

**Clinical outcome prediction: REJECTED for all four datasets in their current BSPAI state.** Task 10D.37B found 28 candidate records, zero accepted labels and zero accepted pairwise comparisons. None of the expression cohorts supplies a supervised clinical outcome endpoint, and expression values do not establish therapeutic efficacy.

These are dataset-and-use decisions, not a claim that any cancer dataset is universally unsuitable. Analysis-specific decisions appear in the suitability matrix.

## Methods and scope

Read-only review combined original GEO series records, primary publications, existing task reports, source archives and local manifests/artifacts. I used streamed SHA-256 reads and small metadata/CSV/JSON reads where practical. I did not load multiple AnnData matrices, perform cell-level differential expression, calculate new cell detection distributions, run batch-correction, PCA, clustering, or preprocessing.

The current desktop Python environment lacks h5py, AnnData and pyreadr, and Rscript is unavailable. Therefore the large H5AD/RDS matrix contents were not reopened in this pass. Matrix-scale and count-quality statements explicitly identified as prior audit results are attributed to those existing reports; they are not presented as newly calculated results. GEO direct page requests encountered an access interstitial, but accession metadata were available from GEO-indexed records and primary papers. Supplementary files not staged or not independently reopened are identified as unresolved.

## Original study and local representation

### NSCLC — GSE131907

**Original experiment.** GEO and Ahn et al. describe single-cell RNA sequencing of lung adenocarcinoma (LUAD), not an unstratified pan-NSCLC cohort: 208,506 cells from 58 samples and 44 patients. Specimens span primary tumor, distant normal lung, normal lymph node, metastatic lymph node, metastatic brain and malignant pleural effusion. GEO lists both raw UMI matrices and a separate normalized log2(TPM-like + 1) representation. The GEO summary distinguishes an 11-tumor/11-distant-normal surgical subset from additional metastatic/advanced-disease samples. These tissue contexts must not be pooled as a single tumor population.

**Local representation.** The source-derived local count object used for NSCLC v2 is 88,144 × 29,634, 142,739,272 stored nonzero values, integer count scale, and 22 specimen aliases: 45,149 tLung cells and 42,995 nLung cells. It is a selected subset, not the full 208,506-cell GEO cohort. It contains 10 matched tumor/normal patient pairs, one normal-only patient and one tumor-only patient (12 source patients in the crosswalk). All 11 feature target symbols are recorded in the processing manifest. No cell-type label was used as a selector by v2.

The v2 matrix is generated from raw counts by per-cell total normalization to 10,000 followed by natural log1p. This is not GEO’s deposited log2(TPM-like + 1) matrix, and the report says it was not normalized twice. Current streaming SHA-256 checks matched the local input and normalized output to the v2 processing manifest. The output hash is adfd43d6174ea033aec427f2ef5dfae687956ea7e8246f5adc0cac79f56223d1; the raw input hash is 98ffdbb7ca83e2018b30484a7eaaf0fb28db857ba2d3d21c8764cec47239c800.

**Limitations.** The paired normal is distant lung from patients with LUAD, not a healthy-donor cohort. Tumor-origin tLung captures malignant, immune, stromal and epithelial cells. It is not a malignant-cell mask. The local v2 feature store contains eight candidate target-pair rows and is explicitly marked training_ready=false. Gene-level measured detection fractions and cross-patient/batch effects were not recalculated in this task.

**Decision: ACCEPTED WITH LIMITATIONS** for broad, patient-aware descriptive expression and same-cell co-expression using the v2 tumor-origin mask; paired tumor-versus-distant-normal analysis is supportable if patient is the unit and each tissue mask is explicit. **REVIEW REQUIRED** for malignant-cell- or lineage-specific claims. **REJECTED** for clinical outcome prediction.

### HCC — GSE156625

**Original experiment.** Sharma et al. report approximately 74,000 cells from 57 sectors belonging to 14 HCC patients (5 HBV-negative and 9 HBV-positive), plus a separate healthy donor. Tumor and adjacent-normal liver samples were collected. GEO GSE156625 is part of the GSE156337 study series and includes human HCC, fetal-liver and mouse-liver materials; the local BSPAI object is the HCC human subset, not the entire multi-organ/species series. The original study used Cell Ranger counts and Scanpy/Seurat downstream processing and annotated 29 broad Louvain lineages using marker genes and Garnett.

**Local representation.** The local crosswalk has 58 section/library records, 15 source patientno groups (14 HCC patients plus HN1 healthy donor), and 58 library-level patient_id values. Source metadata distinguish tumor T, adjacent normal N and the separate HN1 donor. There are 43 tumor sectors, 14 matched adjacent-normal sectors and HN1 normal tissue; all 14 HCC patientno groups have both T and adjacent N. The v2 package explicitly groups by patientno and excludes HN1 from matched-patient safety calculations. The original 29-cluster lineage map is retained as broad source-derived lineage annotation; it does not make all hepatocytes malignant.

The raw-count reconstruction report records a 73,589 × 33,694 CSR int32 matrix, nonnegative integer counts, barcode alignment and a source-matrix hash check. Its temporary source MatrixMarket path is outside the repository, so reconstruction cannot be independently repeated from that exact input in the current checkout. Current SHA-256 verification matched every listed HCC v2 artifact-manifest input and output, including raw reconstruction, log-count input, feature store, crosswalk, config and coverage table. The HCC canonical 2,000-HVG PCA checkpoint retains only ERBB3 and VEGFA among the 13 audited candidate/clinical targets; v2’s all-gene raw-count path avoids that HVG coverage loss.

**Limitations.** 58 sections are not 58 independent patients. Tissue T denotes tumor tissue, not proof each cell is malignant. Adjacent liver is not healthy donor liver. V2 has nine pair feature rows and 10 explicit missing patient-pair exclusions; coverage differs by pair. The selected top clusters per target are based on source lineages and target expression; any target-enriched cluster analysis must disclose selection and avoid presenting it as unbiased abundance or efficacy. No new per-cell target detection rates or batch-effect analysis were calculated here.

**Decision: ACCEPTED WITH LIMITATIONS** for descriptive patientno-level expression, matched T-versus-N transcript contrasts, and broad source-lineage descriptions with the stated limitations. **REVIEW REQUIRED** for malignant-cell-specific or pair-level selected-cluster interpretations. **REJECTED** for clinical outcome prediction.

### PDAC — GSE205013

**Original experiment.** Werba et al. describe a prospective cohort of 27 patients and 27 specimens: 10 surgical resections, 7 EUS-guided primary-tumor biopsies and 10 image-guided liver-metastasis biopsies. Seven patients had chemotherapy before collection and 20 were untreated. Their primary-tumor treatment comparison used 11 untreated and 6 treated specimens and excluded liver biopsies. The study includes treatment/site heterogeneity and source cell annotations in its analysis and supplementary material. A later analysis describes 18 primary samples and 9 liver metastases; that grouping does not remove the treatment heterogeneity.

**Local representation.** The GEO supplementary archive is data/raw/GSE205013_RAW.tar (2,106,501,120 bytes); Task 10D.22 audited 27 complete 10x feature/barcode/matrix triplets. Despite RAW in its filename, the report identifies these as filtered Cell Ranger count matrices. Local processed objects include a 308,181 × 36,601 sparse count matrix and a 282,767 × 32,691 normalized/log1p object. The existing preprocessing log records QC, total-count normalization and log1p, but the full normalized object lacks sample_id, patient, tissue and treatment columns. The active 200,000 × 2,000-HVG checkpoint has 27 sample_id values but no verified patient/tissue/treatment/cell-type columns. Its sample field with values 0/1/2 is a processing batch field, not a biological grouping variable.

All five current clinical target symbols were uniquely mapped in each raw archive feature table and occur in the full normalized object. Only CTLA4 is retained in the active 2,000-HVG object; absence of other targets from this HVG subset is not evidence of non-expression. No validated PDAC feature store or normal-pancreas reference exists.

**Limitations.** Patient-level and per-cell tissue/treatment mapping is not staged in the active local objects. The original study’s annotations are not mapped onto the project’s distinct processed cell objects. Primary and liver-metastatic specimens and pre/post-chemotherapy states cannot be pooled as one tumor estimand. No per-target cell detection rates, sample-level outlier assessment or cross-batch effect model was calculated in this task.

**Decision: REVIEW REQUIRED** for descriptive expression, same-cell co-expression, cell-type-specific analyses and target-pair biology until sample/patient/tissue/treatment and original annotation crosswalks are restored and validated. **REJECTED** for tumor-versus-normal comparison because no normal-pancreas reference is staged, and **REJECTED** for clinical outcome prediction.

### HNSCC — GSE164690

**Original experiment.** Kürten et al. describe 6 HPV-positive and 12 HPV-negative treatment-naïve HNSCC cases with matched peripheral blood. The experiment contains 51 libraries: 18 PBL, 18 tumor-derived CD45-positive immune fractions and 15 tumor-derived CD45-negative non-immune fractions; HN02–HN04 lack a CD45-negative library. The source paper reports 134,606 cells and combines immune/non-immune tumor fractions to study tumor microenvironment heterogeneity and interactions. It states that CD45-negative cells came from tumor specimens; peripheral blood was used as a baseline, not as healthy head-and-neck tissue. Original processing used Cell Ranger counts, gene/cell QC, per-cell normalization to 10,000, log normalization, variable gene selection, regression/scaling for downstream PCA/clustering, and marker-supported cell annotation.

**Local representation.** data/raw/GSE164690_RAW.tar is 753,121,280 bytes, with 153 members (51 triplets). Existing audit records report data/processed/hnscc_raw.h5ad at 151,680 × 33,545 raw-count scale; the Leiden checkpoint is 143,441 × 33,545, and the 2,000-HVG PCA object is 143,441 × 2,000. The local raw count scan recorded 193,410,908 nonzero values with no fractional or nonfinite values; the cluster checkpoint scan similarly found no fractional or nonfinite counts. The 151,680 raw cells exceed the publication’s 134,606 by 17,074, and the 143,441 post-filter checkpoint also exceeds it by 8,835. The difference is not reconciled to the exact GEO member selection and original QC filters in the current project report.

The local sample field encodes GSM/HN labels and source fractions can be reconstructed from archive/GEO names, but no persistent GSM-to-case-to-fraction crosswalk exists. The current 27 Leiden IDs are computational clusters, not validated cell types. Legacy features used raw UMI counts against a log-expression schema, lacked verified fraction filters, and all nine rows lacked safety_score. The 2,000-HVG PCA object is scaled and cannot replace a full-gene log-expression matrix for target activity.

**Limitations.** CD45-positive/negative are FACS fractions, not individual cell types. Cell-type identity requires the original annotation mapping or independent marker validation. PBL is not a normal organ reference. The mismatch in local versus published cell counts requires source-file/barcode/filter reconciliation before rates, compositions or reproducibility claims.

**Decision: REVIEW REQUIRED** for descriptive expression, co-expression, cell-type-specific analyses and target-pair biology until source counts, cell inclusion and case/fraction mapping are reconciled and the expression scale is made explicit. **REJECTED** for tumor-versus-normal tissue comparison and clinical outcome prediction.

## Target gene validation and interpretation

The BSPAI feature-availability universe uses 11 canonical human symbols. NCBI Gene/HGNC records confirm the official gene symbols and distinct molecular roles listed in the evidence register. Additional clinical-candidate rows contain IL2, LGR5, TGFB1, CD3E and CEACAM5; TGFB-pathway is a pathway label, not a gene symbol. A target-symbol match means the gene is represented in a matrix, not that it is detected in every population, accessible at the cell surface, therapeutically causal, or a validated drug target in the sampled indication.

For the immune checkpoint names, CD274 encodes PD-L1, a ligand; PDCD1 encodes PD-1, a receptor. They are distinct genes and are not interchangeable. CTLA4 is an inhibitory receptor; LAG3 and TIGIT are inhibitory receptors; TNFRSF9/4-1BB is a co-stimulatory receptor. Expression estimates from scRNA-seq are RNA abundance in the sampled cell populations, not protein abundance, target engagement, efficacy, or clinical benefit.

Dataset-level mapping evidence differs:
- NSCLC v2 manifest records all 11 feature symbols in its full-gene selected subset.
- HCC v2 coverage records one raw-count symbol match for all 13 audited candidate/clinical symbols; only ERBB3 and VEGFA survive the canonical 2,000-HVG checkpoint.
- PDAC archive feature tables and the full normalized matrix contain the five clinical candidate symbols uniquely; the HVG checkpoint contains CTLA4 only.
- HNSCC previous raw-object audit reports one match for each of 12 legacy-store target symbols, but current feature values are not valid simply because their genes map.

## Statistical and reproducibility assessment

- **Independent groups:** NSCLC uses 12 people across 22 specimens, with 10 matched pairs; tumor expression has 11 tumor-bearing people. HCC has 14 paired HCC patientno groups plus separate HN1. PDAC’s original cohort has 27 patients, but local sample-to-patient/site/treatment links are not preserved in its active matrices. HNSCC has 18 cases and 51 libraries; its independent unit is HN case, not GSM or cell.
- **Batch and covariates:** no new batch effect model, outlier test, pseudobulk test, or inferential comparison was run. Known potential confounders include tissue/site and metastatic status in NSCLC; viral status, tissue section and patient in HCC; treatment, biopsy/resection and primary/liver site in PDAC; and HPV status, fraction, case and sequencing library in HNSCC.
- **Missingness and zeros:** raw single-cell matrices are sparse by design. The available reports document count quality checks for NSCLC, HCC, PDAC and HNSCC but this task did not recalculate gene-wise zero fractions or per-target detection rates. No absence-of-expression conclusion is made from a target missing in an HVG subset.
- **Reproducibility:** NSCLC v2 input and output hashes match its processing manifest. Every file listed in the HCC v2 artifact manifest was streamed and matched its recorded SHA-256. PDAC/HNSCC do not have a comparable validated indication-specific feature package with complete provenance. The HCC reconstruction report’s source MatrixMarket file resides at a prior temporary path, limiting independent reconstruction.
- **Tool limits:** no h5py, AnnData or pyreadr package is available in the current desktop Python environment, and Rscript is unavailable. Full matrices were not loaded in this pass. GEO page requests encountered an access interstitial; indexed official accession data and accessible primary articles supplied the source facts above. Full supplements were not newly downloaded.

## Required corrective actions

1. Keep source raw counts, GEO normalized matrices, BSPAI-normalized matrices and PCA-scaled matrices clearly separated by layer and manifest; never normalize a processed log matrix again.
2. Reconcile HNSCC local barcodes and cell counts against the exact GEO sample triplets and original paper QC. Persist the 51-library GSM-to-case-to-fraction crosswalk.
3. Restore PDAC per-cell and per-sample patient/tissue/treatment annotation and map study cell-type annotations to local barcodes; do not treat processing batch as biological group.
4. Preserve NSCLC's explicit tLung/nLung and patient crosswalk; use patient-level inference and state that tLung is mixed tumor microenvironment.
5. Preserve HCC's patientno/T/N/HN1 distinctions and record that T does not establish malignant identity for every cell; retain exclusions rather than imputing sparse patient-pair values.
6. Record per-target detection fraction and distribution by patient/tissue/population using one matrix at a time, with versioned QC outputs and documented filters.
7. Validate target symbols/IDs and alias conversion for each source feature table; keep the pathway pseudo-target TGFB-pathway separate from gene symbols.
8. Keep clinical labels and efficacy claims blocked until a common endpoint and provenance are approved. No expression analysis can supply them.

## Prior source references

The full evidence register gives primary-source URLs, local file paths, hash checks and status-by-status limitations. Key original sources:
- GEO GSE131907 and Ahn et al., Nature Communications 2020, DOI 10.1038/s41467-020-16164-1.
- GEO GSE156625 and Sharma et al., Cell 2020, DOI 10.1016/j.cell.2020.08.040.
- GEO GSE205013 and Werba et al., Nature Communications 2023, DOI 10.1038/s41467-023-36296-4; correction DOI 10.1038/s41467-023-39680-2.
- GEO GSE164690 and Kürten et al., Nature Communications 2021, DOI 10.1038/s41467-021-27619-4.

## Validation record and changes

Read-only inspections included Task 10D.14, Task 10D.17–10D.24, Task 10D.28, Task 10D.37B, Task 10D.38, relevant manifests/crosswalks/coverage tables, target feature universe, dataset files and original-source metadata. Streamed hash validation matched the NSCLC v2 input/output and all listed HCC v2 artifact-manifest inputs/outputs. Metadata and CSV summaries were read without loading full matrices.

No tests were run because no code changed. No model, prediction, PCA, clustering, large-memory preprocessing, label change, database operation or Docker operation was performed. Only the four requested documentation files are being added. Git status and git diff --check fail at the project root with “fatal: this operation must be run in a work tree”; no Git metadata repair was attempted.
