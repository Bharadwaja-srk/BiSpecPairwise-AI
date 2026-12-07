# Task 10D.70 — HCC Biological Validation Report

**Assessment date:** 2026-12-06
**Dataset:** HCC, GSE156625
**Scope:** Read-only biological coherence assessment of the existing 21 computational clusters.
**Decision:** **PARTIAL VALIDATION** — selected broad-lineage patterns are supported by same-study label concordance and independently sourced marker references. No cluster is independently validated as a cell type, and the 21-way partition is not established as a biologically reproducible taxonomy.

## Executive decision

The 21 existing Leiden clusters were not altered. All 73,589 computational assignments were joined by exact cell identifier to the HCC canonical matrix, the full-gene raw-count reconstruction, and the legacy same-study author-louvain annotations. The cluster table's sample_id matched patient_tumorsection exactly; patient identity was assessed separately using patientno.

Descriptive marker screening showed coherent broad myeloid, endothelial, fibroblast/stromal, mast, lymphoid, B/plasma, epithelial/progenitor-like, and hepatocyte-like signals in the clusters listed below. However, this is not independent validation of the new clusters: the source lineage mapping is from Sharma et al.'s same GSE156625 study, while external publications supply marker context rather than an independently analyzed reference cohort. Three clusters had conflicting T/NK evidence. Several hepatocyte-like clusters were strongly patient-concentrated. The all-tissue clustering includes primary tumor, adjacent-normal tissue, and a healthy donor, so a hepatocyte-like signal does not establish malignant identity.

Qualitative cluster ratings: **3 Supported, 15 Partially supported, 3 Ambiguous, 0 Unsupported**. “Supported” means only broad-lineage coherence in this bounded screen. It does not mean an independently validated cell-type label. No biological annotations were written into data or attached to cluster IDs.

## Evidence reviewed

### Local artifacts and provenance

- Canonical matrix: data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad — 73,589 cells × 2,000 HVGs; SHA-256 8bdc4a67af1fa6eb9875fc33c82345bfbd472fab2d941a0aff1196ea4215e56a.
- Cluster assignments: data/processed/experiments/clustering_v1/hcc_clusters_v1.csv.gz — 73,589 rows; SHA-256 6d1bc2e3d88b96d901d28db6c035a24765c076fe42c5842774ed4246b650f646.
- Clustering sidecar: data/processed/experiments/clustering_v1/hcc_clustering_v1.json — input hash agrees with the current canonical matrix; reports 21 computational clusters, Scanpy 1.11.5, Leiden, seed stability ARI 0.741, silhouette −0.001, and cluster-to-sample AMI 0.337. The sidecar expressly says biological interpretation was not independently validated.
- Full-gene count source: data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad — 73,589 × 33,694 sparse integer counts; SHA-256 f3c34033738ff94b967323dfa41d00a3cf63d076c6a81265a65902dcbfc38e50; report records GEO matrix hash a7ee36ff1bc4053bfa4e2289f149b8d44d6be77558acf9d238d2b8de17de4ea7 and exact barcode/cell-order reconstruction.
- Reconstruction record: data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_reconstruction_report.json — source matrix is recorded as MatrixMarket integer counts; 33,694 genes retained; cell barcodes matched exactly once; the 19,852 shared genes were cross-checked against the legacy artifact with zero count mismatches. The report warns that GEO metadata had a conflicting “log normalized expression” description; the reconstructed source matrix itself contains nonnegative integer counts.
- Legacy same-study observations: data/processed/hcc_logcounts.h5ad — used only for observation IDs and its author louvain field, not for expression.
- Source lineage map: data/processed/hcc_v2/cluster_lineage_map.csv — maps the 29 author louvain values to broad categories, citing Sharma et al., Table S2/Fig. 1B.
- Sample/patient crosswalk: data/processed/hcc_v2/sample_patient_crosswalk.csv.
- Prior evidence: docs/task_10d_66_four_dataset_clustering_report.md, docs/task_10d_67_four_dataset_scientific_validation_report.md, docs/task_10d_68_biological_validation_initial_assessment.md, docs/task_10d_69_biological_validation_execution_plan.md, and data/processed/experiments/hcc_canonical/{qc_hcc_canonical.json,hcc_canonical_preprocessing.log}.

### Public marker references and provenance

1. MacParland et al. profiled 8,444 cells from five healthy human liver donors and used transcriptomic patterns alongside flow cytometry and immunohistochemistry to identify broad hepatic populations. This is independent marker/reference evidence, not an HCC cohort: [Nature Communications, DOI 10.1038/s41467-018-06318-7](https://doi.org/10.1038/s41467-018-06318-7); [GEO GSE115469](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE115469).
2. Aizarani et al. published an independent human liver cell atlas with GEO data GSE124395 and marker examples including ALB for hepatocytes, CLEC4G/PECAM1 for endothelial cells, and epithelial/biliary markers: [Nature, DOI 10.1038/s41586-019-1373-2](https://doi.org/10.1038/s41586-019-1373-2); [GEO GSE124395](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE124395).
3. The HuBMAP/Azimuth Human Liver reference integrates five published studies and reports 79,492 cells from 29 donors, with broad and finer liver-cell marker sets. Its constituent studies include Aizarani and MacParland: [HuBMAP/Azimuth reference and annotation details](https://azimuth.hubmapconsortium.org/references/). It is an independent reference resource, but its expression matrix was not integrated or transferred in this task.
4. Sharma et al. is the source study for GSE156625 and the author-louvain lineage map. It is same-study annotation evidence and is not independent confirmation: [Cell, DOI 10.1016/j.cell.2020.08.040](https://doi.org/10.1016/j.cell.2020.08.040); [GEO GSE156625](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE156625).

Marker panels used for the descriptive screen were fixed before inspecting cluster summaries and were assembled from the independent liver atlas/reference publications above plus the original broad categories. Panels covered hepatocyte, cholangiocyte/epithelial, endothelial, fibroblast/hepatic-stellate, myeloid, T-cell, NK, B/plasma, Treg, and mast-cell markers. All 54 selected symbols were present exactly once in the full-gene reconstruction. Marker references establish marker relevance, not cell identity or malignancy.

## Methods and reproducibility

- Opened H5AD files read-only with anndata.read_h5ad(..., backed="r").
- Verified shapes, obs/var metadata, symbol uniqueness, stored provenance, hashes, and exact identifier joins. Canonical, raw-count, and legacy observation names were unique and identical. The cluster table contained 73,589 unique cell IDs with no missing or extra cells.
- Joined cluster labels to the author-louvain value and broad lineage map by cell ID. No row-order-only join or barcode guessing was used.
- Verified cluster sample_id equals patient_tumorsection for all cells. patient_id is a distinct library/section key; patientno is the biological patient grouping key.
- Read raw counts in 2,000-cell backed chunks. For selected marker genes only, calculated raw-count detection fraction (count > 0) and descriptive per-cell library-size normalization to 10,000 followed by log1p. No full dense matrix was materialized. Marker percentages below refer to raw-count detection fractions; they are not protein measurements.
- Summarized each cluster by source-lineage composition, tumor/normal status, specimen and patient representation, marker detection, and patient-level marker-panel detection. Patient-level summaries use a descriptive inclusion of at least 20 cells in a cluster for a tumor patient; this is not asserted as a validated sufficiency threshold.
- The source-lineage versus new-cluster adjusted Rand index was 0.373. The partitions have different resolutions (11 mapped broad source categories versus 21 new clusters); this value is descriptive and not an accuracy or validation metric.
- No differential-expression tests, inferCNV, cell-label transfer, clustering rerun, or inferential statistics were performed. No cutoff was selected to optimize cluster classifications.

### Expression-scale interpretation

The canonical matrix is not raw expression: its preprocessing record states total-count normalization to 10,000, natural-log1p, 2,000-gene HVG subset, then zero-centered scaling clipped at 10 before PCA. The stored X is scaled and can contain negative values; its log1p metadata does not mean X remains unscaled log counts. Therefore marker expression was not read from canonical X. Marker screening used the existing, separate full-gene raw-count reconstruction, whose provenance report records integer UMI counts and verifies shared-gene equality against the legacy data. The actual canonical and raw files were not altered.

### Biological sample structure

The 73,589 cells comprise 58 section/library identifiers and 15 patientno groups: 14 HCC patients (P1–P11, P13–P15) plus the separate healthy-donor group HN1. The crosswalk records 57,254 tumor cells, 15,947 adjacent-normal cells, and 388 HN1 cells. The canonical NormalvsTumor field merges the two normal sources; the crosswalk was used to keep HN1 conceptually separate. Cells and sections were not treated as independent patients. The clustering itself contains all tissues together.

## Cluster-level findings

“Source lineage” is the dominant mapped author-louvain lineage among cells in the new cluster. Marker entries show detection percentage among cells in that cluster. “Tumor patients n≥20 cells” counts HCC patient groups contributing at least 20 cells to that cluster; it excludes HN1. “Top patient” is the largest patientno share of the cluster and signals possible patient concentration.

| New cluster | Cells | Dominant same-study lineage (% of cluster) | Marker evidence (% detected) | Tumor / N* | Tumor patients n≥20 | Top patient share | Assessment |
|---:|---:|---|---|---:|---:|---|---|
| 0 | 12,982 | CD4 T-helper (53.6%) | CD3D 65.8, TRAC 56.0, IL7R 49.1, CD8A 17.9 | 84.7 / 15.3 | 14 | P3 33.2% | **Partially supported** — coherent broad T-cell signal, but source mixture and markers do not establish a CD4-helper subtype. |
| 1 | 3,018 | Treg (47.8%) | FOXP3 12.9, IL2RA 18.2, CTLA4 21.2, TIGIT 30.7 | 87.8 / 12.2 | 11 | P3 27.2% | **Partially supported** — regulator-marker signal is present with general T-cell markers; subtype remains uncertain. |
| 2 | 5,653 | CD4 T-helper (61.3%) | CD3D 61.1, CD3E 48.9, TRAC 56.4, IL7R 40.6 | 96.2 / 3.8 | 13 | P9 31.2% | **Partially supported** — broad T-cell markers cohere; source annotation is mixed and does not establish helper subtype. |
| 3 | 131 | Mast cell (90.8%) | TPSAB1 98.5, CPA3 84.0, MS4A2 58.8, KIT 45.0 | 80.2 / 19.8 | 2 | P2 21.4% | **Partially supported** — strong mast-marker pattern, but small cluster and only two tumor patients contribute ≥20 cells. |
| 4 | 6,361 | NK/NKT (67.4%) | NKG7 84.2, GNLY 61.6, KLRF1 24.9; T-cell panel mean 27.4 | 54.2 / 45.8 | 14 | P3 31.5% | **Partially supported** — cytotoxic/NK-like evidence, but T/NKT overlap and mixed tissue prevent a narrower identity. |
| 5 | 369 | CD8 cytotoxic T (75.6%) | CD3D 74.3, TRAC 64.2, CD8A 51.5 | 82.1 / 17.9 | 3 | P3 53.9% | **Partially supported** — cytotoxic T pattern is plausible, but cluster is small and patient-concentrated. |
| 6 | 2,248 | NK/NKT (88.5%) | NKG7 64.2, GNLY 52.8, KLRF1 24.3; T-cell panel mean 27.9 | 31.5 / 68.5 | 10 | P10 40.6% | **Partially supported** — NK/NKT source mapping and markers agree broadly; tissue and patient composition differ from other lymphoid clusters. |
| 7 | 5,641 | Myeloid (97.2%) | LYZ 70.8, TYROBP 84.2, C1QA 51.7, CD68 51.9, S100A9 32.2 | 73.9 / 26.1 | 14 | P9 19.6% | **Supported** — broad myeloid coherence from same-study mapping and independent marker panels across patient groups; macrophage/Kupffer subtype is not assigned. |
| 8 | 4,784 | NK/NKT (54.3%) | T-cell panel mean 33.8 versus NK panel mean 25.1; NKG7 71.0, GNLY 24.0 | 56.0 / 44.0 | 14 | P6 18.9% | **Ambiguous** — source mapping favors NK/NKT, while aggregate marker balance is more T-cell-like; mixed cytotoxic lymphoid identity cannot be resolved. |
| 9 | 449 | CD4 T-helper (55.9%) | CD3D 72.8, TRAC 60.4, IL7R 61.5, CD8A 19.2 | 83.1 / 16.9 | 5 | P3 36.3% | **Partially supported** — broad T-cell evidence is coherent, but cell count and patient representation limit subtype resolution. |
| 10 | 3,674 | NK/NKT (33.8%) | T-cell panel mean 34.0 versus NK panel mean 19.2; NKG7 52.9, GNLY 30.7 | 72.0 / 28.0 | 12 | P3 41.0% | **Ambiguous** — no dominant source lineage and marker panels conflict; five source categories each exceed 5% of the cluster. |
| 11 | 796 | NK/NKT (57.2%) | T-cell panel mean 48.5 versus NK panel mean 21.1; NKG7 66.8, GNLY 22.1 | 83.0 / 17.0 | 11 | P3 23.0% | **Ambiguous** — the source label is NK/NKT, but the stronger T-cell panel prevents confident correspondence. |
| 12 | 1,398 | B cell (97.7%) | CD79A 61.7, MZB1 93.3, IGKC 93.8, MS4A1 1.5 | 67.7 / 32.3 | 11 | P3 35.6% | **Partially supported** — broad B/plasma lineage is coherent; high antibody-secretion markers and low MS4A1 leave B versus plasma state unresolved. |
| 13 | 7,473 | Endothelial (98.4%) | PECAM1 43.1, VWF 40.7, PLVAP 53.5, FCN3 22.0, CLEC14A 22.5 | 82.2 / 17.8 | 14 | P13 43.5% | **Supported** — broad endothelial coherence across patients; endothelial subtype and patient-specific abundance are unresolved. |
| 14 | 3,736 | Endothelial (99.7%) | PECAM1 51.2, VWF 19.8, PLVAP 20.1, FCN3 21.0, CLEC14A 31.8 | 46.8 / 53.2 | 14 | P15 31.8% | **Supported** — broad endothelial coherence across patients and both tissue categories; no narrower vascular identity is assigned. |
| 15 | 1,908 | Fibroblast (98.5%) | ACTA2 86.6, DCN 58.3, COL1A1 44.6, COL3A1 40.0, RBP1 42.6 | 84.6 / 15.4 | 11 | P2 59.8% | **Partially supported** — stromal/fibroblast marker pattern is coherent, but strong P2 concentration and absence of a malignant/CAF assay limit interpretation. |
| 16 | 343 | Bi-potent progenitor (95.3%) | KRT8 83.1, KRT19 65.9, KRT7 36.2, SOX9 25.1, EPCAM 22.4 | 6.7 / 93.3 | 5 | P9 43.7% | **Partially supported** — epithelial/biliary-like marker coherence does not prove a progenitor identity; this cluster is predominantly normal-labeled. |
| 17 | 3,241 | Hepatocyte (99.9%) | ALB 99.5, FABP1 88.8, TTR 88.9, ASGR1 46.1 | 99.5 / 0.5 | 6 | P7 67.5% | **Partially supported** — hepatocyte-like program is strong, but the cluster is patient-concentrated and tumor-labeled status does not establish malignancy. |
| 18 | 3,640 | Hepatocyte (99.9%) | ALB 91.2, TTR 83.9, ASGR1 43.2, FABP1 19.3 | 99.9 / 0.1 | 1 | P15 99.5% | **Partially supported** — hepatocyte-like markers align, but almost all cells are from one patient; reproducible cross-patient identity cannot be assessed. |
| 19 | 4,792 | Hepatocyte (99.4%) | ALB 99.7, FABP1 72.1, TTR 54.7, ASGR1 34.1 | 100.0 / 0.0 | 1 | P8 99.5% | **Partially supported** — hepatocyte-like markers align, but the cluster is almost entirely one patient. |
| 20 | 952 | Hepatocyte (99.9%) | ALB 95.4, ASGR1 81.7, APOB 55.3, TTR 47.3 | 99.9 / 0.1 | 1 | P9 97.7% | **Partially supported** — hepatocyte-like markers align, but the cluster is almost entirely one patient. |

*N = adjacent-normal plus HN1 in the canonical NormalvsTumor field. HN1 is kept as a separate healthy donor in the source crosswalk. The tumor / N percentages are descriptive fractions within the cluster, not biological validation scores.

For source-lineage expected panels, per-patient median panel detection (tumor patients with at least 20 cells in the cluster) ranged from 34.2% for cluster 0 to 60.3% for cluster 9; key broader examples were cluster 7 myeloid 45.3%, cluster 13 endothelial 34.6%, cluster 14 endothelial 27.8%, and cluster 15 fibroblast/HSC 35.5%. Clusters 18–20 each had only one tumor patient contributing at least 20 cells. Per-patient quantities are descriptive and should not be treated as independent validation statistics.

## Biological interpretation and limitations

- The whole-matrix clustering is tissue-mixed. Cluster enrichment for tumor versus N does not make a cluster a malignant-cell call. NormalvsTumor=T is specimen context, not a cell-level malignancy assay.
- The 58 patient_tumorsection groups are specimens/sections, not independent patients. patientno identifies 14 HCC patient groups plus HN1. Repeated sections from one patient remain one biological group.
- The source lineage map is based on the original study's louvain groupings, not an independent annotation campaign. The computed ARI summarizes partition correspondence only.
- The marker screen is broad and transcript-level. Dropout, ambient RNA, dissociation bias, disease state, and patient effects can alter marker detection. RNA is not protein abundance, cell surface protein, function, therapeutic efficacy, or safety.
- Hepatocyte clusters 17–20 have strong patient concentration; clusters 18–20 are effectively one-patient partitions under the ≥20-cell descriptive summary. They may reflect patient/tumor-state heterogeneity, batch/sample structure, or other technical factors; this analysis cannot distinguish these explanations.
- Clusters 8, 10, and 11 have T/NK conflicts. Clusters 0, 1, 2, 4, 5, 6, and 9 resolve only to broad lymphoid patterns, not specific functional states.
- Cluster 16's source “bi-potent progenitor” label is not independently proven by epithelial markers, particularly because most cells are normal-labeled.
- HCC canonical X is zero-centered scaled expression after log-normalization and HVG selection, not raw counts. The marker screen therefore used the separate raw-count reconstruction with exact matching cell IDs. The GEO sample description contains a normalization wording conflict, preserved in the raw reconstruction report; no current GEO payload was downloaded again in this task.
- HCC clustering computational metrics are not biological evidence. The near-zero negative silhouette and cluster/sample association caution against treating the 21 groups as clean, sample-independent populations.

## Reproducibility and validation record

### Commands and checks executed

- PowerShell listing/reading of Task 10D.66–10D.69 reports, HCC manifests, canonical preprocessing log/QC JSON, reconstruction report, lineage map, and clustering sidecar.
- Get-FileHash -Algorithm SHA256 on the canonical H5AD, raw-count reconstruction, and HCC cluster table; all hashes matched their recorded manifests/sidecars.
- Python 3.14.4; h5py 3.16.0; NumPy 2.5.1; pandas 3.0.5; SciPy 1.18.1; AnnData 0.13.4. Local psutil was unavailable, so peak RAM was not measured. Files were read backed and marker values processed in 2,000-cell chunks; no complete dense matrix was materialized.
- Read-only Python checks for exact IDs, metadata groups, symbol uniqueness, and marker detection/patient summaries.

No tests were run: no source code or tests were changed. Git status could not be obtained: git -C <project> status --short --branch returned “Permission denied” at the project path. No Git write operation was attempted.

### Preservation

Only this report was created. No source code, source dataset, H5AD artifact, feature store, label, cluster assignment, database, Docker resource, or readiness status was modified. No preprocessing, clustering, label transfer, feature generation, model training, or model evaluation was run.

## Task 10D.70 final decision

**PARTIAL VALIDATION.** Broad-lineage marker coherence and same-study source-lineage correspondence are present for selected clusters. Ambiguous T/NK clusters and patient-concentrated hepatocyte-like clusters remain unresolved. No cluster is independently validated by an external cell-level comparison or orthogonal tissue assay; the overall 21-cluster biological interpretation remains **not independently validated**.

## Task 10D.71 handoff

A suitable independent HCC reference is identifiable for the next stage: Lu et al., GSE149614 (10 HCC patients; primary tumor, non-tumor liver, PVTT, and metastatic lymph-node samples), with processed single-cell expression and source metadata available through GEO. Its raw data are controlled-access, so only public processed data and public annotations may be considered without authorization. Before claiming cross-study reproducibility, verify the reference's cell-level annotation provenance, identifier joins, feature-symbol compatibility, tissue/sample structure, and any possible participant overlap; then compare broad marker profiles with patient-aware summaries without label transfer. Similarity alone must not be called identity.


