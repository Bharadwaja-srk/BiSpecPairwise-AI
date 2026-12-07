# Task 10D.71 — HCC Independent Validation and Reproducibility Assessment

**Assessment date:** 2026-12-06
**Dataset under assessment:** BSPAI HCC clusters from GSE156625
**Independent comparator:** HCC single-cell cohort GSE149614
**Final decision:** **PARTIAL BIOLOGICAL SUPPORT**. Independent data support several broad cell-lineage marker patterns, but the 21 BSPAI clusters are not independently validated as a cell-type taxonomy. Further review is required before using biological cell-type labels.

## Executive decision

Task 10D.70 was completed and its inputs, joins, marker calculations, cluster ratings, and caveats were reviewed for consistency before this assessment began. No independent qualified human biological review was supplied; this report is an evidence assessment, not scientific-owner approval.

The public processed GSE149614 cohort is suitable for a limited independent marker-level comparison: its metadata and gene-by-cell count matrix contain 71,915 exactly matched cells from 10 HCC patients and 21 samples, with six broad celltype labels. We streamed the count matrix, verified all 54 marker-panel genes occur exactly once, and found that broad hepatocyte, endothelial, fibroblast, myeloid, T/NK, and B-cell marker panels are enriched in their corresponding GEO celltype groups. Patient-level summaries show these marker patterns across multiple independent patients in GSE149614.

This provides independent **broad-lineage marker concordance** with selected BSPAI clusters. It does not establish one-to-one cluster reproducibility, prove identical cell populations, validate tumor malignancy, or justify transferring labels. GSE149614's annotation is coarse: it merges T and NK, and has no separate mast-cell, Treg, or progenitor label. The BSPAI clusters with internal T/NK conflicts and the heavily patient-concentrated hepatocyte-like clusters remain unresolved.

## Reference selection and provenance

### Primary independent HCC cohort

Lu et al. profiled more than 70,000 single-cell transcriptomes from 10 HCC patients across non-tumor liver, primary tumor, portal-vein tumor thrombus (PVTT), and metastatic lymph-node sites. The study's processed expression data are public under GEO GSE149614; its raw sequencing data are controlled-access at EGA EGAC00001001616. The publication and GEO accession are distinct from Sharma et al.'s GSE156625 source study. No participant-level cross-study key is publicly supplied, so participant overlap cannot be definitively excluded.

- Original study: [Lu et al., Nature Communications 2022, DOI 10.1038/s41467-022-32283-3](https://doi.org/10.1038/s41467-022-32283-3).
- Authoritative processed-data record: [NCBI GEO GSE149614](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE149614).
- Processed files: GSE149614_HCC.metadata.updated.txt.gz and GSE149614_HCC.scRNAseq.S71915.count.txt.gz in the [GEO supplementary directory](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE149nnn/GSE149614/suppl/).
- The public GEO metadata supplied 6 celltype labels: T/NK, Hepatocyte, Myeloid, B, Endothelial, and Fibroblast. These source-file labels were used as provided. GEO lists the metadata as submitter-supplied processed data; the exact celltype annotation protocol and reviewer process for the metadata column are not fully specified in the GEO record. They are therefore an independent cohort reference with annotation-provenance limitations, not a gold-standard atlas.

### Independent marker references

- MacParland et al. profiled 8,444 cells from five healthy human liver donors and used gene expression, flow cytometry, and immunohistochemistry to characterize broad liver populations: [Nature Communications, DOI 10.1038/s41467-018-06318-7](https://doi.org/10.1038/s41467-018-06318-7); [GEO GSE115469](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE115469).
- Aizarani et al. published the human liver-cell atlas GSE124395 with cell-type markers and human liver samples: [Nature, DOI 10.1038/s41586-019-1373-2](https://doi.org/10.1038/s41586-019-1373-2); [GEO GSE124395](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE124395).
- The [HuBMAP/Azimuth Human Liver reference](https://azimuth.hubmapconsortium.org/references/) integrates five published liver studies and documents broad/finer lineage marker sets. It is independent marker provenance, not an expression matrix integrated into this comparison.
- The same-study annotation for BSPAI's HCC cells remains Sharma et al., GSE156625; it is not independent validation of those cells: [Cell, DOI 10.1016/j.cell.2020.08.040](https://doi.org/10.1016/j.cell.2020.08.040).

## Independent reference artifact verification

The GEO supplementary files were downloaded for this read-only comparison to the execution environment's temporary directory only; they were not written into the project or retained as project data.

| Reference artifact | Verified content | SHA-256 |
|---|---|---|
| GSE149614_HCC.metadata.updated.txt.gz | 71,915 rows; 8 columns; unique Cell IDs | 4c547861aec44be917ed2340645d6b30009fff4c77853e878fd61c037bc6e8c8 |
| GSE149614_HCC.scRNAseq.S71915.count.txt.gz | 25,712 gene rows × 71,915 cell columns; 54 selected marker rows unique and present | 6010d634ad9a22f30b3331d2dfbbdd7934b52aae54e25182d93c69c451ab46bf |

The count-matrix header cell identifiers matched the metadata Cell field exactly, with no duplicates or missing cells. The metadata included 21 sample labels, 10 patient labels, and these counts:

| GEO metadata grouping | Cells |
|---|---:|
| Tumor | 34,414 |
| Normal | 28,687 |
| PVTT | 5,971 |
| Lymph | 2,843 |

The six celltype labels contained 25,591 T/NK, 20,782 Hepatocyte, 15,947 Myeloid, 3,685 B, 3,644 Endothelial, and 2,266 Fibroblast cells. Tissue site and celltype were not treated as equivalent. A Hepatocyte label in a tumor-sourced sample does not establish that every Hepatocyte-labeled cell is malignant.

## Comparison method

1. Re-read the Task 10D.70 report and checked its cluster table, exact local cell-ID joins, marker panel, patient concentration, and tissue caveats.
2. Used the GEO source count matrix and metadata. The matrix was streamed by gene row; only the 54 pre-specified marker rows were retained for calculation. The full gene-by-cell matrix was not materialized in memory.
3. Confirmed each selected marker symbol occurred once in the reference matrix and matched the local raw-count reconstruction's marker panel.
4. Calculated detection fractions as raw count > 0 within the GEO-supplied broad celltype labels, and summarized the pre-specified lineage marker panels. Compared expected celltype panels with all other labeled celltypes as a descriptive contrast.
5. Summarized the same marker panels within each reference patient group; cells were not treated as independent patients.
6. Compared the Task 10D.70 cluster-level marker patterns with the external broad-celltype profiles. No clusters or cells were integrated across cohorts, no classifier or label-transfer method was used, and no p-values or statistical validation thresholds were generated.

Detection rates are affected by read depth, sequencing chemistry, tissue processing, and cell composition. They are compared as marker-pattern evidence only; absolute percentages are not interpreted as cross-study expression differences.

## Independent reference marker findings

For each broad panel, “other labels” pools all non-matching GEO celltype labels. Patient-level medians give each patient equal weight after requiring at least 20 cells of that annotated type in that patient; 20 cells is a descriptive display rule, not a biological adequacy threshold.

| Marker panel | GEO celltype | Cells in celltype | Mean marker detection in expected label | Mean in other labels | Patients with ≥20 cells | Median patient panel detection (IQR) |
|---|---|---:|---:|---:|---:|---:|
| Hepatocyte | Hepatocyte | 20,782 | 69.68% | 27.23% | 10/10 | 68.63% (57.16–81.12) |
| Endothelial | Endothelial | 3,644 | 54.35% | 5.91% | 9/10 | 50.17% (47.46–55.68) |
| Fibroblast/HSC | Fibroblast | 2,266 | 67.45% | 6.97% | 9/10 | 65.01% (60.30–66.03) |
| Myeloid | Myeloid | 15,947 | 68.12% | 26.49% | 10/10 | 66.29% (63.95–71.72) |
| T-cell panel | T/NK | 25,591 | 52.97% | 9.15% | 10/10 | 51.59% (46.86–56.52) |
| NK panel | T/NK | 25,591 | 24.37% | 7.34% | 10/10 | 22.29% (18.85–27.45) |
| B/plasma | B | 3,685 | 60.81% | 18.28% | 9/10 | 53.85% (49.34–65.43) |
| Treg panel | T/NK | 25,591 | 10.06% | 2.53% | 10/10 | Not a separate annotated lineage |
| Mast panel | No mast cell label | — | No direct annotated comparator | — | — | Cannot assess |
| Cholangiocyte/progenitor panel | No cholangiocyte/progenitor label | — | No direct annotated comparator | — | — | Cannot assess |

The major lineage panel patterns recur across patients in this independent cohort. This is useful independent biological support for broad marker interpretation. It does not establish that any BSPAI computational cluster corresponds to a specific external cell population.

## Cluster-level correspondence

The BSPAI panel percentages are the Task 10D.70 raw-count detection summaries. The GEO percentage is the mean marker detection across cells with the corresponding independent broad label, not a transferred cluster label. “Agree” and “Partially agree” refer only to marker-level broad-lineage correspondence.

| BSPAI cluster | Task 10D.70 source/marker finding | BSPAI panel detection | Independent GSE149614 comparator | Result |
|---:|---|---:|---|---|
| 0 | CD4-helper source majority; broad T markers | T 46.68% | T/NK T panel 52.97% vs 9.15% outside | **Partially agree** — broad T/NK correspondence; no CD4-helper resolution. |
| 1 | Treg source majority; FOXP3/IL2RA/CTLA4/TIGIT signal | Treg 20.76% | Treg panel 10.06% in T/NK; no Treg class | **Cannot assess** — Treg-specific validation is not available in the reference annotation. |
| 2 | CD4-helper source majority; broad T markers | T 44.37% | T/NK T panel 52.97% | **Partially agree** — broad lymphoid/T signal, not helper subtype. |
| 3 | Mast source majority; strong TPSAB1/CPA3/MS4A2 | Mast 71.56% | No mast-labeled comparator | **Cannot assess** — lack of a reference class is not evidence against mast identity. |
| 4 | NK/NKT source majority; NKG7/GNLY and some T signal | NK 35.09% | T/NK NK panel 24.37% | **Partially agree** — NK-containing broad lymphoid pattern; NK versus NKT unresolved. |
| 5 | CD8 cytotoxic-T source majority; CD8A and pan-T markers | T 50.03% | T/NK T panel 52.97% | **Partially agree** — broad T/NK marker correspondence; no CD8-specific external annotation. |
| 6 | NK/NKT source majority; NKG7/GNLY | NK 29.38% | T/NK NK panel 24.37% | **Partially agree** — broad NK-containing lymphoid pattern only. |
| 7 | Myeloid source majority; LYZ/TYROBP/C1QA/CD68 | Myeloid 45.67% | Myeloid panel 68.12% vs 26.49% outside | **Agree** — broad myeloid marker correspondence across reference patients; macrophage/Kupffer subtype remains untested. |
| 8 | NK/NKT source majority but T-cell panel exceeds NK panel | NK 25.14%; T 33.76% | T/NK label aggregates both | **Partially agree** — broad lymphoid correspondence; reference cannot resolve the internal T/NK conflict. |
| 9 | CD4-helper source majority; broad T markers | T 53.67% | T/NK T panel 52.97% | **Partially agree** — broad T/NK correspondence; small BSPAI cluster limits finer interpretation. |
| 10 | No strong dominant source lineage; T panel exceeds NK panel | NK 19.21%; T 33.95% | T/NK label aggregates both | **Partially agree** — broad lymphoid signal; exact source lineage cannot be tested. |
| 11 | NK/NKT source majority but T panel much stronger | NK 21.06%; T 48.52% | T/NK label aggregates both | **Partially agree** — broad lymphoid signal; exact source-lineage correspondence remains unresolved. |
| 12 | B-cell source majority; CD79A/MZB1/IGKC, low MS4A1 | B/plasma 55.11% | B panel 60.81% vs 18.28% outside | **Partially agree** — broad B/plasma correspondence; B versus antibody-secreting state unresolved. |
| 13 | Endothelial source majority; PECAM1/VWF/PLVAP | Endothelial 30.55% | Endothelial panel 54.35% vs 5.91% outside | **Agree** — broad endothelial marker correspondence; subtype and patient abundance unresolved. |
| 14 | Endothelial source majority; PECAM1/FCN3/CLEC14A | Endothelial 24.01% | Endothelial panel 54.35% | **Agree** — broad endothelial correspondence across tissue contexts. |
| 15 | Fibroblast source majority; ACTA2/DCN/collagens | Fibroblast/HSC 49.62% | Fibroblast panel 67.45% vs 6.97% outside | **Partially agree** — broad stromal correspondence; BSPAI cells are patient-concentrated and CAF identity is not established. |
| 16 | Bi-potent progenitor source label; epithelial/biliary markers | Epithelial 46.53% | No cholangiocyte/progenitor class | **Cannot assess** — reference lacks the specific lineage and most BSPAI cells are normal-labeled. |
| 17 | Hepatocyte source majority; ALB/FABP1/TTR/ASGR1 | Hepatocyte 58.47% | Hepatocyte panel 69.68% vs 27.23% outside | **Partially agree** — broad hepatocyte-like markers; one patient contributes 67.5% of this BSPAI cluster. |
| 18 | Hepatocyte source majority and markers; 99.5% from P15 | Hepatocyte 44.62% | Hepatocyte panel 69.68% | **Partially agree** — marker pattern matches, but BSPAI cluster is effectively one-patient and not cross-patient reproducible. |
| 19 | Hepatocyte source majority and markers; 99.5% from P8 | Hepatocyte 47.06% | Hepatocyte panel 69.68% | **Partially agree** — marker pattern matches, but BSPAI cluster is effectively one-patient. |
| 20 | Hepatocyte source majority and markers; 97.7% from P9 | Hepatocyte 52.29% | Hepatocyte panel 69.68% | **Partially agree** — marker pattern matches, but BSPAI cluster is effectively one-patient. |

**Status totals:** Agree 3; Partially agree 15; Cannot assess 3; Disagree 0. No explicit broad-lineage disagreement was established. The T/NK conflicts are real within the Task 10D.70 evidence, but the external cohort's combined T/NK class cannot adjudicate the narrower labels.

## Reproducibility, compatibility, and limitations

### What is independently supported

- Broad myeloid, endothelial, fibroblast/stromal, and hepatocyte marker panels are present in the corresponding annotated GSE149614 cell groups and recur across multiple reference patients.
- Broad T-cell and NK marker panels are enriched in the reference's pooled T/NK group; the source does not support separating them in this comparison.
- The broad B/plasma marker panel is enriched in the reference B label, while that label is not split into B versus plasma subtypes.
- The local clusters with those broad marker patterns therefore have independent marker-level support, distinct from their same-study Sharma lineage mapping.

### What remains unvalidated

- No one-to-one mapping of the 21 BSPAI clusters to external clusters or celltype labels was performed. There is no shared cell barcode or patient key across accessions.
- No cross-dataset embedding, batch correction, classifier, label transfer, or formal cluster similarity statistic was run. The external celltype labels are broad and their annotation protocol in the GEO metadata column is incompletely documented.
- Hepatocyte RNA markers and tumor specimen context do not prove malignant identity. GSE149614's hepatocyte label also spans tissue contexts; BSPAI tumor/normal source proportions are not a malignant-cell assay.
- The BSPAI hepatocyte-like clusters 18–20 are dominated by one local patient each, so the separate 10-patient reference does not demonstrate that those particular clusters recur across HCC patients.
- Mast-cell, Treg, and bi-potent-progenitor identities cannot be validated with the available six-category reference. NK versus NKT, CD4 versus CD8 T-cell, B versus plasma, macrophage subtypes, and endothelial subtypes also remain below reference resolution.
- GSE149614 contains primary tumors, non-tumor liver, PVTT, and metastatic lymph-node cells, while GSE156625 has its own tumor/adjacent-normal and HN1 structure. Tissue and cell-composition differences can change marker detection. No matched tissue subset, depth downsampling, or batch harmonization was used.
- The 10 external patient identifiers are anonymized and do not crosswalk to the local 14 HCC patients. The studies have distinct accessions/publications and no overlap is reported in the public records reviewed, but participant non-overlap cannot be proven from public identifiers.
- Neither broad RNA marker consistency nor same-study source labels establishes protein expression, malignancy, function, clinical relevance, or BSPAI readiness.

## Final decision

**PARTIAL BIOLOGICAL SUPPORT.** The independent GSE149614 marker screen supports several broad lineage patterns, with patient-level recurrence in the independent cohort. This is not independent validation of the exact 21 BSPAI cluster identities. The global HCC clustering result must remain labeled computational; no cell-type labels or readiness statuses were changed.

### Recommended follow-up

1. Obtain qualified biological review of the Task 10D.70 and 10D.71 broad-lineage evidence and agree in advance on what constitutes sufficient cluster-level support.
2. If stronger independent comparison is required, use a pre-registered, patient-aware pseudobulk or marker-profile concordance analysis across compatible tissue subsets, after checking the provenance of the GEO celltype annotations and marker gene mappings. Keep annotation transfer out of scope unless separately reviewed.
3. Resolve the local patient-concentrated hepatocyte partitions and T/NK conflicts with orthogonal or finer-grained references before assigning specific identities. Retain mast, Treg, and progenitor as unassessed where the external reference has no matching category.

## Reproducibility and preservation

- External downloads were temporary and outside the project checkout. No restricted EGA raw data were accessed.
- Read-only Python streamed the 25,712-row reference count file and retained only the 54 marker-gene vectors; it verified exact count-header/metadata barcode matching.
- The local Task 10D.70 marker calculations used backed read-only AnnData and exact cell-ID joins. Peak RAM was not measured because psutil was unavailable.
- No tests were run because no source code or tests were changed. No datasets, feature stores, cluster assignments, labels, source code, databases, Docker resources, or readiness statuses were modified.

