# NSCLC Marker Panel v2.0 — Evidence-Standardized Candidate Panel

**Prepared:** 2026-12-07
**Dataset:** Human NSCLC/LUAD single-cell RNA-seq, GEO GSE131907 (Kim et al., 2020).
**Status:** Candidate panel for qualified human review. **Not formally approved; no C1–C3 screening authorized.**
**Historical panel:** docs/task_10d_78_nsclc_marker_panel_v1.md remains unchanged.

## Purpose and boundary

This version corrects the inventory, standardizes a narrow evidence-backed marker core and retains ambiguous/unresolved tokens. It does not assign identities to the 29 clusters, measure expression, validate cancer cells, or change Task 10D.84. “ACCEPTED” means accepted as a provisional marker candidate for later review, not final biological annotation or project approval.

GSE131907 is Kim et al. (2020), not Lambrechts et al. See [GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE131907) and [the original paper](https://doi.org/10.1038/s41467-020-16164-1).

## Reconciled inventory

| Measure | Result |
|---|---:|
| v1 declared total | 52 |
| Section 2 rows / unique symbols | 129 / 122 |
| Ambiguity table rows / unique tokens | 14 / 13 |
| Combined rows / distinct tokens | 143 / 123 |
| Accepted provisional candidates | 18 |
| Ambiguous, retained verbatim | 102 |
| Rejected as one feature | 1 |
| Unresolved | 2 |

The 52-symbol declaration cannot be reconciled to actual table inventory. The malformed RTKN2 row is included despite a missing closing pipe. The v1 file contains 315 literal backslash-n sequences and seven physical newline characters; this version uses normal Markdown line breaks.

## Accepted provisional candidates

Current NCBI Gene records and Ensembl cross-references establish human mappings. Matrix coverage was checked by exact symbol in local H5AD variable indexes. Lung atlases and peer-reviewed NSCLC literature support broad candidate context; no expression or cluster concordance was measured.

| Symbol | Ensembl | NCBI Gene | Broad context | Limitation |
|---|---|---:|---|---|
| CD2 | ENSG00000116824 | 914 | T-lineage | Does not define T-cell subset/state |
| CD3D | ENSG00000167286 | 915 | T-lineage / CD3-TCR complex | Does not define T-cell subset/state |
| CD3E | ENSG00000198851 | 916 | T-lineage / CD3-TCR complex | Does not define T-cell subset/state |
| CD3G | ENSG00000160654 | 917 | T-lineage / CD3-TCR complex | Does not define T-cell subset/state |
| TRAC | ENSG00000277734 | 28755 | T-lineage / TCR alpha constant | Does not define state or clonotype |
| MS4A1 | ENSG00000156738 | 931 | B-cell-associated | Not subtype-specific; may be reduced in plasma differentiation |
| CD79A | ENSG00000105369 | 973 | B-cell receptor complex | Not subtype-specific |
| CD79B | ENSG00000007312 | 974 | B-cell receptor complex | Not subtype-specific |
| CD14 | ENSG00000170458 | 929 | Monocyte/macrophage-associated myeloid | Context-dependent; not unique myeloid identity |
| TYROBP | ENSG00000011600 | 7305 | Myeloid/innate signaling-associated | Broad innate signal; may occur outside myeloid cells |
| COL1A1 | ENSG00000108821 | 1277 | ECM/stromal-associated | Not fibroblast-exclusive |
| DCN | ENSG00000011465 | 1634 | ECM/stromal-associated | Not fibroblast-exclusive |
| EPCAM | ENSG00000119888 | 4072 | Epithelial-associated | Does not distinguish normal from malignant epithelium |
| SFTPC | ENSG00000168484 | 6440 | Alveolar type 2-associated | Does not establish malignancy or protein abundance |
| MZB1 | ENSG00000170476 | 51237 | Antibody-secreting/plasma-associated | Not unique to terminal plasma identity |
| JCHAIN | ENSG00000132465 | 3512 | Secretory/plasma-associated | May also occur in pDCs; use a panel |
| AGER | ENSG00000204305 | 177 | Alveolar type 1-associated | RAGE; not a malignancy marker |
| RTKN2 | ENSG00000182010 | 219790 | Alveolar type 1-associated | Contextual, not exclusive or a surface marker |

## Ambiguous tokens retained from v1

These 102 tokens are retained verbatim but not endorsed for screening or cell identity until source and role review. Original descriptions, categories, legacy IDs, matrix membership and occurrence counts are in the reconciliation CSV.

ABCA3, ACTA2, AICDA, ALK, ANGPT2, BANK1, BCL6, C1QA, C1QB, CAV1, CCR7, CD163, CD1C, CD4, CD68, CD83, CD8A, CD8B, CDH5, CFAP157, CFAP161, CLDN5, CLEC10A, CLEC9A, CLIC3, CNN1, COL1A2, COL3A1, CPA3, CTLA4, DNAH5, EGFR, ENTPD1, ERBB2, ESM1, FABP4, FCER1A, FCGR3A, FCN1, FLT1, FOXJ1, FOXP3, GNLY, GZMB, HAVCR2, HTR1B, IGHG1, IGKC, IKZF2, IL2RA, IL7R, KIT, KLRF1, KRAS, KRT18, KRT19, KRT5, KRT7, KRT8, LAG3, LAMP3, LEF1, LUM, LYZ, MARCO, MBP, MET, MKI67, MOG, MRC1, MS4A2, MYH11, NCR1, NKG7, OLIG1, P2RY12, PDCD1, PDGFRA, PDPN, PECAM1, PIFO, PLP1, PLVAP, PPARG, PRF1, S100A8, S100A9, SCGB1A1, SCGB3A2, SDC1, SFTPB, TAGLN, TCF7, TIGIT, TMEM119, TP53, TP63, TPM1, TPSAB1, VCAN, VWF, XBP1

## Rejected and unresolved

| Token | Status | Action |
|---|---|---|
| S100A8/A9 | REJECTED | Composite, not one gene feature. Individual S100A8 and S100A9 remain separate ambiguous candidates. |
| FCER2 | UNRESOLVED | Current FCER2 is Fc epsilon receptor II/CD23 (NCBI 2208; ENSG00000104921). CD21 is CR2 (NCBI 1380; ENSG00000117322). Intent is uncertain; do not substitute. |
| HDH | UNRESOLVED | Exact identity not established. HDC (ENSG00000140287) is present in all four feature indexes but is not substituted. |

### Corrected identity cases

- **AGER:** official full name is advanced glycosylation end-product-specific receptor (RAGE), not AGTRAP. Human lung literature supports contextual AT1 use, not malignant identity.
- **RTKN2:** current Ensembl ID is ENSG00000182010; v1 used ENSG00000173316. Human AT1 literature supports contextual use, not exclusive identity.
- Only accepted/special records were remapped. The other 102 legacy IDs remain untrusted, not re-certified.
- The v1 claim of 14 RP/AC/CTD loci is not supported by an explicit 14-symbol table list; none were invented.

## Local matrix coverage — feature-index only

Read-only H5AD inspection used h5py for X shape metadata and var/_index; no expression values were read.

| Artifact | Shape | Bytes | Legacy token symbols / 123 | Accepted / 18 |
|---|---:|---:|---:|---:|
| data/processed/nsclc_raw.h5ad | 208,506 × 29,634 | 2,680,903,530 | 121/123 | 18/18 |
| data/processed/nsclc.stage_qc.h5ad | 208,506 × 29,634 | 2,693,202,420 | 121/123 | 18/18 |
| data/processed/nsclc.stage_filtered.h5ad | 208,505 × 27,578 | 2,694,837,159 | 120/123 | 18/18 |
| data/processed/nsclc.h5ad | 208,505 × 2,000 | 3,482,003,494 | 83/123 | 12/18 |

Direct-token absences by matrix:
- Raw and stage-QC: HDH, S100A8/A9.
- Stage-filtered: HDH, HTR1B, S100A8/A9.
- Canonical: ALK, BANK1, BCL6, C1QA, C1QB, CD2, CD3D, CD3E, CD3G, CD4, CD68, CFAP161, DNAH5, EGFR, ENTPD1, ERBB2, HAVCR2, HDH, HTR1B, IKZF2, IL7R, KRAS, LEF1, MET, MRC1, NKG7, P2RY12, PDGFRA, PDPN, PPARG, S100A8/A9, SDC1, TCF7, TMEM119, TP53, TP63, TPM1, TRAC, TYROBP and XBP1.
- HDC candidate (not a replacement for HDH): present in raw, stage-QC, stage-filtered and canonical indexes.
- All 18 accepted candidates are present in the three full-gene processed UMI matrices; 12/18 are in canonical. Canonical accepted absences: CD2, CD3D, CD3E, CD3G, TRAC and TYROBP.

## Screening decision

**NOT CLEARED for formal C1–C3 screening.** The corrected core is technically represented in full-gene matrices but has not been approved by the scientific owner and qualified NSCLC/single-cell reviewer. It is intentionally incomplete for several lineages. Screening also requires explicit authorization, matrix/normalization choice, approved thresholds, resource preflight and provenance. No screening ran. C4 patient recurrence remains limited by the persisted 22-sample/12-patient crosswalk; Task 10D.91 did not independently re-fetch every GSM mapping from the report-derived 58/44 table. C7 independent-reference concordance remains unassessed.

## References

- Kim et al., Nature Communications (2020), [DOI](https://doi.org/10.1038/s41467-020-16164-1); [GEO GSE131907](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE131907).
- Travaglini et al., Nature (2020), [DOI](https://doi.org/10.1038/s41586-020-2922-4).
- Sikkema et al., Nature Medicine (2023), [DOI](https://doi.org/10.1038/s41591-023-02327-2).
- Human AT1 characterization, [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9882278/).
- Zilionis et al., NSCLC myeloid study, Immunity (2019), [DOI](https://doi.org/10.1016/j.immuni.2019.03.009), [PMID 30979687](https://pubmed.ncbi.nlm.nih.gov/30979687/).