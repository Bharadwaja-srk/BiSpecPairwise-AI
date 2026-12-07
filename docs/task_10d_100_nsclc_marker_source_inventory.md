# Task 10D.100 — NSCLC Marker Source Inventory

**Prepared/accessed:** 2026-12-07
**Scope:** Provenance for panel-token reconciliation, accepted provisional marker mapping and biological context. This is not a cluster-validation report.

## Source hierarchy

| Source | Use | Limitation |
|---|---|---|
| [HGNC gene-symbol reports](https://hgnc.genenames.org/data/gene-symbol-report/) | Approved human symbol, name, aliases and nomenclature links. | Does not establish cell-marker specificity. |
| [NCBI Gene](https://www.ncbi.nlm.nih.gov/gene/) | Human taxon, symbol/name, NCBI Gene ID and current Ensembl cross-reference. | Gene annotation does not establish local detection or marker validity. |
| [GEO GSE131907](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE131907) and [Kim et al.](https://doi.org/10.1038/s41467-020-16164-1) | Original accession and study source. | Same-study annotations are not independent validation. |
| [Travaglini et al.](https://doi.org/10.1038/s41586-020-2922-4), [Sikkema et al.](https://doi.org/10.1038/s41591-023-02327-2), [HLCA marker resource](https://azimuth.hubmapconsortium.org/references/human_lung_v2/) | Peer-reviewed lung marker context. | Used for rationale only; no matrix comparison was performed. |
| [Human AT1 transcript study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9882278/) | Contextual evidence for AGER/RTKN2 in human AT1 populations. | Not a tumor cohort. |
| [Zilionis et al.](https://doi.org/10.1016/j.immuni.2019.03.009), [PMID 30979687](https://pubmed.ncbi.nlm.nih.gov/30979687/) | NSCLC myeloid heterogeneity context. | Does not validate BSPAI clusters or every panel row. |

## Verified human gene mappings

Current accepted entries were checked as Homo sapiens in NCBI Gene with the record’s Ensembl cross-reference. Local presence is by exact symbol in var/_index, not by Ensembl ID.

| Symbol | NCBI Gene | Current Ensembl stable ID | v1 ID (untrusted) | Candidate context |
|---|---:|---|---|---|
| CD2 | [914](https://www.ncbi.nlm.nih.gov/gene/914) | ENSG00000116824 | ENSG00000155123 | T-lineage / T-cell receptor-associated |
| CD3D | [915](https://www.ncbi.nlm.nih.gov/gene/915) | ENSG00000167286 | ENSG00000171398 | T-lineage / CD3-TCR complex |
| CD3E | [916](https://www.ncbi.nlm.nih.gov/gene/916) | ENSG00000198851 | ENSG00000182339 | T-lineage / CD3-TCR complex |
| CD3G | [917](https://www.ncbi.nlm.nih.gov/gene/917) | ENSG00000160654 | ENSG00000140501 | T-lineage / CD3-TCR complex |
| TRAC | [28755](https://www.ncbi.nlm.nih.gov/gene/28755) | ENSG00000277734 | ENSG00000185253 | T-lineage / TCR alpha constant |
| MS4A1 | [931](https://www.ncbi.nlm.nih.gov/gene/931) | ENSG00000156738 | ENSG00000196392 | B-cell-associated |
| CD79A | [973](https://www.ncbi.nlm.nih.gov/gene/973) | ENSG00000105369 | ENSG00000164936 | B-cell receptor complex |
| CD79B | [974](https://www.ncbi.nlm.nih.gov/gene/974) | ENSG00000007312 | ENSG00000164938 | B-cell receptor complex |
| CD14 | [929](https://www.ncbi.nlm.nih.gov/gene/929) | ENSG00000170458 | ENSG00000055696 | Monocyte/macrophage-associated |
| TYROBP | [7305](https://www.ncbi.nlm.nih.gov/gene/7305) | ENSG00000011600 | ENSG00000139408 | Myeloid/innate signaling-associated |
| COL1A1 | [1277](https://www.ncbi.nlm.nih.gov/gene/1277) | ENSG00000108821 | ENSG00000182638 | ECM/stromal-associated |
| DCN | [1634](https://www.ncbi.nlm.nih.gov/gene/1634) | ENSG00000011465 | ENSG00000169614 | ECM/stromal-associated |
| EPCAM | [4072](https://www.ncbi.nlm.nih.gov/gene/4072) | ENSG00000119888 | ENSG00000125811 | Epithelial-associated |
| SFTPC | [6440](https://www.ncbi.nlm.nih.gov/gene/6440) | ENSG00000168484 | ENSG00000110664 | Alveolar type 2-associated |
| MZB1 | [51237](https://www.ncbi.nlm.nih.gov/gene/51237) | ENSG00000170476 | ENSG00000173111 | Plasma-associated |
| JCHAIN | [3512](https://www.ncbi.nlm.nih.gov/gene/3512) | ENSG00000132465 | ENSG00000171218 | Secretory/plasma-associated |
| AGER | [177](https://www.ncbi.nlm.nih.gov/gene/177) | ENSG00000204305 | ENSG00000170378 | AT1-associated; description corrected |
| RTKN2 | [219790](https://www.ncbi.nlm.nih.gov/gene/219790) | ENSG00000182010 | ENSG00000173316 | AT1-associated; ID corrected |

The 18 candidates include AGER and RTKN2 as contextual human AT1-associated transcripts. Neither establishes malignant identity.

## Special identity conflicts

| Token | Records reviewed | Finding | Decision |
|---|---|---|---|
| FCER2 | [NCBI FCER2 2208](https://www.ncbi.nlm.nih.gov/gene/2208); [NCBI CR2 1380](https://www.ncbi.nlm.nih.gov/gene/1380) | FCER2 is CD23 (ENSG00000104921); CR2 is CD21 (ENSG00000117322). Distinct genes. | UNRESOLVED intent; no substitution. |
| AGER | [NCBI AGER 177](https://www.ncbi.nlm.nih.gov/gene/177); [NCBI AGTRAP 57085](https://www.ncbi.nlm.nih.gov/gene/57085) | AGER/RAGE is ENSG00000204305; AGTRAP is a separate gene. | Corrected and accepted only as contextual AT1 candidate. |
| HDH | [NCBI HDC 3067](https://www.ncbi.nlm.nih.gov/gene/3067) | HDC is ENSG00000140287; does not prove HDH meant HDC. | UNRESOLVED; no substitution. |
| RTKN2 | [NCBI RTKN2 219790](https://www.ncbi.nlm.nih.gov/gene/219790) | Current Ensembl ENSG00000182010; v1 lists ENSG00000173316. | Corrected and accepted as contextual AT1 candidate. |

## Local matrix inspection

- data/processed/nsclc_raw.h5ad — 208,506 × 29,634, processed UMI counts.
- data/processed/nsclc.stage_qc.h5ad — 208,506 × 29,634.
- data/processed/nsclc.stage_filtered.h5ad — 208,505 × 27,578.
- data/processed/nsclc.h5ad — 208,505 × 2,000, canonical scaled/clipped HVG matrix.

Only byte size, X shape metadata and var/_index were read with h5py; expression values were not read. Feature indexes were unique symbol lists. This verifies availability only, not expression/detection/co-expression.

| Artifact | Shape | Bytes | Unique feature symbols | Legacy tokens / 123 | Accepted / 18 |
|---|---:|---:|---:|---:|---:|
| data/processed/nsclc_raw.h5ad | 208,506 × 29,634 | 2,680,903,530 | 29,634 | 121/123 | 18/18 |
| data/processed/nsclc.stage_qc.h5ad | 208,506 × 29,634 | 2,693,202,420 | 29,634 | 121/123 | 18/18 |
| data/processed/nsclc.stage_filtered.h5ad | 208,505 × 27,578 | 2,694,837,159 | 27,578 | 120/123 | 18/18 |
| data/processed/nsclc.h5ad | 208,505 × 2,000 | 3,482,003,494 | 2,000 | 83/123 | 12/18 |

Raw, stage-QC and filtered contain all 18 accepted symbols. Canonical contains 12/18; absent accepted symbols: CD2, CD3D, CD3E, CD3G, TRAC and TYROBP. HDC candidate is present in all four indexes.

## Primary references (accessed 2026-12-07)

- [HGNC symbol reports](https://hgnc.genenames.org/data/gene-symbol-report/).
- NCBI Gene records linked per accepted symbol and special case above.
- [GEO GSE131907](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE131907); Kim et al., DOI 10.1038/s41467-020-16164-1.
- Travaglini et al., Nature (2020), DOI 10.1038/s41586-020-2922-4.
- Sikkema et al., Nature Medicine (2023), DOI 10.1038/s41591-023-02327-2.
- Human AT1 transcript study, [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9882278/).
- Zilionis et al., Immunity (2019), DOI 10.1016/j.immuni.2019.03.009, PMID 30979687.