# Task 10D.40 — Scientific Validation Gaps

Assessment date: 2026-12-06
This is a closure register for unresolved source, sample, matrix, annotation, target and statistical evidence. Statuses describe current local BSPAI evidence, not whether the original study performed the experiment.

## Cross-dataset gaps

| Gap | Status | What is known | Evidence still required |
|---|---|---|---|
| Independent re-open of all large AnnData matrices in this task | Blocked | Current desktop Python has no h5py, AnnData or pyreadr; Rscript is unavailable. Existing reports and streaming hashes were available. | Use the project’s pinned analysis environment or isolated read-only reader, inspect one matrix at a time, record package versions and backed/chunked reads. |
| GEO supplementary files independently re-downloaded and hash-matched | Partially available | Local archives/files and previous audit hashes/size records exist. HCC source archive and PDAC/HNSCC tar members were audited in prior tasks. GEO direct pages returned an access interstitial during this session. | Retrieve from official GEO using an authorized source path; record URL, retrieval date, exact byte size and SHA-256. Do not substitute an unofficial mirror without marking it. |
| Per-target cell detection fraction and expression distributions | Missing | Gene symbol coverage is established for each current target set; prior reports include general count integrity scans. No per-target, per-patient, per-tissue detection distribution was recalculated here. | Calculate nonzero/detected-cell fractions and robust distributions by biological patient, tissue and allowed population from the correct raw/normalized matrix; no cell-level pseudo-replication. |
| Cross-dataset unit harmonization | Missing | Platforms, source matrices, tissues, cohorts, annotations and normalization differ. | Define within-dataset estimands; do not compare raw means across studies without justified harmonization and independent validation. |
| Clinical prediction labels | Blocked | Task 10D.37B: 28 candidates, zero accepted labels, zero comparisons and no validated endpoint. | An approved endpoint, primary-source outcome protocol, program-to-feature crosswalk, independent groups and external evaluation set. |

## NSCLC — GSE131907

| Gap | Status | Current evidence / impact | Required action |
|---|---|---|---|
| Scope of cohort represented by local v2 | Available and verified | 88,144 cells, 22 specimens, 12 patients; this is not the full 208,506-cell / 58-sample GEO series. | Keep scope statement and sample inclusion list with all result artifacts. |
| Patient and tumor/normal crosswalk | Available and verified | 10 matched pairs, one tumor-only and one normal-only; sample and GEO accessions are crosswalked. | Use patient as independent unit; keep unmatched rows explicit. |
| Original normalized GEO matrix versus BSPAI transform | Available and verified | GEO separately provides log2(TPM-like + 1); local v2 derives natural-log1p after per-cell total normalization from integer UMI counts. Hashes match the processing manifest. | Preserve separate layer names and transformation metadata; do not substitute/re-normalize silently. |
| Cell-type and malignant-cell masks | Partially available | Original annotation file exists; v2 uses all tLung cells and makes no malignant-cell assertion. | If lineage-specific analysis is planned, independently map labels and validate markers/CNV malignancy classification against exact cell barcodes. |
| Distribution/QC by target and patient | Missing | General raw count validity was previously checked; target detection distribution not recalculated. | Produce patient-level detection and expression summaries with explicit scale and no cell-as-independent inference. |
| Inferential batch effect/outlier analysis | Missing | No such analysis run in Task 10D.40. | Predefine covariates and paired/pseudobulk analysis; inspect patient and tissue outliers before significance testing. |
| Clinical outcome prediction | Blocked | No accepted endpoint or comparison. | Remains blocked independent of expression completeness. |

## HCC — GSE156625

| Gap | Status | Current evidence / impact | Required action |
|---|---|---|---|
| Patient identity versus specimen count | Available and verified | 58 sections map to 14 HCC patientno groups plus HN1; 58 patient_id values are library-level. | Continue grouping by patientno and identify HN1 separately. |
| Tissue origin | Available and verified | 43 tumor sectors, 14 matched adjacent-normal sectors and one healthy donor. | Keep T/N/HN1 masks distinct; define estimand per use. |
| Raw reconstruction source availability | Partially available | Reconstruction report records exact source matrix hash and barcode alignment, but original MatrixMarket source path was a prior temporary directory. Current artifact input/output hashes all match. | Stage or reacquire original GEO count matrix read-only and rerun byte-level provenance check before claiming fully reproducible reconstruction. |
| Broad cell lineage annotation | Available and verified | Original paper publishes 29 marker-supported lineages; local v2 map records them. | Retain as broad lineage annotation only; validate current barcode-to-cluster alignment whenever source object changes. |
| Malignant cell identity | Partially available | Tissue T and hepatocyte/epithelial lineage do not alone establish malignancy. | Require validated CNV/pathology/mutation or an author-supported malignant cell annotation for malignant-cell-specific claims. |
| Patient-pair target coverage | Partially available | Nine feature rows and ten explicit missing patient-pair exclusions; target symbols map once each. | Keep missingness explicit; do not impute; report pair-specific patient denominator. |
| Per-gene detection/batch analysis | Missing | No target detection rates, outlier review or inferential batch model recalculated. | Analyze per patient and tissue using raw counts plus the recorded log transform; account for patient and library/section structure. |
| Clinical outcome prediction | Blocked | Equal legacy phase ranks and no accepted endpoint. | Remains blocked. |

## PDAC — GSE205013

| Gap | Status | Current evidence / impact | Required action |
|---|---|---|---|
| Sample-to-patient/site/treatment crosswalk in active AnnData | Missing | GEO/source article identify 27 patients, 27 samples, multiple biopsy sites and treatment status; active normalized/checkpoint objects do not retain complete identifiers. | Persist GEO GSM/sample → P01-P27 patient → primary/liver-metastasis site → pre/post treatment mapping from source metadata and supplementary tables. |
| Cell identity mapping | Missing | Original study annotated biology, but those annotations are not mapped to project’s processed barcodes. | Obtain original cell annotation/sample tables and validate mapping to exact barcode IDs. |
| Active HVG target coverage | Partially available | Five targets map in source and full normalized matrix; only CTLA4 remains in 2,000-HVG checkpoint. | For future expression analyses, use source count/full-gene data and preserve required targets; do not claim absence from HVG means non-expression. |
| Sample-level expression variability | Missing | Full normalized object lost sample/patient/treatment obs columns; 200k checkpoint has sample IDs but no tissue/treatment context. | Reconstruct a versioned source-preserving object only after mapping is approved; no training or features implied. |
| Normal pancreas | Missing | No normal-pancreas source staged. | Do not run tumor-versus-normal or safety analysis until appropriate normal pancreas data and cross-study provenance are approved. |
| QC/outlier/batch effects | Partially available | Existing processing logs document QC/normalization; three processing-batch values do not establish biological batch. | Resolve sample mapping first, then review per-patient QC and batch/site/treatment confounding. |
| Clinical outcome prediction | Blocked | Candidate phase ranks do not define a shared efficacy endpoint. | Remains blocked. |

## HNSCC — GSE164690

| Gap | Status | Current evidence / impact | Required action |
|---|---|---|---|
| GEO/publication versus local cell count | Missing | GEO/paper report 134,606 cells; local raw object 151,680 and local filtered object 143,441. | Reconcile exact 51 library contents, barcode inclusion, QC thresholds and any added/removed cells. |
| GSM/case/fraction map | Partially available | Archive names and GEO titles recover 18 cases and 51 fractions; local sample field carries GSM/HN but there is no persistent crosswalk. | Persist and validate exact map before sample or fraction comparisons. |
| Fraction versus cell type | Available and verified | CD45+/CD45− are sorted tumor-derived fractions; PBL is matched blood. None is a fine cell-type annotation. | Keep fraction labels distinct from marker-based cell identities. |
| Original cell type and malignancy annotation transfer | Partially available | Paper uses marker assignments and InferCNV epithelial distinction; local Leiden cluster IDs are not mapped to these author populations. | Obtain source annotation tables, map exact cell IDs, verify marker/CNV evidence; do not infer cell type from Leiden ID alone. |
| Count versus log-expression scale | Available and verified | Current raw and Leiden objects are count-scale; previous scan found integer nonnegative finite nonzero values. Legacy builder uses raw counts against log feature schema. | Keep feature store blocked. After count reconciliation, generate an explicitly normalized/log1p full-gene representation only through approved future work. |
| Normal tissue reference | Missing | Study has matched PBL, no normal head-and-neck tissue. | No tumor-normal or safety-score inference using PBL. |
| Case-level target detection and batch effects | Missing | No per-target per-case detection distribution or inferential batch evaluation performed. | First reconcile cell membership, then summarize at HN case and fraction level, account for HPV and library effects. |
| Clinical outcome prediction | Blocked | No accepted labels/comparisons or linked clinical outcomes. | Remains blocked. |

## Reproducibility and statistical gate

Before any comparative expression claim, each dataset-specific analysis must record:

- Source accession, exact downloadable file URL, retrieval date, source file checksum, and any accession version/update.
- Cell and gene identifiers before/after filters; duplicated/ambiguous symbol mapping and alias policy.
- Raw-count layer and normalized layer definitions; transformation exactly once.
- Per-sample QC, target detection rates, nonzero/zero distributions, mitochondrial/library metrics and exclusions.
- Source sample/patient/tissue/treatment crosswalk and independent biological group count.
- Annotation source, barcode mapping rate, marker evidence and unresolved labels.
- Batch/covariate assessment and patient-level statistical unit.
- Output manifest, deterministic settings, code revision/hash and artifact hashes.

No item in this checklist authorizes supervised training. Clinical ranking requires the independent endpoint/provenance gate in Task 10D.37B/38.
