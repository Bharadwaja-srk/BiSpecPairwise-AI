# Task 10D.73 — HCC Final Biological Evidence Validation and Reproducibility

**Assessment date:** 2026-12-06
**Dataset:** HCC, GSE156625
**Final decision:** **PARTIAL BROAD-LINEAGE SUPPORT ONLY**
**Scope:** Read-only validation of the existing 21 computational clusters, with a versioned marker panel, explicit descriptive criteria, and a reproducible comparison to public GSE149614 materials.

## Executive decision

The evidence supports broad transcriptomic marker concordance for selected clusters, but it does not validate the 21-cluster partition as a reproducible cell-type taxonomy. The corrected Task 10D.73 screen classified **5 clusters as Supported at broad-lineage level, 8 as Partially supported, 5 as Ambiguous, 3 as Not assessable, and 0 as Unsupported**. “Supported” is an operational descriptive label under the criteria in `docs/task_10d_73_hcc_validation_criteria.md`; it is not a clinical, pathology, protein, functional, or cell-identity validation claim.

The strongest broad-lineage examples are cluster 7 (myeloid), clusters 13–14 (endothelial), cluster 12 (B/plasma), and cluster 15 (fibroblast/HSC). Clusters 12 and 15 pass the newly explicit threshold screen but remain broad and qualified: B versus plasma is unresolved, and cluster 15’s largest HCC patient contribution is 59.9%, immediately below the prespecified 60% flag. The 5 T/NK-related clusters remain Ambiguous because local marker/source evidence conflicts and GSE149614 annotates a pooled T/NK class. Hepatocyte-like clusters 17–20 remain only Partially supported; clusters 18–20 are each almost entirely one HCC patient, and none can be called malignant from RNA markers or tumor-section origin.

A correction was made before the final classification: the first Task 10D.73 computation counted the HN1 healthy donor among the 15 `patientno` groups as if it were an HCC patient. The final version excludes HN1 from HCC-patient recurrence, direction, and concentration denominators, while retaining it as a separate tissue-composition category. The first output remains in the task workspace but is explicitly superseded; the final calls below use the corrected v4 output and criteria hash.

No project source code, data, expression matrix, feature store, clustering assignment, model, database, Docker resource, or global readiness status was changed. The read-only reassessment helper was stored in the separate task workspace. No clustering, label transfer, differential-expression test, inferential test, or model analysis was run.

## Evidence reviewed

### Local GSE156625 artifacts

| Artifact | Verified content and provenance |
|---|---|
| `data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad` | 73,589 cells × 2,000 HVGs; SHA-256 `8bdc4a67af1fa6eb9875fc33c82345bfbd472fab2d941a0aff1196ea4215e56a`. The preprocessing log records normalize-total to 10,000, log1p, 2,000 HVGs, zero-centered scaling clipped at 10, then PCA. Its `X` is scaled expression, not raw counts, and was not used for marker detection. |
| `data/processed/experiments/clustering_v1/hcc_clusters_v1.csv.gz` | 73,589 cell assignments, 21 clusters; SHA-256 `6d1bc2e3d88b96d901d28db6c035a24765c076fe42c5842774ed4246b650f646`. Cluster IDs and assignments were read only. |
| `data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad` | 73,589 × 33,694 full-gene reconstruction; SHA-256 `f3c34033738ff94b967323dfa41d00a3cf63d076c6a81265a65902dcbfc38e50`. Existing reconstruction report records integer GEO count values, exact barcode/cell-order reconciliation, and zero count mismatches on the 19,852 genes shared with the legacy artifact. This was the marker-detection source. |
| `data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_reconstruction_report.json` | Documents the source MatrixMarket matrix, count reconstruction, and the conflicting GEO wording about normalization. The reconstructed matrix values, rather than the ambiguous GEO descriptive wording, were treated as the raw-count evidence. |
| `data/processed/experiments/clustering_v1/hcc_clustering_v1.json` | Existing computational provenance reports 21 clusters, Scanpy 1.11.5, Leiden, seed-stability ARI 0.741, silhouette −0.001, and cluster/sample AMI 0.337. These are computational diagnostics, not biological validation. |
| `data/processed/hcc_v2/cluster_lineage_map.csv` and `data/processed/hcc_v2/sample_patient_crosswalk.csv` | Same-study author-lineage and specimen/patient context. The lineage map derives from GSE156625 and is not independent biological confirmation. |

The cell joins were exact by cell identifier. The 73,589-cell cluster table `sample_id` matches `patient_tumorsection`; the 58 `patient_tumorsection`/library groups are specimens or libraries, not independent patients. `patientno` represents 14 HCC patient groups (P1–P11, P13–P15) plus HN1, a separate healthy donor. Local tissue composition is 57,254 tumor cells, 15,947 adjacent-normal cells, and 388 HN1 cells. These are cell counts, not patient counts.

### Independent-source cohort GSE149614

The official [GEO GSE149614 record](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE149614) and original Lu et al. publication ([Nature Communications, DOI 10.1038/s41467-022-32283-3](https://doi.org/10.1038/s41467-022-32283-3); [full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC9357016/)) identify a separate HCC single-cell study. The paper reports 10 HCC patients and four sampled sites—tumor, non-tumor liver, portal-vein tumor thrombus, and metastatic lymph node—and describes 53 clusters annotated with canonical markers and compared with the Human Cell Landscape. Its annotations are transcriptomic/marker-based, not an orthogonal assay; it also reports patient-specific clusters.

The exact files retrieved from the official GEO supplementary directory are stored outside the project data tree under `reference_inputs/task_10d_73_gse149614_v1/`:

- `GSE149614_HCC.metadata.updated.txt.gz`: 489,882 bytes; SHA-256 `4c547861aec44be917ed2340645d6b30009fff4c77853e878fd61c037bc6e8c8`.
- `GSE149614_HCC.scRNAseq.S71915.count.txt.gz`: 165,349,783 bytes; SHA-256 `6010d634ad9a22f30b3331d2dfbbdd7934b52aae54e25182d93c69c451ab46bf`.
- Official URLs: [GEO metadata](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE149nnn/GSE149614/suppl/GSE149614_HCC.metadata.updated.txt.gz) and [GEO counts](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE149nnn/GSE149614/suppl/GSE149614_HCC.scRNAseq.S71915.count.txt.gz).

The supplied metadata has 71,915 unique cells, 21 samples, 10 patient labels, and four site labels. The count file has 25,712 unique gene rows and 71,915 cell columns; its cell header exactly matches metadata `Cell` IDs in the same order, with no unmatched IDs. All 54 panel symbols occur exactly once, and no negative marker counts were found. The versioned `gse149614_sample_crosswalk_v1.tsv` contains 21 sample-level rows and sums to 71,915 cells. Each sample maps to one source patient and one site in the metadata. The four site counts are Tumor 34,414; Normal 28,687; PVTT 5,971; and Lymph 2,843. The six broad source `celltype` labels are T/NK, Hepatocyte, Myeloid, B, Endothelial, and Fibroblast.

This is an independent **study/accession-level** reference for broad marker context, not evidence of one-to-one cluster replication. Public identifiers do not establish that every participant is disjoint from GSE156625; a cross-study participant linkage was not available. The external count matrix was used for raw detection summaries only. Its separate normalized-expression file was not retrieved or analyzed in this task.

### Marker panel and stable gene mapping

`docs/task_10d_73_hcc_marker_panel_v1.md` records 54 positive/supporting marker symbols across ten broad panels, with stable human Ensembl gene IDs, positive role, evidence level, and specificity caveats. A read-only Ensembl symbol lookup dated 2026-12-06 returned 54 unique GRCh38 IDs for 54 unique symbols; the response is preserved as `reference_inputs/task_10d_73_gse149614_v1/ensembl_symbol_mapping_v1.json`. Each symbol was present once in the local full-gene reconstruction. These IDs are a current mapping aid, not identifiers recovered from the original source matrix. No gene is assigned an exclusionary role: non-detection is not evidence against identity.

The panel draws broad-lineage context from Lu et al., MacParland et al. ([DOI 10.1038/s41467-018-06318-7](https://doi.org/10.1038/s41467-018-06318-7); [GEO GSE115469](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE115469)), and Aizarani et al. ([DOI 10.1038/s41586-019-1373-2](https://doi.org/10.1038/s41586-019-1373-2); [GEO GSE124395](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE124395)). For many panel genes, earlier task reports did not document an individual gene-level source; the panel labels such rows as lineage-panel context rather than implying gene-by-gene validation.

## Methods, criteria, and reproducibility

The criteria are version 1.1 in `docs/task_10d_73_hcc_validation_criteria.md`. They borrow the published marker screen’s detectable-cell percentage difference as a descriptive threshold, then require multi-marker evidence, same-cell detection of at least two markers, patient recurrence, and broad external-reference concordance. The local thresholds include at least two panel genes detected in at least 20% of cluster cells; panel detection at least 1.2× the within-dataset comparison rate; a ≥20 percentage-point same-cell co-detection difference in at least 70% of eligible HCC patients; at least three HCC patients with positive direction in ≥70% of eligible patients; no single HCC patient >60% of HCC-patient cluster cells; and external panel detection at least 1.2× the other-label rate with expected direction in ≥70% of eligible reference patients. No cells were treated as independent inferential replicates and no cell-level p-values were computed.

The Task 10D.70–10D.72 results were already known, so this was not blinded preregistration. The 60% concentration and 20% detection criteria were frozen before the corrected final computation; the HN1 correction changed the **group definition**, not numerical thresholds. The criteria are operational screening rules, not clinically or biologically validated cutoffs. In particular, cluster 15’s maximum HCC-patient share is 59.9%, so its status is sensitive to the chosen threshold and should be reviewed as such.

The corrected script `reference_inputs/task_10d_73_gse149614_v1/reassess_local_hcc_clusters_v2.py` opened the raw reconstruction backed read-only and processed cells in 1,000-cell chunks. It calculated raw-count detection (`count > 0`), panel prevalence, same-cell ≥2-marker co-detection, patient-specific direction, patient-by-tissue summaries, and descriptive per-cell CP10k/log1p marker means using the sum of the full-gene raw counts as each cell’s library denominator. The code excludes HN1 from cancer-patient counts, directions, and top-patient concentration. It kept HN1 separate in tissue composition. No full dense matrix, source dataset rewrite, or cluster mutation was performed.

The final corrected, provenance-matched run is `local_hcc_cluster_reassessment_v4.json` in the versioned task reference directory. It records:

- Input shape 73,589 × 33,694; exact ordered cell alignment; exact `sample_id`/`patient_tumorsection` match; 54 unique mapped marker symbols.
- Canonical/raw/cluster hashes listed above and criteria SHA-256 `980164b3192136b61a75f083370c7eda7ef75a4a363b3176a74b37a13f901989`.
- CP10k denominator: full-gene raw matrix row sum per cell; transform: CP10k followed by `log1p`; chunk size 1,000.
- Runtime: 128.73 seconds. Peak memory was not measured.
- Software in the inspection environment: Python 3.14.4, NumPy 2.5.1, pandas 3.0.5, SciPy 1.18.1, AnnData 0.13.4, and h5py 3.16.0.

A provenance discrepancy remains: the inherited `obs.n_counts` differs from the full-gene reconstructed row total in 21,435 cells, with maximum absolute difference 2,139. The new summaries therefore use the actual full-gene matrix row sums, not `obs.n_counts`; the origin of the inherited metadata mismatch was not established. Raw detection and co-detection use reconstructed integer counts and do not depend on that inherited field.

The corrected script SHA-256 is `a79192e0621d4b5441b00288c2366c0d2f07a1b9fe78254cb4080d3b9115f117`; final result SHA-256 is `55afe2096dde1e4e5b3a1e10ffbfdc46d4434bc1d41e039ad75417f7df2c8d21`. The earlier `local_hcc_cluster_reassessment_v1.json` (SHA-256 `602bda55ae783de60d35fd51c3396665d61e5e5b9cfa577f04dcaf86ef9518f5`) is retained for audit history but **superseded** because it counted the HN1 donor in the patient grouping. Intermediate corrected v2 and v3 JSON outputs are retained but superseded: v2 was generated before whitespace normalization, and v3 preceded the final criteria clarification that discloses the initial HN1 counting error. Their numerical criteria and classifications match v4. The v4 output binds to the final criteria SHA-256.

## Corrected assessment of all 21 clusters

“Panel %” is the mean raw-count detection fraction across the candidate panel in the cluster versus all other cells. “2+ Δ” is the percentage-point difference in the fraction of cells with at least two panel genes detected. “HCC patients direction” counts only `patientno` groups other than HN1 with at least 20 cluster cells. Tissue percentages are Tumor / Adjacent-normal / HN1. External comparisons are marker-panel detection in the expected broad reference label versus other labels; they do not imply transferred identities.

| Cluster | Candidate broad panel | Cells; tissue % T/AdjN/HN1 | Panel % cluster/other | 2+ Δ (pp) | HCC patient direction; top patient share | GSE149614 evidence | Classification and bounded interpretation |
|---:|---|---|---:|---:|---|---|---|
| 0 | T cell | 12,982; 84.7/14.3/1.0 | 46.7/19.0 | +45.4 | 14/14; P3 33.6% | T/NK pooled; subtype unresolved | **Partially supported** — coherent broad T-marker pattern; no CD4/helper identity. |
| 1 | Treg | 3,018; 87.8/11.9/0.3 | 20.8/3.5 | +23.0 | 11/11; P3 27.3% | No Treg label | **Not assessable** independently — local Treg-associated signal exists, but reference has no separate Treg comparator. |
| 2 | T cell | 5,653; 96.2/3.7/0.1 | 44.4/22.2 | +35.8 | 12/13; P9 31.2% | T/NK pooled; subtype unresolved | **Partially supported** — broad T signal; no helper subtype and one eligible patient lacks positive direction. |
| 3 | Mast | 131; 80.2/19.1/0.8 | 71.6/0.1 | +90.8 | 2/2; P2 21.5% | No mast label | **Not assessable** independently — strong local mast-marker pattern, but only 131 cells and no external mast category. |
| 4 | NK | 6,361; 54.2/43.9/1.9 | 35.1/8.6 | +51.2 | 14/14; P3 32.1% | T/NK pooled; subtype unresolved | **Ambiguous** — NK/T overlap and mixed tumor/adjacent-normal composition prevent subtype assignment. |
| 5 | T cell | 369; 82.1/17.9/0.0 | 50.0/23.8 | +41.9 | 3/3; P3 53.9% | T/NK pooled; CD8 unresolved | **Partially supported** — plausible T pattern, small cluster and patient concentration limit resolution. |
| 6 | NK | 2,248; 31.5/68.4/0.0 | 29.4/10.3 | +34.9 | 10/10; P10 40.6% | T/NK pooled; subtype unresolved | **Ambiguous** — overlapping T/NK evidence and strong adjacent-normal representation. |
| 7 | Myeloid | 5,641; 73.9/25.8/0.3 | 45.7/3.2 | +83.9 | 14/14; P9 19.6% | Myeloid 68.12/26.49%; 10/10 reference patients | **Supported, broad lineage only** — local multigene/co-detection and patient recurrence plus external broad myeloid concordance pass the screen. |
| 8 | T cell | 4,784; 56.0/42.6/1.4 | 33.8/23.2 | +15.3 | 11/14; P6 19.2% | T/NK pooled; cannot adjudicate conflict | **Ambiguous** — same-study NK/NKT mapping and stronger local T panel conflict; co-detection difference is below the operational 20 pp threshold. |
| 9 | T cell | 449; 83.1/16.7/0.2 | 53.7/23.7 | +47.3 | 5/5; P3 36.4% | T/NK pooled; subtype unresolved | **Partially supported** — broad T-marker evidence, but small cluster and no external T subtype. |
| 10 | T cell | 3,674; 72.0/27.9/0.1 | 34.0/23.4 | +16.5 | 8/12; P3 41.1% | T/NK pooled; cannot adjudicate conflict | **Ambiguous** — source lineage and T/NK panels conflict; co-detection difference is below 20 pp. |
| 11 | T cell | 796; 83.0/16.8/0.1 | 48.5/23.6 | +34.9 | 11/11; P3 23.0% | T/NK pooled; cannot adjudicate conflict | **Ambiguous** — same-study NK/NKT mapping conflicts with stronger T-panel evidence. |
| 12 | B/plasma | 1,398; 67.7/32.3/0.1 | 55.1/8.3 | +89.2 | 11/11; P3 35.6% | B 60.81/18.28%; 9/9 reference patients | **Supported, broad lineage only** — B/plasma panel and external B-label concordance pass; B versus antibody-secreting/plasma state remains unresolved. |
| 13 | Endothelial | 7,473; 82.2/17.7/0.1 | 30.6/2.1 | +53.9 | 14/14; P13 43.5% | Endothelial 54.35/5.91%; 9/9 reference patients | **Supported, broad lineage only** — local recurrence and broad external endothelial marker concordance pass; subtype is unassigned. |
| 14 | Endothelial | 3,736; 46.8/53.0/0.2 | 24.0/4.0 | +38.0 | 12/14; P15 31.9% | Endothelial 54.35/5.91%; 9/9 reference patients | **Supported, broad lineage only** — broad endothelial signal recurs in ≥70% of eligible local HCC patients and across external reference patients; tumor and adjacent-normal cells are both represented. |
| 15 | Fibroblast/HSC | 1,908; 84.6/15.2/0.2 | 49.6/1.1 | +76.1 | 11/11; P2 59.9% | Fibroblast 67.45/6.97%; 9/9 reference patients | **Supported, threshold-sensitive and broad only** — local/external fibroblast-HSC screen passes; the top-patient share is just below 60%, and CAF/HSC identity is not established. |
| 16 | Cholangiocyte/epithelial | 343; 6.7/89.5/3.8 | 46.5/1.9 | +69.3 | 5/5; P9 45.5% | No cholangiocyte/progenitor label | **Not assessable** independently — local epithelial/biliary signal is mostly in adjacent-normal-labeled tissue and cannot establish a progenitor identity. |
| 17 | Hepatocyte | 3,241; 99.5/0.4/0.0 | 58.5/9.6 | +81.5 | 6/6; P7 67.5% | Hepatocyte 69.68/27.23%; 10/10 reference patients | **Partially supported** — hepatocyte-like markers and external broad context agree, but one HCC patient contributes >60%; tumor-section context does not prove malignancy. |
| 18 | Hepatocyte | 3,640; 100.0/0.1/0.0 | 44.6/10.1 | +68.4 | 1/1; P15 99.5% | Hepatocyte 69.68/27.23%; 10/10 reference patients | **Partially supported** — broad hepatocyte-like signal, but one-patient concentration prevents cross-patient reproducibility. |
| 19 | Hepatocyte | 4,792; 100.0/0.0/0.0 | 47.1/9.3 | +76.5 | 1/1; P8 99.5% | Hepatocyte 69.68/27.23%; 10/10 reference patients | **Partially supported** — broad hepatocyte-like signal, but one-patient concentration prevents cross-patient reproducibility. |
| 20 | Hepatocyte | 952; 99.9/0.1/0.0 | 52.3/11.2 | +75.5 | 1/1; P9 97.7% | Hepatocyte 69.68/27.23%; 10/10 reference patients | **Partially supported** — broad hepatocyte-like signal, but one-patient concentration prevents cross-patient reproducibility. |

### Interpretation of the classifications

- The old Task 10D.70 qualitative ratings (3 Supported, 15 Partially supported, 3 Ambiguous) and Task 10D.71 “Agree”/“Partially agree” labels used no predeclared quantitative rule. Task 10D.72 correctly cautioned that the three “Agree” calls were not evidence of exact cluster identity and that the external calculations were not then reproducible from its workspace.
- Task 10D.73 retrieved the exact GEO supplementary files, verified their hashes and cell/sample joins, versioned the panel, defined the quantitative screen, and reran the local summaries. Under that explicit but operational rule, clusters 12 and 15 join clusters 7, 13, and 14 in the broad-lineage **Supported** category. This status change reflects the new documented rule and reproduced external data, not a change to any dataset or cluster assignment.
- GSE149614 supports cohort-level marker enrichment for broad myeloid, B, endothelial, fibroblast, and hepatocyte labels. The external cohort’s pooled T/NK label cannot distinguish T from NK or resolve Treg; it has no separately labeled mast or cholangiocyte/progenitor class. No one-to-one matching between its 53 clusters and BSPAI’s 21 clusters was attempted.

## Remaining limitations and evidence gaps

1. **No orthogonal identity validation.** Marker counts are RNA evidence. No matched protein, flow cytometry, immunohistochemistry, spatial assay, histopathology review, or validated malignancy assay was integrated for the 21 clusters.
2. **No malignant-cell determination.** Tumor section label is specimen context. Hepatocyte markers and tumor-labeled cells cannot distinguish malignant cells from nonmalignant hepatocytes, ambient RNA, or other liver states without additional evidence.
3. **Reference label granularity.** GSE149614’s six broad categories are marker/transcriptome based. T/NK is pooled; Treg, mast, and cholangiocyte/progenitor classes are not separately available. It is a relevant independent study, not an orthogonal gold standard.
4. **Participant overlap not reconciled.** The accessions are distinct studies, but no cross-study patient linkage establishes absolute participant non-overlap.
5. **Tissue composition and patient effects.** The 21 clusters were generated from tumor, adjacent-normal, and HN1 cells together. Clusters 4, 6, 8, 10, and 11 have T/NK ambiguity; clusters 17–20 are strongly patient-concentrated; cluster 16 is overwhelmingly adjacent-normal-labeled. Per-patient tissue summaries are retained in the result JSON, but they do not eliminate selection, batch, or tissue-composition effects.
6. **Panel provenance is bounded.** The panel is now versioned and mapped, but the original Task 10D.70 code/panel manifest was absent; this v1 panel records the set reproduced from existing task evidence and cannot prove historical calculations used precisely the same panel. Individual gene-level citations remain incomplete for some entries.
7. **Expression metadata discrepancy.** The 21,435-cell mismatch between inherited `obs.n_counts` and full-gene raw totals remains unexplained. The current CP10k summaries are reproducible from raw counts, but inherited QC metadata should not be reused as their denominator.
8. **Operational thresholds.** The thresholds enable consistent review but have not been validated as biological cutoffs. Cluster 15 is especially near the 60% patient-concentration boundary. Threshold passing is not statistical significance, and no hypothesis tests were performed.
9. **Normalized reference values unavailable.** The external GEO raw count matrix was inspected; the separate normalized reference file was not retrieved. Cross-cohort concordance here is based on raw detection fractions, not matched normalized expression.
10. **No clinical inference.** These findings do not support target efficacy, safety, treatment response, clinical ranking, or supervised model readiness.

## Validation record and files

### Files created or updated

- Created: `docs/task_10d_73_hcc_final_biological_validation_report.md` (this report).
- Created earlier in Task 10D.73 and retained: `docs/task_10d_73_hcc_marker_panel_v1.md`.
- Created earlier in Task 10D.73 and clarified to v1.1: `docs/task_10d_73_hcc_validation_criteria.md` (adds explicit HN1 exclusion and count-denominator caveat; numeric thresholds were not changed).
- Versioned external inputs and reproducibility outputs are under `reference_inputs/task_10d_73_gse149614_v1/` in the task workspace; they are outside the project data tree. The final v2 script and v4 output are distinct from the retained, superseded intermediate JSON runs.

### Commands and checks

- Read-only inspection of Task 10D.69–10D.72 reports, HCC source manifests/reconstruction record, canonical preprocessing log, cluster sidecar, lineage map, and patient/specimen crosswalk.
- Downloaded only the public GSE149614 metadata and raw-count supplementary files from the official NCBI GEO FTP directory; computed and rechecked SHA-256 hashes, cell IDs, sample/patient/site mappings, gene-row uniqueness, and the 54 marker rows.
- Ran the corrected, chunked read-only reassessment script `reassess_local_hcc_clusters_v2.py`; it verified 73,589 cells, 21 unique cluster IDs, exact ordered cell alignment, exact sample-ID mapping, all 54 symbols, and a matching final criteria hash. Runtime was 128.73 seconds.
- Checked the result JSON: 21 unique cluster entries and status counts 5/8/5/3/0 (Supported/Partially supported/Ambiguous/Not assessable/Unsupported).
- No project test suite was run because no application or analysis source code was changed. Peak RAM was not recorded. Git status access to the project path was denied in this environment; no Git write operation was attempted.

### Preservation

No HCC source or processed AnnData was written. No cluster assignment, feature store, clinical label, model artifact, database, Docker volume, or readiness status was modified. No package was installed. No clustering, preprocessing, label transfer, model training, or evaluation was run.

## Final decision

**PARTIAL BROAD-LINEAGE SUPPORT ONLY.** Clusters 7, 12, 13, 14, and 15 meet the corrected descriptive broad-lineage screen. The remaining clusters are partial, ambiguous, or not independently assessable for the stated lineage, and no cluster is established as a validated cell type or malignant population. Independent marker concordance is useful corroboration, but it is not orthogonal biological validation. Keep all project-wide readiness decisions unchanged and require qualified biological review plus appropriate orthogonal or higher-resolution evidence before attaching cell-type identities or making target-specific claims.

## Source references

- [GEO GSE156625](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE156625) — original BSPAI HCC dataset.
- [Sharma et al., Cell, DOI 10.1016/j.cell.2020.08.040](https://doi.org/10.1016/j.cell.2020.08.040) — original GSE156625 study and same-study lineage context.
- [GEO GSE149614](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE149614) — external HCC reference accession and supplementary files.
- [Lu et al., Nature Communications, DOI 10.1038/s41467-022-32283-3](https://doi.org/10.1038/s41467-022-32283-3) — external cohort design and marker-based annotation context.
- [MacParland et al., Nature Communications, DOI 10.1038/s41467-018-06318-7](https://doi.org/10.1038/s41467-018-06318-7) — independent healthy-liver atlas context.
- [Aizarani et al., Nature, DOI 10.1038/s41586-019-1373-2](https://doi.org/10.1038/s41586-019-1373-2) — independent human liver cell atlas.