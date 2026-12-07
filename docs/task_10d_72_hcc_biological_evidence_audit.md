# Task 10D.72 — HCC Biological Evidence Audit and Reproducibility Review

**Audit date:** 2026-12-06
**Scope:** Read-only review of Tasks 10D.70 and 10D.71, their cited evidence, and the accessible local HCC artifacts.
**Decision:** **PARTIAL REPRODUCIBILITY; PARTIAL BROAD-LINEAGE MARKER SUPPORT.** The local data checks and displayed local marker results are reproducible. The independent-reference study is appropriate for broad lineage context, but the external numerical comparison was not reproducible in this audit environment. Neither report establishes the identities of the 21 clusters as validated cell types.

## Executive findings

The reports maintain an important distinction between computational clusters, marker-based biological plausibility, and external evidence. The Task 10D.70 conclusion is defensible only as a qualitative, bounded marker-coherence assessment. Task 10D.71 provides a plausible independent-cohort marker comparison, and its own text limits “Agree” to broad marker-level correspondence rather than cluster identity. Its three “Agree” rows are not evidence of exact cluster replication or biological validation.

I independently verified the local artifact hashes, AnnData dimensions and observation alignment. I streamed the full-gene reconstruction in bounded row chunks, confirmed that its stored nonzero values are finite, nonnegative integers, verified all 54 markers used in this audit occur once in its `gene_symbol` column, and reproduced the displayed local detection-panel summaries. The external GEO files named in Task 10D.71 were not present locally. Shell access to `ftp.ncbi.nlm.nih.gov` failed DNS resolution, so the external file hashes, cell-level joins, and marker percentages in Task 10D.71 could not be independently recalculated here. The official GEO record and original paper do support the cohort’s identity, study design, and broad cell-annotation context.

**Recommendation:** Retain the overall conclusion as *partial broad-lineage marker plausibility/concordance*. Do not describe HCC as independently biologically validated, attach cell-type labels to clusters, or change readiness status. Before treating the three “Agree” calls as reproducible evidence, publish the complete marker panel and rerunnable calculation, reacquire the exact GEO files, and predefine a classification rubric.

## Evidence audit and reproducibility

### Local artifact integrity

| Artifact | Observed dimensions/records | Recomputed SHA-256 | Audit result |
|---|---:|---|---|
| `data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad` | 73,589 × 2,000 | `8bdc4a67af1fa6eb9875fc33c82345bfbd472fab2d941a0aff1196ea4215e56a` | Matches both prior reports and the clustering sidecar input hash. |
| `data/processed/experiments/clustering_v1/hcc_clusters_v1.csv.gz` | 73,589 rows, 21 cluster values | `6d1bc2e3d88b96d901d28db6c035a24765c076fe42c5842774ed4246b650f646` | Matches prior reports. IDs are unique and match the canonical and raw-reconstruction `obs_names` exactly; no missing or extra cells. |
| `data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad` | 73,589 × 33,694 | `f3c34033738ff94b967323dfa41d00a3cf63d076c6a81265a65902dcbfc38e50` | Matches Task 10D.70. Chunked scan found 49,790,525 nonzeros, zero nonfinite/negative/noninteger stored values, maximum 19,450. |

The canonical `obs` metadata independently shows 58 `patient_tumorsection` groups, 58 library-level `patient_id` values, 15 `patientno` groups, and 57,254 tumor versus 16,335 `NormalvsTumor=N` cells. I verified the 58-row patient/specimen crosswalk and that the cluster CSV `sample_id` matches `patient_tumorsection` for all cells. The crosswalk identifies 388 HN1 cells and 15,947 adjacent-normal cells among the other `patientno` groups; together these equal the 16,335 cells in the canonical binary N category. The canonical tissue field alone does not distinguish those normal sources. Thus the reports correctly avoid treating cells, libraries, or the 15 `patientno` groups as interchangeable units.

### Expression scale, gene mapping, and displayed summaries

The HCC canonical preprocessing log records total-count normalization to 10,000, log1p, 2,000 Seurat HVGs, zero-centered scaling clipped at 10, followed by PCA. Canonical `X` is consequently a scaled representation, not raw counts. Task 10D.70 appropriately used the separate full-gene reconstruction for marker detection rather than treating canonical `X` as counts.

The raw reconstruction stores `gene_symbol`; the 54-marker set used for this audit has no missing or duplicated symbols. The complete 33,694-row table has 34 extra rows with duplicated `gene_symbol` values (34 duplicated-symbol groups in this artifact), while `var_names` is unique. This does not affect the selected markers verified here, but the reports should preserve the fact that gene-symbol mapping is not globally one-to-one and that the artifact’s `var` contains no stable identifier column beyond `gene_symbol`.

Using backed AnnData and 2,000-cell row chunks, I reproduced the displayed local panel detection values for all clusters, including the three strongest broad-lineage examples: cluster 7 myeloid panel 45.67%, cluster 13 endothelial panel 30.55%, and cluster 14 endothelial panel 24.01%. The individual displayed marker detections also reproduced for cluster 7 (LYZ 70.8%, TYROBP 84.2%, C1QA 51.7%, CD68 51.9%). The cluster 8/10/11 T-versus-NK conflicts and the high local patient concentration in hepatocyte-like clusters are visible in the underlying per-cell metadata and marker summaries.

The reports do **not** provide a complete, versioned 54-gene panel manifest. They describe marker categories and show selected marker examples, but several genes from the analysis panel are absent from the report text, and no marker-panel artifact was found beside the raw reconstruction or clustering files. The panel-selection claim (“fixed before inspecting cluster summaries”) is therefore not independently auditable from the delivered records alone. For transparency, the marker symbols used to reproduce the local summaries in this audit are listed here: hepatocyte—ALB, FABP1, TTR, ASGR1, APOB, CYP3A4; cholangiocyte/epithelial—EPCAM, KRT7, KRT19, KRT8, SOX9; endothelial—CLEC4G, FCN3, PECAM1, VWF, CLEC14A, PLVAP; fibroblast/HSC—DCN, COL1A1, COL3A1, ACTA2, RBP1, THY1; myeloid—C1QA, C1QB, LYZ, S100A8, S100A9, TYROBP, CD68, MARCO; T cell—CD3D, CD3E, TRAC, IL7R, CD8A; NK—NKG7, GNLY, NCAM1, NCR1, KLRF1; B/plasma—MS4A1, CD79A, MZB1, IGKC, CD79B; Treg—FOXP3, IL2RA, CTLA4, TIGIT; mast—KIT, TPSAB1, CPA3, MS4A2. This list documents the panel used in the present local recomputation; without the original panel manifest or analysis code, it does not independently prove that the historical Task 10D.70 calculations used an identical version. The normalization statement is also broader than the displayed results: cluster tables report raw-count detection fractions; no normalized-expression summary table is provided to reproduce. The documented log1p library-size transform is not the basis of the reported percentages.

### Computational, biological, and independent evidence are distinct

- **Computational integrity:** The current canonical hash, cluster assignment hash, row count, exact cell-ID join, and 21 cluster values check out. The sidecar records a computational Leiden output; reported seed stability, silhouette, and cluster/sample association are computational diagnostics, not biological validation. A silhouette near zero does not support strong geometric separation.
- **Same-study biological context:** The `cluster_lineage_map.csv` maps legacy author Louvain labels from the same GSE156625 study. Agreement with this mapping is not independent confirmation of BSPAI clusters.
- **Marker plausibility:** The local full-gene count data show broad lineage marker patterns. Marker RNA detection does not establish cell identity, malignant status, protein expression, or function.
- **Independent-cohort support:** GSE149614 is a separate published HCC single-cell cohort. It can provide independent-cohort marker context, but the Task 10D.71 calculation is descriptive and marker-based, not an independent label-transfer or orthogonal assay.

## Reference compatibility and independent evidence

NCBI GEO identifies GSE149614 as a public HCC single-cell study with 21 GSM samples and public processed count and normalized-expression files. The original Lu et al. study describes 10 HCC patients sampled from primary tumor, non-tumor liver, portal-vein tumor thrombus, and metastatic lymph node. It reports 53 clusters annotated with canonical markers and compared with the Human Cell Landscape. This makes the cohort a relevant broad-lineage reference, while its original study’s annotation method is still transcriptomic/marker-based rather than an orthogonal tissue assay. The study also reports patient-specific clusters, reinforcing the need to interpret patient-concentrated clusters cautiously. [GEO GSE149614](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE149614); [Lu et al., Nature Communications 2022, DOI 10.1038/s41467-022-32283-3](https://doi.org/10.1038/s41467-022-32283-3); [full article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9357016/).

The metadata file’s six broad labels and the reported 71,915-cell barcode match are recorded in Task 10D.71, but those file contents were not independently opened in this audit. I attempted the official supplementary-file host; the local shell returned `curl: (6) Could not resolve host: ftp.ncbi.nlm.nih.gov`, and the web reader could not open the compressed files. Therefore the Task 10D.71 checksums, count-header/metadata join, per-label counts, patient-level rates, and external marker percentages remain **report-reported, not independently reproduced in Task 10D.72**.

The reference is compatible for broad marker context, not for one-to-one cluster matching: it pools T and NK, lacks separate mast, Treg, and progenitor classes, and has a different tissue mixture. The local and external cohorts have distinct accessions and publications, but no public participant crosswalk was established here; absolute participant non-overlap cannot be proven from public identifiers. Task 10D.71 correctly notes these limits and avoids label transfer, integration, and claims of identical populations.

The marker-reference papers cited in Task 10D.70 are appropriate sources for broad liver-cell marker context: MacParland et al. profiled healthy liver with additional flow/IHC evidence, and Aizarani et al. published a human liver cell atlas. They support marker selection, not direct validation of HCC cluster identities. [MacParland et al., DOI 10.1038/s41467-018-06318-7](https://doi.org/10.1038/s41467-018-06318-7); [Aizarani et al., DOI 10.1038/s41586-019-1373-2](https://doi.org/10.1038/s41586-019-1373-2).

## Cluster-level audit

The table checks that each cluster has a reported classification and whether the underlying evidence supports only broad marker-level interpretation. “Task 10D.71 result” is a reported result; because its GEO matrix was unavailable in this audit, its external numeric basis was not recalculated here.

| Cluster | Task 10D.70 | Task 10D.71 | Audit concern / defensible interpretation |
|---:|---|---|---|
| 0 | Partially supported | Partially agree | Broad T markers; no external CD4-helper resolution. |
| 1 | Partially supported | Cannot assess | Treg markers are present, but the reference has no separate Treg class. |
| 2 | Partially supported | Partially agree | Broad T signal; helper subtype is unresolved. |
| 3 | Partially supported | Cannot assess | Strong mast panel in only 131 cells; no external mast category. |
| 4 | Partially supported | Partially agree | NK/NKT and T-cell signal overlap; external T/NK class is pooled. |
| 5 | Partially supported | Partially agree | Small CD8/T-like cluster; external class cannot validate CD8 subtype. |
| 6 | Partially supported | Partially agree | NK-containing lymphoid pattern; external T/NK label cannot resolve NK versus NKT. |
| 7 | Supported | Agree | Strongest myeloid example: local LYZ/TYROBP/C1QA/CD68 detections and mapped source lineage cohere. Supports broad myeloid marker concordance only. |
| 8 | Ambiguous | Partially agree | Local T-panel detection (33.76%) exceeds NK (25.14%); external pooled T/NK cannot adjudicate. |
| 9 | Partially supported | Partially agree | Broad T signal; small cluster and limited finer subtype resolution. |
| 10 | Ambiguous | Partially agree | Local T panel (33.95%) exceeds NK (19.21%); external pooled T/NK leaves the conflict unresolved. |
| 11 | Ambiguous | Partially agree | Local T panel (48.52%) exceeds NK (21.06%); external pooled T/NK leaves the conflict unresolved. |
| 12 | Partially supported | Partially agree | B/plasma panel is broad; high MZB1/IGKC and low MS4A1 leave subtype unresolved. |
| 13 | Supported | Agree | Endothelial source mapping and PECAM1/VWF/PLVAP/FCN3/CLEC14A detections cohere; broad endothelial marker concordance only. |
| 14 | Supported | Agree | Endothelial markers cohere across mixed tissue; no vascular subtype identity is established. |
| 15 | Partially supported | Partially agree | Fibroblast/stromal markers, but top local patient is P2 (59.8%); sample-specific contribution limits generalization. |
| 16 | Partially supported | Cannot assess | Biliary/epithelial marker pattern; 93.3% normal-labeled and no reference progenitor class; “progenitor” is not established. |
| 17 | Partially supported | Partially agree | Hepatocyte-like markers, but P7 contributes 67.5%; not replicated as a local cluster across patients. |
| 18 | Partially supported | Partially agree | Hepatocyte-like; P15 contributes 99.5%, so patient-specific rather than cross-patient reproducibility. |
| 19 | Partially supported | Partially agree | Hepatocyte-like; P8 contributes 99.5%, same limitation. |
| 20 | Partially supported | Partially agree | Hepatocyte-like; P9 contributes 97.7%, same limitation. |

The three Task 10D.71 “Agree” calls have plausible evidence for a **narrow descriptive statement**: the external study contains broad myeloid/endothelial annotated groups with corresponding marker panels, and the local clusters show those panels. However, the category has no pre-specified quantitative threshold, the exact marker list is not versioned in the reports, and external numeric results could not be recomputed here. “Agree” must not be interpreted as independent validation of a cluster’s identity. For a more reproducible record, use wording such as **“broad-lineage marker concordance (descriptive)”** and publish the calculation inputs and rules.

## Corrections required and remaining scientific limitations

No factual correction to the high-level conclusion is required: both reports stop short of claiming full biological validation. The following corrections or additions are required before their evidence can be independently reproduced or used to assert cluster identity:

1. Publish the exact 54-gene panel, source for every marker, approved symbol/alias mapping, and panel version/hash.
2. Preserve the calculation code or notebook and its environment lock; report gene-level and panel-level summaries so that raw-detection and normalized-expression outputs are distinguishable.
3. Reacquire the exact GEO metadata and count files from the official accession, verify SHA-256 and all cell/sample/patient joins, and rerun the reported reference summaries. The current Task 10D.71 external calculations remain unverified by this audit.
4. Trace the six GEO `celltype` labels to the published 53-cluster annotations or explicitly keep them as submitter-provided broad labels; document any recoding.
5. Predefine qualitative or quantitative thresholds for Supported / Partially supported / Ambiguous / Unsupported and Agree / Partially agree / Cannot assess. Without such a rubric, cluster-level categories are not independently reproducible, even when marker percentages are.
6. For stronger biological support, compare compatible tissue compartments and use patient-level summaries with transparent depth/composition handling; add orthogonal evidence (e.g., validated tissue/protein or pathology evidence) before claiming cell identity or malignancy.
7. Keep patient-dominated clusters (especially 18–20), unresolved T/NK clusters, and reference-unrepresented mast/Treg/progenitor populations explicitly unresolved.

## Methods, files, and validation performed

Read-only inspections covered both requested reports, the canonical HCC AnnData, raw-count reconstruction and reconstruction report, cluster assignments and sidecar, legacy HCC AnnData observations, lineage map, patient/specimen crosswalk, canonical preprocessing log, and QC metadata. AnnData was opened backed read-only; raw-count rows were inspected in 2,000-cell chunks. Local artifact SHA-256 values, cell-ID joins, 21 cluster IDs, marker presence, displayed panel detections, and count-value integrity were checked.

The current inspection environment was Python 3.14.4, AnnData 0.13.4, h5py 3.16.0, NumPy 2.5.1, pandas 3.0.5, and SciPy 1.18.1. The canonical preprocessing log records its generation environment separately (Python 3.11.15, AnnData 0.12.19, Scanpy 1.11.5). The artifact was read successfully in the current environment; preprocessing was not rerun.

No tests were run because no code changed. The project Git status command failed with `fatal: cannot change to '<project path>': Permission denied`; no Git write operation was attempted. No source data, clustering labels, feature stores, source code, database, Docker resource, or readiness status was modified. Temporary GEO download attempts failed before any file was downloaded.

## Final recommendation

**Keep the project decision at partial biological support only.** The HCC artifacts and local marker results are reproducible, and independent published HCC data provide a scientifically relevant broad-lineage reference. The exact independent-reference calculations, full marker-panel provenance, and qualitative status thresholds are not reproducible from the current deliverables. The evidence supports descriptive broad-lineage marker concordance for selected clusters; it does not validate the 21-cluster biological taxonomy, establish malignant cell identity, or authorize target-specific biological conclusions.