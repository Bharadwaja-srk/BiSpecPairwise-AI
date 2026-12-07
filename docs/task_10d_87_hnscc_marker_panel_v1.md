# Task 10D.87 — HNSCC Marker Panel v1

## Purpose and scope

This is a literature-grounded screening panel for broad biological lineage plausibility of the existing HNSCC Leiden clusters. It is not a canonical cell ontology, annotation transfer, clinical target registry, or evidence of malignancy. Symbols below are human gene symbols. Cluster marker summaries use the canonical 2,000-HVG matrix only.

The panel combines the HNSCC single-cell literature of [Puram et al. 2017](https://doi.org/10.1016/j.cell.2017.10.044), [Kürten et al. 2021](https://doi.org/10.1038/s41467-021-27619-4), and the independent oral-cancer T-cell study [Peng et al. 2021](https://doi.org/10.1016/j.oraloncology.2021.105348). These sources support marker selection, not BSPAI cluster identity. Kürten is the source cohort for GSE164690 and is not independent validation of the new BSPAI clustering.

Availability status refers to var_names in data/processed/hnscc.h5ad: 47 of 73 listed symbols are present; 26 are absent.

| Candidate lineage/state | Marker genes | In 2,000-HVG matrix | Interpretation and specificity limits |
| --- | --- | --- | --- |
| T-cell core | CD3D, CD3E, TRAC, CD2 | None | Required T-cell identity panel is unavailable. No T-cell identity may be asserted from this matrix alone. |
| CD4 T-cell candidate | CD4, IL7R, LTB | None | CD4/helper lineage is not assessable from this matrix. LTB would not be sufficient alone. |
| CD8 T-cell candidate | CD8A, CD8B | CD8B only | CD8B alone cannot establish CD8 T identity or distinguish T from NK/cytotoxic cells. |
| Regulatory T-cell candidate | FOXP3, IL2RA, IKZF2, CTLA4 | FOXP3, IL2RA, CTLA4 | A multi-marker candidate panel is available, but activation/exhaustion programs can overlap; pan-T genes are absent. Do not label Tregs definitively. |
| NK/cytotoxic lymphoid candidate | NKG7, GNLY, KLRD1, KLRF1 | GNLY, KLRD1, KLRF1 | GNLY/KLRD1/KLRF1 support cytotoxic/NK-like plausibility; overlap with cytotoxic T cells and missing NKG7/pan-T markers prevent a definitive NK call. |
| B cell | MS4A1, CD79A, CD37, CD74 | MS4A1, CD79A, CD74 | CD79A/MS4A1 provide a multi-marker B-lineage screen. CD74 is shared by antigen-presenting populations; CD37 is unavailable. |
| Plasma cell | JCHAIN, MZB1, SDC1, IGKC | JCHAIN, MZB1, IGKC | Secretory immunoglobulin and plasma programs support a candidate; SDC1 is absent and B/plasma continuum remains. |
| Broad myeloid | LST1, TYROBP, FCER1G, LYZ | LST1, LYZ | Two broad myeloid genes are available; other canonical myeloid markers are missing. |
| Monocyte candidate | FCN1, S100A8, S100A9, CD14 | All four | A coherent inflammatory/monocyte candidate panel; these markers can also appear in other myeloid/inflammatory contexts. |
| Macrophage candidate | C1QA, C1QB, C1QC, APOE, CD68 | C1QA, C1QB, C1QC, APOE | C1Q/APOE support a macrophage-associated program, but do not resolve macrophage subtype or tumor association; CD68 is absent. |
| Dendritic/APC candidates | CD1C, FCER1A, CLEC10A, LILRA4, CLEC4C, CLEC9A, XCR1 | CD1C, FCER1A, CLEC10A, LILRA4 | Present markers span more than one DC/APC subtype; pDC versus cDC distinction is incomplete and these genes overlap other antigen-presenting populations. |
| Endothelial/vascular | PECAM1, VWF, CDH5, CLDN5 | VWF, CLDN5 | VWF/CLDN5 support a vascular-endothelial signal, but PECAM1/CDH5 are absent and vascular-wall cells can overlap. |
| Fibroblast/stromal | COL1A1, COL1A2, DCN, LUM | All four | Multi-marker stromal/fibroblast screen. Does not distinguish normal fibroblast from cancer-associated fibroblast or define a subtype. |
| Pericyte/smooth-muscle candidate | RGS5, MCAM, CSPG4, ACTA2, TAGLN | RGS5, MCAM, ACTA2, TAGLN | Supports a perivascular/smooth-muscle-associated program, but ACTA2/TAGLN and matrix genes overlap myofibroblasts/fibroblasts. CSPG4 is absent. |
| Epithelial candidate, not malignancy | EPCAM, KRT5, KRT14, KRT17, KRT19, SFN, TP63 | KRT5, KRT14, KRT17, KRT19, SFN | Keratin pattern supports epithelial lineage only. Epithelial expression is not proof of malignant status; EPCAM/TP63 are absent. |
| Mast cell | TPSAB1, TPSB2, KIT | All three | Multi-marker mast-cell-associated pattern; does not resolve activation state. |
| Schwann candidate | SOX10, S100B, MPZ | S100B only | One available marker is insufficient to classify Schwann cells. |
| Cycling state, not lineage | MKI67, TOP2A | TOP2A only | Cell-cycle state is not a lineage; the panel is incomplete. |

## Screening interpretation

The gene-level supporting values are in data/processed/experiments/hnscc_biological_validation_v1/hnscc_marker_summary_v1.csv. The summary reports mean and SD of scaled log1p signal by existing cluster. It does not report detection percentage, count expression, or significance. The scaled matrix has negative values and no exact zeros, so a greater-than-zero rule cannot be interpreted as cell detection.

The full-gene raw count artifacts data/processed/hnscc_raw.h5ad and data/processed/hnscc_leiden.h5ad were inspected for representation and provenance, but were not used to reconstruct missing marker genes or calculate marker summaries. Missing panel genes remain unavailable in this v1 screen.

## Biological cautions

- PBL means peripheral blood lymphocytes, not a healthy head-and-neck tissue reference.
- CD45-positive and CD45-negative are sorting fractions at library level, not fine cell-type annotations.
- The study’s CD45-negative cells are tumor-derived non-immune cells. Keratin-positive cells cannot be called malignant without evidence such as copy-number alteration, tumor genotype, pathology, or validated author mapping.
- CD45-positive tumor-derived cells and PBL can both contain immune lineages; the fraction does not itself distinguish T, NK, B or myeloid subtypes.
- Cluster means cannot establish that competing markers are co-expressed in the same cell.
- No marker pattern establishes protein abundance, functional activity, target engagement, efficacy, toxicity, or clinical benefit.

## References

1. Kürten CHL et al. Investigating immune and non-immune cell interactions in head and neck tumors by single-cell RNA sequencing. Nat Commun. 2021. DOI: [10.1038/s41467-021-27619-4](https://doi.org/10.1038/s41467-021-27619-4); source GEO [GSE164690](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE164690).
2. Puram SV et al. Single-cell transcriptomic analysis of primary and metastatic tumor ecosystems in head and neck cancer. Cell. 2017. DOI: [10.1016/j.cell.2017.10.044](https://doi.org/10.1016/j.cell.2017.10.044); GEO [GSE103322](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE103322).
3. Peng Y et al. Single-cell profiling of tumor-infiltrating TCF1/TCF7-positive T cells reveals a T lymphocyte subset associated with tertiary lymphoid structures/organs and a superior prognosis in oral cancer. Oral Oncol. 2021. DOI: [10.1016/j.oraloncology.2021.105348](https://doi.org/10.1016/j.oraloncology.2021.105348), PMID 34044317; GEO [GSE172577](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE172577).
