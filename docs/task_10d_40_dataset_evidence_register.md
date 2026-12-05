# Task 10D.40 — Dataset Evidence Register

Assessment date: 2026-12-06
Purpose: trace original-study claims to public sources and current local records. “Verified” means supported by the cited source and/or recorded artifact inspection. “Partially verified” means the source describes the item but local mapping or reproducibility remains incomplete. “Unverified” is used where evidence was inaccessible or not directly rechecked. No absent fact is inferred.

## Source reference index

| Dataset | Official accession | Original study / publication | Supplementary or related source |
|---|---|---|---|
| NSCLC, GSE131907 | [NCBI GEO GSE131907](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE131907) | Ahn et al., “Single-cell RNA sequencing demonstrates the molecular and cellular reprogramming of metastatic lung adenocarcinoma,” Nature Communications (2020), PMID 32385277, DOI [10.1038/s41467-020-16164-1](https://doi.org/10.1038/s41467-020-16164-1). | GEO supplementary normalized log2(TPM-like + 1), raw UMI matrices and cell annotation; the local GEO files are listed below. |
| HCC, GSE156625 | [NCBI GEO GSE156625](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE156625) | Sharma et al., “Onco-fetal Reprogramming of Endothelial Cells Drives Immunosuppressive Macrophages in Hepatocellular Carcinoma,” Cell (2020), PMID 32976798, DOI [10.1016/j.cell.2020.08.040](https://doi.org/10.1016/j.cell.2020.08.040). | Study Table S1/S2, Fig. 1 and GEO raw MatrixMarket / scanpy object files. GEO page identifies this as part of GSE156337 and contains multiple human fetal, HCC and mouse subsets. |
| PDAC, GSE205013 | [NCBI GEO GSE205013](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE205013) | Werba et al., “Single-cell RNA sequencing reveals the effects of chemotherapy on human pancreatic adenocarcinoma and its tumor microenvironment,” Nature Communications (2023), DOI [10.1038/s41467-023-36296-4](https://doi.org/10.1038/s41467-023-36296-4); correction DOI [10.1038/s41467-023-39680-2](https://doi.org/10.1038/s41467-023-39680-2). | Original article Methods/Supplementary Data 2 and GEO 10x supplementary archive. GEO direct page access was interstitial in this session; original paper and Task 10D.22 audit were available. |
| HNSCC, GSE164690 | [NCBI GEO GSE164690](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE164690) | Kürten et al., “Investigating immune and non-immune cell interactions in head and neck tumors by single-cell RNA sequencing,” Nature Communications (2021), DOI [10.1038/s41467-021-27619-4](https://doi.org/10.1038/s41467-021-27619-4), PMID 34921143. | Original article Methods, Supplementary Table 1 and marker figure; GEO archive contains 51 barcode/feature/matrix triplets. |

## NSCLC evidence

| Claim | Evidence and local trace | Status |
|---|---|---|
| Study/accession identity | GEO title is single-cell RNA sequencing of lung adenocarcinoma; source study is Ahn et al. 2020. | Verified |
| Cohort size and specimen design | GEO/publication describe 208,506 cells, 58 samples from 44 LUAD patients across tumor, distant normal lung, normal lymph nodes, metastatic lymph nodes, brain metastases and pleural effusions. The local v2 cohort is a deliberate 22-specimen subset, not all samples. | Verified |
| Original expression representations | GEO provides raw UMI and normalized log2(TPM-like + 1) matrices separately. Local raw UMI and normalized RDS source files exist. | Verified from GEO/local files; normalized RDS contents were not reopened in this pass |
| Local v2 expression matrix | data/processed/nsclc_v2/nsclc_log1p_norm.h5ad; 88,144 × 29,634; total-count target 10,000 then natural log1p; manifest input/output hashes matched by streaming. | Verified via Task 10D.19 plus current hash checks |
| Local selected sample groups | data/processed/nsclc_v2/specimen_patient_crosswalk.csv: 22 rows, 12 patients; 10 matched T/N pairs, one normal-only and one tumor-only person. | Verified from crosswalk and Task 10D.19 |
| Cell-type specificity | v2 purposely uses all tLung cells, not a validated malignant-cell or named-lineage filter. Broad tLung includes epithelial, immune and stromal cells. | Verified |
| Cell-level expression distributions | No per-target detection-rate or expression-distribution summary was recomputed in Task 10D.40. | Unverified in this pass |

Local inputs:
- data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz — 408,736,818 bytes.
- data/raw/GSE131907_Lung_Cancer_normalized_log2TPM_matrix.rds.gz — 865,847,230 bytes.
- data/raw/GSE131907_Lung_Cancer_cell_annotation.txt.gz — 1,886,187 bytes.
- data/processed/nsclc_feat.h5ad — input SHA-256 98ffdbb7ca83e2018b30484a7eaaf0fb28db857ba2d3d21c8764cec47239c800; match confirmed.
- data/processed/nsclc_v2/processing_manifest.json and data/features/nsclc_v2/nsclc_feature_store_v2.json — output and feature provenance.

Target coverage: processing_manifest records the 11 feature symbols CD274, CTLA4, EGFR, ERBB2, ERBB3, LAG3, MET, PDCD1, TIGIT, TNFRSF9 and VEGFA. Task 10D.19 reports one source symbol per target in the selected matrix and unique cell/gene identifiers. The separate normalized GEO RDS is not used in v2.

## HCC evidence

| Claim | Evidence and local trace | Status |
|---|---|---|
| Study/accession identity | GEO GSE156625 is the HCC scRNA-seq component of the GSE156337 series; original paper is Sharma et al., Cell 2020. GEO also contains fetal-human and mouse subseries; local BSPAI files are HCC-specific. | Verified |
| Cohort design | Original paper: approximately 74,000 cells across 57 sectors from 14 HCC patients (5 HBV-negative, 9 HBV-positive) plus one healthy donor. Local crosswalk: 58 section records; 15 patientno groups, including HN1. | Verified |
| Tissue and patient grouping | Local fields distinguish NormalvsTumor=T/N, patientno, section/library IDs and separate HN1. 43 T sectors and 14 adjacent N sectors are attributed to the 14 HCC patients; HN1 is separate. | Verified by Task 10D.24 and crosswalk |
| Original annotations | Paper describes 29 Louvain clusters and marker-supported broad lineages, including fibroblast, bi-potent progenitor, B, mast, Treg, CD8, CD4, myeloid, NK/NKT, endothelial and hepatocyte groups. Local v2 cluster_lineage_map.csv maps to these published lineages. | Verified as source lineage labels, not malignant identity |
| Expression representation | GEO has raw 10x matrices and processed scanpy/Seurat objects; local raw-count reconstruction is 73,589 × 33,694, int32 CSR. The local v2 configuration normalizes raw counts to 10,000 then natural log1p. | Verified in Task 10D.24/report; matrix not reopened here |
| Local provenance | data/processed/hcc_v2/artifact_manifest.json lists all inputs/outputs. Every listed hash matched in a current streaming check. Reconstruction report's MatrixMarket path is a prior temporary path, so independent source reconstruction remains limited. | Hashes verified; re-generation source availability partially verified |
| Target mapping | data/processed/hcc_v2/target_gene_coverage.csv records one raw-count symbol match for each of 13 target symbols. ERBB3 and VEGFA alone are retained among these by the 2,000-HVG canonical checkpoint. | Verified from coverage table |
| Quantitative cell detection | No target-specific percent-detected distribution was recalculated in Task 10D.40. | Unverified in this pass |

Local files:
- data/raw/GSE156625_HCCscanpyobj.h5ad.gz — 839,086,794 bytes.
- data/processed/hcc_logcounts.h5ad — 405,610,707 bytes.
- data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad — 121,907,574 bytes.
- data/processed/hcc_v2/{artifact_manifest.json,preprocessing_config.json,sample_patient_crosswalk.csv,target_gene_coverage.csv,feature_store.json,cluster_lineage_map.csv,patient_level_feature_values.csv,patient_safety_values.csv,patient_exclusions.csv,missingness.csv}.

## PDAC evidence

| Claim | Evidence and local trace | Status |
|---|---|---|
| Study/accession identity | GSE205013; Werba et al., Nature Communications 2023, original chemotherapy/TME study. A published correction exists and is recorded above. | Verified |
| Experimental design | 27 patients and 27 tumor specimens: 10 surgical resections, 7 EUS primary biopsies, 10 image-guided liver metastasis biopsies. Seven patients received chemotherapy before collection; 20 untreated. Primary tumor chemotherapy analysis used 11 untreated and 6 treated samples, excluding liver metastases. | Verified from original paper and Task 10D.22 |
| Raw archive | data/raw/GSE205013_RAW.tar — 2,106,501,120 bytes; Task 10D.22 reports 27 complete 10x triplets. These are filtered Cell Ranger matrices despite RAW in archive name. | Verified by prior archive audit; archive not extracted in this pass |
| Local expression objects | data/processed/pancreatic_f32_raw.h5ad 308,181 × 36,601; normalized object 282,767 × 32,691; active checkpoint 200,000 × 2,000 with 27 sample_id groups. | Verified by Task 10D.22; matrices not reopened in this pass |
| Preprocessing | Existing logs record QC/filtering, total-count normalization and log1p. Full normalized object lacks sample/patient/tissue/treatment obs columns; active checkpoint lacks patient/tissue/treatment and cell annotation. | Verified in Task 10D.22 |
| Target mapping | Five clinical symbols uniquely map in every archive feature table and full normalized matrix; only CTLA4 remains in active HVGs. | Verified in Task 10D.22 |
| Cell identity and normal reference | Original paper reports cell annotations, but local matrices do not map them to local cells. No normal-pancreas reference is staged. | Verified as local gap |
| Target detection distributions | No per-target cell-level detection rate recomputed in Task 10D.40. | Unverified in this pass |

## HNSCC evidence

| Claim | Evidence and local trace | Status |
|---|---|---|
| Study/accession identity | GSE164690; Kürten et al., Nature Communications 2021, PMID 34921143, DOI 10.1038/s41467-021-27619-4. | Verified |
| Cohort design | GEO and paper: six HPV-positive and twelve HPV-negative treatment-naïve cases; 51 libraries, 18 PBL, 18 CD45-positive tumor fractions and 15 CD45-negative tumor fractions. HN02–HN04 lack CD45-negative libraries. | Verified by GEO/article and Task 10D.23 |
| Original processing | Cell Ranger 3.0 human GRCh38 plus HPV16 reference, count matrix; QC (<200 genes, >5,000 genes or >10% mitochondrial removed), normalize 10,000/cell, log normalize, HVGs, regression/scaling/clipping; marker-supported clustering and InferCNV-based epithelial malignant/normal distinction using PBL baseline. | Verified from article Methods |
| Local source archive and matrices | data/raw/GSE164690_RAW.tar is 753,121,280 bytes, 153 members; prior audit maps 51 triplets. Local raw object: 151,680 × 33,545; Leiden checkpoint 143,441 × 33,545; scaled/HVG checkpoint 143,441 × 2,000. | Verified from Task 10D.23 |
| Source/local cell count discrepancy | GEO/paper summary is 134,606, local raw object 151,680, and local filtered/Leiden object 143,441. The exact sample/filter reason for both differences has not been reconciled. | Verified discrepancy; cause unverified |
| Cell annotations | Original paper describes marker-based cell identities and InferCNV epithelial classification, but local 27 Leiden IDs are not shown to map to the article's populations; local sample/fraction crosswalk is not persisted. | Partially verified |
| Expression values | Prior chunked scans found integer count-scale values in raw and Leiden checkpoint; feature builder nevertheless used raw counts against log-count feature definitions. The scaled HVG object is not a replacement full-gene expression matrix. | Verified by Task 10D.23 |
| Target mapping | Previous raw-object audit reports one match for each of 12 legacy feature-store target symbols. No normalized, target-complete, provenance-linked v2 store exists. | Verified by prior audit |
| Target detection distributions | Not recalculated in Task 10D.40. | Unverified in this pass |

## Target symbol register

NCBI Gene records support the official symbols, identifiers and role distinctions below. The 11 feature-universe genes are marked “feature”; the remaining genes occur in current clinical-candidate records. Expression coverage still depends on the dataset-specific measured matrix.

| Symbol | NCBI Gene ID | High-level biological role | BSPAI use |
|---|---:|---|---|
| CD274 | 29126 | PD-L1 ligand; interacts with PD-1 encoded by PDCD1 | feature |
| CTLA4 | 1493 | inhibitory immune receptor | feature |
| EGFR | 1956 | receptor tyrosine kinase | feature |
| ERBB2 | 2064 | ERBB-family receptor tyrosine kinase | feature |
| ERBB3 | 2065 | ERBB-family receptor, kinase-impaired | feature |
| LAG3 | 3902 | inhibitory immune receptor | feature |
| MET | 4233 | receptor tyrosine kinase | feature |
| PDCD1 | 5133 | PD-1 inhibitory receptor; distinct from CD274/PD-L1 | feature |
| TIGIT | 201633 | inhibitory immune receptor | feature |
| TNFRSF9 | 3604 | 4-1BB/CD137 co-stimulatory receptor | feature |
| VEGFA | 7422 | angiogenic growth factor ligand | feature |
| CD3E | 916 | T-cell receptor complex subunit | clinical candidates |
| CEACAM5 | 1048 | cell-surface glycoprotein/adhesion molecule | clinical candidates |
| IL2 | 3558 | cytokine ligand | clinical candidates |
| LGR5 | 8549 | G-protein-coupled receptor / stem-cell marker receptor | clinical candidates |
| TGFB1 | 7040 | transforming growth factor beta ligand | clinical candidates |
| TGFB-pathway | — | pathway-level label, not a gene symbol | clinical candidate; must not be treated as one gene |

The current candidate inventory is defined in docs/feature_availability_matrix.csv and docs/target_universe/clinical_four_indication_draft_v3.csv. Gene-symbol mapping is not evidence that the pair is an approved bispecific, that both targets are co-expressed in the same cell, or that the intervention works in that indication.
