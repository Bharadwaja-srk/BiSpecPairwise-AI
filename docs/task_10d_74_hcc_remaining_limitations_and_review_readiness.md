# Task 10D.74 — HCC Remaining Biological Limitations and Scientific Review Readiness

**Assessment date:** 2026-12-06  
**Dataset:** HCC — GSE156625  
**Decision:** **CONDITIONALLY READY — SPECIFIC EVIDENCE GAPS REMAIN**  
**Scope:** Read-only provenance investigation and a bounded reviewer package. No clustering labels or Task 10D.73 classifications were changed.

## Executive decision

The HCC evidence package can proceed to qualified human review **for broad-lineage marker coherence only**. It is not ready for endorsement of the 21 computational clusters as a validated cell-type taxonomy, for malignant-cell identification, or for a claim of participant-independent replication.

The prior status remains **PARTIAL BROAD-LINEAGE SUPPORT ONLY**: 5 clusters are Supported at broad-lineage level (7, 12, 13, 14, 15), 8 are Partially supported (0, 2, 5, 9, 17–20), 5 are Ambiguous (4, 6, 8, 10, 11), 3 are Not assessable (1, 3, 16), and none is Unsupported. These are the Task 10D.73 operational categories, not verified cell identities.

The `obs.n_counts` discrepancy is explained by two different gene universes. The preserved field exactly matches the rounded sum of counts reconstructed from the original AnnData `raw` slot’s 19,852 genes. The later full-GEO reconstruction has 33,694 genes, including 13,842 additional genes; their nonzero counts increase totals for 21,435 cells. The canonical artifact’s `bspai_total_counts` and Scanpy `total_counts` match the complete reconstructed totals for every cell. This is a metadata-scope difference, not evidence that the full-gene count reconstruction or canonical artifact is corrupt.

Patient-concentration findings are confirmed with HN1 excluded from cancer-patient denominators. Clusters 18–20 are concentrated in three different HCC patients, each across multiple tumor sections. This is compatible with patient-specific biology or specimen effects; the data do not establish which explanation is correct. Cross-participant overlap between GSE156625 and GSE149614 remains **unknown** because the available records contain no shared participant key.

## Part A — `obs.n_counts` provenance and discrepancy

### Evidence chain

| Artifact or record | Finding |
|---|---|
| `data/processed/hcc.h5ad` | Shape 73,589 × 2,608. It contains `raw` with shape 73,589 × 19,852. Its `uns["bspai_hcc_prep"]` identifies the source as `data/raw/GSE156625_HCCscanpyobj.h5ad.gz`, describes the main `X` as author-transformed and the raw slot as log-scale, and records that author observations were preserved. The `obs.n_counts` values are integer-valued float32. |
| `data/processed/hcc_logcounts.h5ad` | Shape 73,589 × 19,852. Its `uns["bspai_hcc_feat"]` says it derives from `data/processed/hcc.h5ad`, its `X` is the author raw slot on log scale, and its observations are author metadata. The feature symbols and cell order match the original raw slot. |
| `data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad` | Shape 73,589 × 33,694, sparse integer counts. Its reconstruction report identifies the official GSE156625 MatrixMarket source, verifies the source-matrix SHA-256, records 13,842 genes beyond the 19,852-gene author feature set, and reports exact shared-count reconstruction for all mapped entries. |
| `data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_reconstruction_report.json` | Records 19,852 mapped shared features, zero mismatching shared count entries, and exact per-cell totals and nonzero counts in the shared-feature cross-check. It also records that source observations were preserved unchanged. |
| `data/processed/experiments/hcc_canonical/qc_hcc_canonical.json` | Calls `n_counts` an author QC field and records that canonical QC recalculated values were kept in separate `bspai_*` fields while author values were restored. The resulting `bspai_total_counts` and `total_counts` equal the complete 33,694-gene raw totals for all 73,589 cells. |
| `data/processed/experiments/hcc_canonical/hcc_canonical_preprocessing.log` | Records canonical preprocessing settings and preservation of protected input artifacts. The canonical expression matrix is normalized, log1p-transformed, HVG-selected, scaled and PCA-transformed; it is not the raw-count source for this comparison. |

### Read-only numerical reconciliation

For each cell, I rounded `expm1` of the log-scale values in `data/processed/hcc.h5ad.raw.X` and summed its 19,852 feature columns. That result equals `obs.n_counts` for **73,589/73,589 cells**. The same exact equality holds for `data/processed/hcc_logcounts.h5ad`.

Summing the 33,694-gene integer count reconstruction instead gives a larger total in **21,435/73,589 cells (29.128%)**. The full-total-minus-`n_counts` difference ranges from 0 to 2,139 counts and sums to 38,579 counts. The full-total/`n_counts` ratio has median 1.0, 95th percentile 1.0017, 99th percentile 1.0033, and maximum 1.4034. The maximum ratio is a cell-level outlier; most cells are identical or close. Canonical `bspai_total_counts` and `total_counts` match the full 33,694-gene sums in **73,589/73,589 cells**.

### Determination and impact

- **Origin/meaning:** `n_counts` is preserved author QC metadata whose numerical value is the total count over the original 19,852-feature raw slot. This interpretation is supported by exact per-cell equality after `expm1` reconstruction and rounding.
- **Cause:** the 33,694-gene reconstruction intentionally retains an additional 13,842 genes. Counts in those genes were not added to the inherited author field. The reconstruction preserved the source observation metadata rather than silently replacing it. This is a feature-universe and metadata-provenance difference; it is not caused by log normalization or a corrupt count reconstruction.
- **Residual uncertainty:** the local metadata does not say whether the original authors intended `n_counts` as a total over this filtered/author matrix or as a complete pre-filter library total. What is verified is the field’s exact arithmetic meaning in the retained 19,852-gene source object. Use the separate full-gene totals for full-matrix normalization.
- **Impact on Task 10D.73:** raw detection and same-cell co-detection use integer counts and are unaffected. The Task 10D.73 CP10k denominator was calculated from complete full-gene raw row sums, not `obs.n_counts`; its cluster classifications therefore do not depend on the discrepancy. Future consumers who use `n_counts` to normalize the 33,694-gene matrix could understate the denominator, with a maximum per-cell ratio difference of 1.4034. No data correction is proposed or applied.

## Part B — Patient concentration and tissue composition

The local crosswalk has 58 `patient_id`/`patient_tumorsection` library or section groups. `patientno` has 14 HCC patient groups (P1–P11 and P13–P15) plus HN1, a separate healthy donor. The corrected Task 10D.73 criteria and v4 calculation exclude HN1 from HCC patient direction, recurrence and concentration denominators. HN1 remains separate in tissue composition. The three clusters below contain no HN1 cells; cluster 15 contains 3 HN1 cells, excluded from the patient-share denominator.

| Cluster | Verified distribution | Interpretation limit |
|---|---|---|
| 15 | 1,908 cells: 1,615 tumor, 290 adjacent-normal, 3 HN1. Among HCC cells, P2 contributes 1,141 (59.895%), across P2_T1 (630), P2_T2 (277), P2_T3 (230), and P2_N (4). Other contributors include P1 218 and P15 156. | Patient enrichment occurs across several P2 tumor sections, not a single section. It can reflect P2-specific biology, shared processing, or both. The lineage signal remains broad fibroblast/HSC; the data do not establish CAF identity or generality across patients. The 59.895% share is just below the operational 60% cutoff and is threshold-sensitive. |
| 18 | 3,640 cells: 3,638 tumor and 2 adjacent-normal. P15 contributes 3,622 (99.505%), across P15_T1 (703), P15_T2 (586), P15_T3 (685), and P15_T4T5 (1,648). | The pattern recurs across multiple tumor sections from one patient, not across independent patients. It may be a patient-specific tumor state or specimen/processing effect; neither can be selected from these data alone. |
| 19 | 4,792 cells, all tumor. P8 contributes 4,768 (99.499%) across P8_T1 (40), P8_T2 (440), P8_T3 (2,063), P8_T4 (2,015), and P8_T5 (210). | Same-patient, multi-section concentration; no cross-patient replication of this cluster identity. The fact that several P8 sections contribute does not create additional independent patients. |
| 20 | 952 cells: 951 tumor and 1 adjacent-normal. P9 contributes 930 (97.689%) across P9_T1 (20), P9_T2 (162), P9_T3 (705), and P9_T4 (43). | Same-patient, multi-section concentration; no cross-patient replication of this cluster identity. |

These distributions confirm that patient concentration is not caused by counting HN1 as an HCC participant. For clusters 18–20, tumor tissue dominates, so normal-versus-tumor composition alone does not explain the separation. Patient and section effects remain confounded. Cluster 15 includes both tumor and adjacent-normal cells, so tissue composition also matters. None of these findings proves that a patient-enriched cluster is a technical artifact; a patient-specific biological state is also plausible.

**Impact on prior conclusions:** the Task 10D.73 labels remain unchanged. Clusters 18–20 stay Partially supported, and cluster 15 stays Supported only at a threshold-sensitive broad fibroblast/HSC level. The distribution evidence strengthens the caveat that these clusters cannot establish a cross-patient cell population or malignant identity.

## Part C — T/NK and unresolved populations

### What the current evidence supports

The 54-gene panel in `docs/task_10d_73_hcc_marker_panel_v1.md` is versioned, uniquely mapped to GRCh38 Ensembl IDs, and present once in the reconstructed full-gene HCC matrix. It uses positive multigene panels; no marker is treated as an exclusion gene. The current local and external evidence supports broad patterns only:

- Clusters 0, 2, 5, and 9 show T-lineage-associated panels but not validated CD4-helper or CD8 cytotoxic subtypes.
- Clusters 4, 6, 8, 10, and 11 remain T/NK ambiguous. NKG7/GNLY and other cytotoxic markers overlap; clusters 8, 10, and 11 also conflict with same-study NK/NKT source labels.
- Cluster 1 has a local Treg-associated signal (FOXP3, IL2RA, CTLA4, TIGIT), but the independent reference has no separate Treg label.
- Cluster 3 has a strong local mast-associated panel (including TPSAB1, CPA3, KIT, MS4A2) but is small (131 cells) and the reference has no mast category.
- Cluster 12 supports broad B/plasma only; low MS4A1 with MZB1/IGKC leaves B versus antibody-secreting/plasma state unresolved.
- Cluster 16 has epithelial/biliary-associated markers but is 89.5% adjacent-normal-labeled; this does not establish a progenitor population.

GSE149614 has broad source labels including **pooled T/NK**, but no separately annotated T, NK, Treg, mast, or cholangiocyte/progenitor classes. Its broad annotations are transcriptome/marker based, not an orthogonal gold standard. It cannot resolve the finer local distinctions at issue. The three Task 10D.71 “Agree” calls remain broad marker-level concordance, not identity validation.

### Evidence needed for finer distinctions

- **T versus NK/NKT:** a qualified immunology review of a prespecified multigene panel that includes lineage-restricted T-cell and NK features, with a reference that actually separates T, NK and NKT. TCR sequence/repertoire or validated protein/flow evidence would materially improve lineage resolution where available.
- **Treg:** an independently annotated HCC/liver reference with a distinct Treg class and a multigene regulatory signature assessed in a T-cell context; CTLA4/TIGIT alone are not Treg-specific.
- **Mast:** a reference with a separately annotated mast population and multiple protease/receptor markers; absence of a reference class must not be treated as evidence against the local signal.
- **B versus plasma:** a B/plasma-resolved reference or orthogonal protein evidence that can adjudicate B-cell versus antibody-secreting state.
- **Biliary/epithelial/progenitor:** an appropriate liver reference with separately curated cholangiocyte/ductal/progenitor categories and tissue context; source cluster labels alone are insufficient.
- **Tumor malignancy:** pathology or orthogonal molecular evidence such as a validated malignant-cell/CNV or somatic-genotype assessment. Tumor-section origin and hepatocyte markers alone cannot establish malignancy.

These are evidence requirements for future review, not annotations or analyses performed here.

## Part D — Cross-study participant overlap

The [official GSE156625 GEO record](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE156625) exposes GSM records with MUX-style sample titles and includes several study components; the local HCC object instead carries `patientno` labels P1–P15, `patient_tumorsection` labels such as P2_T1/P2_N, and numeric library-level `patient_id` values. The project’s source crosswalk has 58 library/section groups but no crosswalk from these labels to GSE149614 participant identifiers.

The [official GSE149614 GEO record](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE149614) lists 21 samples such as HCC01T–HCC10T and a metadata field with 10 patient labels HCC01–HCC10. The original Lu et al. paper describes these as 10 HCC patients across four tissue sites ([DOI 10.1038/s41467-022-32283-3](https://doi.org/10.1038/s41467-022-32283-3)). These identifiers do not match the local P1–P15 labels, but different accession and label namespaces do **not** prove distinct participants.

**Finding: participant overlap is unknown—not confirmed and not ruled out.** No shared stable patient identifier, cross-study pseudonym, or owner-provided non-overlap statement was found in the inspected local and public records. The public processed matrices and metadata allow study-level marker comparison but do not establish participant independence. GEO identifies controlled raw data for GSE149614 under EGA accession EGAS00001004468; restricted files were not accessed. No identity-based linkage or controlled-access request was made.

To establish non-overlap, the study custodians would need to provide an authorized de-identified participant crosswalk or an explicit provenance statement covering these cohorts. If identity-resolution analysis is proposed, it would require approval and authorized access to suitable data. Until then, describe GSE149614 as a separate public study/accession used for broad marker concordance, not as confirmed independent-participant replication.

## Part E — Qualified reviewer package

### Review scope and evidence supplied

- **Dataset:** GSE156625-derived HCC; 73,589 cells, 33,694 genes in the full raw reconstruction; 58 library/section groups; 14 HCC patients plus one HN1 healthy donor.
- **Clustering:** 21 existing computational clusters from the canonical 2,000-HVG/PCA50 artifact. No cluster assignments were generated or changed in this task.
- **Classification summary:** 5 broad-lineage Supported, 8 Partially supported, 5 Ambiguous, 3 Not assessable, 0 Unsupported. The complete cluster-by-cluster metrics and rationale remain in `docs/task_10d_73_hcc_final_biological_validation_report.md`.
- **Marker provenance:** versioned 54-symbol positive marker panel with Ensembl IDs and specificity limitations in `docs/task_10d_73_hcc_marker_panel_v1.md`. The panel is lineage-level; individual source evidence is incomplete for some genes.
- **Independent comparison:** exact GSE149614 supplementary metadata and raw-count inputs were previously retrieved and hashed in the Task 10D.73 workspace; exact cell order and sample/patient/site metadata were reconciled. The comparison is raw-detection, broad-label concordance, not label transfer and not proof of non-overlapping participants.
- **Reproducibility:** corrected Task 10D.73 criteria v1.1 and the final v4 result JSON agree by criteria SHA-256 `980164b3192136b61a75f083370c7eda7ef75a4a363b3176a74b37a13f901989`. The final local reassessment used backed read-only AnnData with 1,000-cell chunks and recorded input hashes. The exact source run and full cluster metrics are linked from the Task 10D.73 report.

### Claims supported by current evidence

- The full-gene reconstructed count matrix is consistent with the source GEO integer counts for the checked mappings, and the author 19,852-gene raw slot reconstructs `obs.n_counts` exactly.
- Five clusters satisfy the Task 10D.73 operational broad-lineage marker screen; this is descriptive transcriptomic evidence.
- Clusters 15 and 18–20 are patient-enriched; HN1 is excluded from cancer-patient denominators.
- GSE149614 has broad marker patterns concordant with selected local lineages at the separate study/accession level.
- Public metadata does not resolve participant overlap between GSE156625 and GSE149614.

### Claims that must not be made

- That all 21 clusters are validated cell types, or that any fine subtype is confirmed solely by these markers.
- That a tumor-section label or hepatocyte marker proves malignant identity.
- That a patient-enriched cluster is necessarily a batch artifact—or necessarily a true patient-specific tumor state.
- That GSE149614 is confirmed non-overlapping at participant level or provides independent-participant replication.
- That RNA marker presence implies surface protein, function, therapeutic efficacy, safety, or target-pair suitability.
- That this HCC assessment changes global BSPAI biological or ML readiness.

### Questions for qualified reviewers

1. Are the five broad-lineage calls (myeloid, B/plasma, endothelial, fibroblast/HSC) defensible as descriptive marker concordance under the published evidence and disclosed threshold sensitivity?
2. Should clusters 15 and 18–20 be interpreted only as patient-associated populations until independent patients reproduce the signal? What additional evidence would distinguish biology from sample/preparation effects?
3. Is the Task 10D.73 operational threshold framework appropriate for this descriptive purpose, particularly the ≥20-cell display rule and the 60% concentration boundary?
4. What independent annotation or orthogonal evidence is needed to separate T, NK/NKT, Treg, mast, B/plasma and biliary/progenitor populations in this dataset?
5. Is it acceptable to describe GSE149614 as independent-study marker concordance while participant overlap remains unknown, or should all “independent” wording be removed pending custodian confirmation?
6. Is the author `n_counts` field sufficiently documented as a 19,852-feature raw-slot count for future use, or should application/reporting surfaces explicitly distinguish it from full-gene `bspai_total_counts`?

### Recommended reviewer expertise

- Single-cell RNA-seq methods and QC, including gene-universe and count-normalization provenance.
- HCC/liver tumor biology and liver pathology, including malignant versus nonmalignant hepatocytes and tissue context.
- Immunology expertise for T/NK/NKT/Treg and B/plasma distinctions.
- Computational biology/statistics expertise for patient grouping, sample effects, marker-panel sensitivity, and cross-cohort provenance.

## Impact, limitations, and next steps

The new `n_counts` evidence resolves the provenance question at the operational feature-set level but does not change Task 10D.73 calculations: the corrected analysis already used full reconstructed totals and raw count detection. The patient-distribution audit confirms rather than alters the existing cluster classifications. The GSE149614 participant overlap remains unknown, so external evidence must continue to be described as broad study-level concordance only.

**Next steps:** have the listed qualified reviewers assess the bounded claims and unresolved distinctions; request a documented cross-study non-overlap statement if participant-level independence is necessary; and seek a sufficiently granular, independently annotated or orthogonal reference for T/NK, Treg, mast and biliary populations. Preserve the current **PARTIAL BROAD-LINEAGE SUPPORT ONLY** decision until any stronger claim is directly supported.

## Files inspected and commands executed

Read-only project files inspected included all six Task 10D.70–10D.73 reports/panel/criteria named above; `data/processed/hcc.h5ad`; `data/processed/hcc_logcounts.h5ad`; the canonical HCC H5AD; the 33,694-gene raw reconstruction H5AD and its report; the canonical QC JSON and preprocessing log; the clustering assignments and sidecar; `data/processed/hcc_v2/sample_patient_crosswalk.csv`; `data/processed/hcc_v2/cluster_lineage_map.csv`; and `feature_engineering/hcc_v2_pipeline.py`.

Non-destructive checks performed:

- Opened AnnData files backed read-only; inspected shape, `obs`, `var`, `.raw`, `.uns`, and source metadata.
- Compared rounded `expm1` row sums from `hcc.h5ad.raw.X` and `hcc_logcounts.X` with `obs.n_counts`; both matched all 73,589 cells.
- Summed the 33,694-gene integer reconstruction by 1,000-cell chunks and compared with author and canonical count fields; verified the exact full-total matches for `bspai_total_counts` and `total_counts`.
- Joined the existing cluster CSV by cell ID to `patientno`, `patient_tumorsection`, and tissue metadata; enumerated patient/section counts for clusters 15 and 18–20; explicitly excluded HN1 from HCC-patient percentages.
- Inspected Task 10D.73 v4 JSON, criteria hash, marker panel, public GEO metadata and source publications; reviewed official GSE156625/GSE149614 accession pages.
- Used temporary read-only inspection scripts in the separate task workspace; no project source code or scientific artifact was written. No tests were run because no source code was changed. No data, labels, cluster assignments, features, databases, Docker resources, or readiness statuses were modified. No Git command was run in this task.