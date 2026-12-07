# Task 10D.86 — HCC Final Biological Validation and Human Review

**Final decision: PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING**

**Evidence cutoff:** 2026-12-07

## 1. Executive summary

The existing HCC evidence supports broad transcriptomic marker concordance for selected clusters under the documented Task 10D.73 operational criteria. It does not validate the complete 21-cluster partition as a reproducible cell-type taxonomy. The final corrected classifications remain 5 Supported at broad-lineage level, 8 Partially supported, 5 Ambiguous, 3 Not assessable, and 0 Unsupported.

The current checkout contains the canonical HCC AnnData, raw-count reconstruction, cluster assignment file, sidecar, marker panel, criteria, and sample/patient crosswalk. This audit rehashed the local artifacts and directly confirmed that all 73,589 cluster rows align in order and sample identity with the canonical observations. The healthy donor HN1 is present in the dataset but is excluded from HCC-patient denominators. Patient concentration in clusters 18–20 and T/NK ambiguity remain material limitations.

Task 10D.73 reports broad marker concordance with independent-study/accession GSE149614. Its raw supplementary files, analysis script, and v4 result JSON are not present at their documented project-local paths in this checkout. The reported comparison is therefore retained as a prior documented result, not claimed as independently recomputed in this audit. Participant overlap between GSE156625 and GSE149614 remains unknown.

No qualified human reviewer response was found. The status remains **HUMAN SCIENTIFIC REVIEW PENDING**. Completing this report does not complete biological validation or human review.

## 2. Final biological validation decision

**PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING.**

This is the Task 10D.76 decision and remains consistent with the corrected Task 10D.73 evidence. “Supported” means broad-lineage marker concordance under operational criteria; it does not mean exact cell identity, histopathological validation, functional validation, clinical validity, or independent confirmation of every cluster.

## 3. Human scientific review status

The Task 10D.75 review package explicitly states no qualified human review had been received. Task 10D.76 repeats that no reviewer name, qualifications, review date, comments, recommendations, or agreement statements were present. A repository search in this audit found no subsequent HCC reviewer response meeting the requested criteria.

**HUMAN SCIENTIFIC REVIEW PENDING**

No AI-generated analysis is represented as a human expert review. No reviewer, affiliation, credentials, signature, approval, or response date has been invented.

## 4. Scope and methodology

This is a read-only reassessment of Tasks 10D.70–10D.76 and current HCC artifacts. It inspected the canonical HCC H5AD in backed read-only mode, read cluster and crosswalk CSVs, examined the clustering sidecar and reconstruction provenance, recomputed SHA-256 for present local artifacts, and checked repository review records. It did not rerun clustering, marker screening, or the GSE149614 comparison, and did not modify scientific data or previous reports.

A distinction is maintained between computations reproduced directly in this audit, facts documented by prior reports, and reference analyses not reproducible from currently present inputs.

## 5. HCC dataset provenance

The dataset is GSE156625. The canonical analysis input is data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad, with 73,589 cells and 2,000 HVGs. Its current SHA-256 is 8bdc4a67af1fa6eb9875fc33c82345bfbd472fab2d941a0aff1196ea4215e56a, matching Task 10D.73 and the cluster sidecar.

The canonical observation metadata includes patient_id, patient_tumorsection, patientno, and NormalvsTumor. Direct metadata inspection found 58 patient_tumorsection/library groups, 58 patient_id labels, and 15 patientno labels. The 15 patientno labels comprise 14 HCC patients (P1–P11, P13–P15) plus HN1, a separate healthy donor. patient_id is library-level metadata and is not the same identifier field as patient_tumorsection.

The original GSE156625 MatrixMarket count matrix, gene list, and barcode list remain available in the task-recorded temporary source directory. Their current SHA-256 values match the hashes embedded in the raw-count reconstruction metadata. The reconstruction artifact is 73,589 × 33,694, sparse CSR, int32, with unique observation and variable identifiers. Its stored metadata describes raw integer UMI counts and records the source accession and input hashes. The reconstruction report documents exact barcode/order matching and exact count agreement on the 19,852 genes shared with the legacy raw artifact; those matrix-wide comparisons were not rerun here.

The canonical 2,000-HVG representation was normalized to a target sum of 10,000, log1p-transformed, scaled, and projected to PCA according to the Task 10D.73 report and preprocessing metadata. It is not the raw-count source used for marker detection. The full-gene reconstructed artifact is the documented local marker-count input.

## 6. Computational clustering evidence

The HCC clustering sidecar records a 73,589-cell input, 50-PC representation, 15 neighbors, Euclidean metric, PyNNDescent transformer, Leiden resolution 0.5, random state 0, and 21 output clusters. It reports computational validation status, valid input/output hashes, and all cells labeled.

Reported metrics include determinism ARI 1.000, seed-stability ARI 0.741, silhouette −0.001, modularity 0.869, neighbor-label agreement 0.938, and cluster/sample AMI 0.337. These are computational diagnostics only. Near-zero/negative silhouette does not establish clean separation, and neither reproducibility nor graph agreement establishes biological identity. The sidecar explicitly says the labels are not independently biologically validated.

The canonical H5AD does not contain the final Leiden labels in obs; the stored clustering output is the separate 73,589-row cluster CSV. Direct read-only alignment checks found unique observation and cluster cell IDs, identical ID sets and order, 21 clusters, and exact sample_id-to-patient_tumorsection agreement for all 73,589 rows. The current cluster CSV hash matches its sidecar and prior report.

The separate data/processed/hcc_v2/cluster_lineage_map.csv has 29 legacy source-cluster IDs (0–28), whereas the current BSPAI clustering has 21 IDs (0–20). Its labels are same-study source annotation context, not a direct numeric map to the BSPAI cluster IDs; no numeric-ID join was made in this audit.

## 7. Local biological marker evidence

Task 10D.73 versioned a panel of 54 symbols across broad lineage panels and used the full-gene reconstructed raw counts for detection/co-detection summaries. It reports raw detection fractions, multi-marker co-detection, patient recurrence, and descriptive CP10k/log1p summaries. The per-cluster results are retained below as documented in the corrected Task 10D.73 v4 report; they were not recomputed here.

The criteria are operational screening thresholds, not biologically validated cutoffs. Cluster 15 is threshold-sensitive: its largest HCC-patient share is 59.9%, just below the 60% concentration threshold. The panel and criteria files are present; their current hashes are listed in the artifact inventory.

The previous obs.n_counts discrepancy was addressed in Task 10D.74: author n_counts corresponds to a 19,852-gene feature set, while the reconstruction totals use all 33,694 genes. Task 10D.73 used full-gene row sums for normalized summaries and reconstructed counts for detection. This audit did not rerun those calculations or independently investigate that discrepancy further.

## 8. Independent GSE149614 comparison

Task 10D.71 and the corrected Task 10D.73 report describe GSE149614 as a separate HCC single-cell study by Lu et al. (DOI 10.1038/s41467-022-32283-3), with 71,915 cells, 10 patients, 21 samples, and tumor, non-tumor liver, PVTT, and metastatic lymph-node sites. The report describes a broad six-label reference including pooled T/NK, hepatocyte, myeloid, B, endothelial, and fibroblast groups.

Task 10D.71 records comparison outcomes of 3 Agree, 15 Partially agree, 3 Cannot assess, and 0 Disagree. These refer to broad marker-level correspondence, not one-to-one cluster identity, cell-label transfer, clinical validation, or proof of independent participants. The categories differ from the Task 10D.73 local cluster classifications and must not be combined with their 5/8/5/3/0 totals.

Task 10D.73 records hashes for the retrieved GEO metadata and count files and a corrected v4 output. Those files and the referenced analysis script/result JSON under reference_inputs/task_10d_73_gse149614_v1 are absent from the current checkout. The report's recorded hashes and outputs were not independently recomputed here. The comparison is retained as previously reported study-level evidence, with this reproducibility limitation disclosed.

## 9. Independent-comparison limitations

- The GSE149614 annotation pools T and NK and cannot resolve T, NK, NKT, or Treg distinctions.
- The reference lacks separate mast-cell and cholangiocyte/progenitor labels, so absence of a comparator is not evidence against those populations.
- Tissue composition and platforms differ. The prior report describes broad marker comparisons rather than label transfer or harmonized cluster mapping.
- Similar accessions or nonmatching patient-label namespaces do not prove participant non-overlap. Task 10D.74 and Task 10D.76 state that overlap between GSE156625 and GSE149614 is unknown.
- The current checkout lacks the reference files and v4 machine-readable result, limiting direct reproduction in this audit.
- The comparator is transcriptomic/marker-based, not orthogonal protein, histology, or functional validation.

## 10. All 21 cluster classifications

The following table is copied from the corrected Task 10D.73 final v4 report. It preserves the exact broad candidate, marker summary, patient/tissue caveat, external comparison, and classification. These are bounded descriptive categories under the declared criteria, not definitive cell identities.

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

Totals: **5 Supported at broad-lineage level; 8 Partially supported; 5 Ambiguous; 3 Not assessable; 0 Unsupported.** Supported cluster IDs are 7, 12, 13, 14, and 15. The cluster-level evidence does not validate all 21 clusters as a cell-type taxonomy.

## 11. Patient concentration assessment

Patient concentration is distinct from cell count, specimen count, or sample-origin composition. The corrected Task 10D.73 report excludes HN1 from HCC-patient denominators.

- Cluster 15: P2 contributes 59.9%, immediately below the prespecified 60% flag; the classification is threshold-sensitive.
- Cluster 17: P7 contributes 67.5%, limiting cross-patient reproducibility.
- Cluster 18: P15 contributes 99.5%.
- Cluster 19: P8 contributes 99.5%.
- Cluster 20: P9 contributes 97.7%.

These concentrations are observed patient contributions, not proof of technical artifact. They constrain claims that a cluster is reproducibly represented across independent HCC patients. Patient groups and library/specimen groups must not be treated as interchangeable.

## 12. Healthy donor HN1 handling

Direct observation metadata inspection found 388 cells with patientno HN1. NormalvsTumor contains 57,254 T and 16,335 N-labeled cells; after excluding the 388 HN1 cells, adjacent-normal cells total 15,947. Thus the documented tissue counts are 57,254 tumor, 15,947 adjacent-normal, and 388 healthy-donor HN1 cells. HN1 is a separate healthy donor and was correctly excluded from HCC patient recurrence and concentration denominators in the corrected v4 analysis, while retained as a distinct tissue-composition category.

## 13. T/NK and finer-lineage limitations

Clusters 4, 6, 8, 10, and 11 remain Ambiguous because local/source signals overlap or conflict and the GSE149614 T/NK label is pooled. The available evidence cannot resolve T versus NK/NKT or finer T-cell states for these clusters. Cluster 1 has Treg-associated evidence but no reference Treg class; cluster 3 has mast-associated evidence but no external mast comparator; cluster 16 has epithelial/biliary signal without a matching reference progenitor class and is predominantly adjacent-normal-labeled. B versus plasma remains unresolved for cluster 12; fibroblast versus HSC/CAF identity remains unresolved for cluster 15.

## 14. Evidence strengths

- The current canonical, raw-count reconstruction, clustering CSV, sidecar, crosswalk, and lineage map are present and have stable current hashes.
- Canonical H5AD and cluster assignment cell IDs align exactly in set and order; sample IDs agree for all 73,589 cells.
- The raw-count reconstruction is sparse integer data with unique cell/gene IDs and a provenance sidecar; its current hash matches the Task 10D.73 report.
- The corrected Task 10D.73 report provides explicit criteria, HN1 handling, cluster-level evidence, and limitations.
- The final status distinguishes broad-lineage marker concordance from identity and clinical validation.

## 15. Evidence gaps

- No genuine qualified human review response is present.
- GSE149614 reference inputs, comparison script, and final result JSON referenced by Task 10D.73 are absent from this checkout; their prior reported results could not be recomputed in this audit.
- Participant overlap between GSE156625 and GSE149614 remains unknown.
- T/NK and multiple fine-lineage distinctions remain unresolved.
- Patient concentration constrains clusters 17–20 and makes cluster 15 threshold-sensitive.
- Marker criteria are operational; their thresholds do not constitute externally validated biological cutoffs.
- Broad lineage evidence does not establish malignancy, protein expression, function, or cell identity at exact subtype resolution.

## 16. Claims supported by the evidence

- The current canonical HCC artifact contains 73,589 cells and 2,000 HVGs; the separate raw-count reconstruction contains 73,589 cells and 33,694 genes.
- The current clustering assignment contains 21 clusters and aligns exactly to canonical cell order and sample identifiers.
- The corrected Task 10D.73 operational screen reports broad-lineage support for clusters 7, 12, 13, 14, and 15; partial support for eight; ambiguity for five; and three not assessable.
- The cluster-level evidence includes broad marker patterns and the documented limitations shown in the table.
- HN1 is a healthy donor, not an HCC patient, and is excluded from HCC-patient denominators in the corrected analysis.
- The GSE149614 comparison is reported as broad study-level marker concordance; participant overlap remains unknown.
- Qualified human review remains pending.

## 17. Claims not supported by the evidence

Do not claim that:

- The entire 21-cluster partition is a validated cell-type taxonomy.
- “Supported” means exact cell identity, pathology confirmation, or independent validation of the cluster partition.
- The 3 Agree calls from Task 10D.71 establish cluster-level identity or participant-level replication.
- GSE149614 participants are confirmed non-overlapping with GSE156625.
- T/NK distinctions are resolved.
- Patient-concentrated clusters are necessarily technical artifacts or necessarily tumor-specific biological states.
- Tumor-section context or RNA markers alone prove malignant identity.
- RNA expression establishes protein expression, functional state, or clinical efficacy.
- A human expert review has been completed or approval has been obtained.

## 18. Human reviewer assessment or pending status

The existing Task 10D.75 package requires independent expertise in single-cell transcriptomics, HCC/liver tumor biology, immunology, computational biology, and interpretation of patient/sample effects. It contains a review request and structured response template, not a completed response. The repository search and Task 10D.75/76 records provide no reviewer identity, qualifications, date, comments, recommendations, or verifiable approval.

**HUMAN SCIENTIFIC REVIEW PENDING.** A real reviewer response should be added only with permission and a verifiable record. Reviewer agreement would inform interpretation but would not by itself prove biological validity.

## 19. Future validation requirements

1. Obtain and document actual qualified human review, including reviewer expertise, independence/conflicts, materials reviewed, date, evidence-based comments, and recommendations.
2. Restore or archive the exact GSE149614 inputs, versioned crosswalk, code, and v4 output needed to reproduce the reported external comparison; rehash before use.
3. Resolve or retain the unknown GSE156625/GSE149614 participant overlap, without assuming non-overlap from different accessions.
4. Seek reference data capable of distinguishing T/NK and the missing mast/biliary/progenitor categories, with annotation provenance and cohort compatibility assessed.
5. Address patient-specific cluster concentration with additional cohorts or samples before broad reproducibility claims.
6. Use orthogonal evidence where the claim requires protein, histology, malignant status, or functional identity.
7. Preserve all current thresholds and version any future scientifically justified changes; do not retroactively tune them to obtain preferred classifications.

## 20. Final scientific conclusion

The corrected evidence supports **partial broad-lineage transcriptomic marker concordance only** for selected HCC clusters. Five clusters are Supported under the documented operational criteria, eight Partially supported, five Ambiguous, three Not assessable, and none Unsupported. T/NK ambiguity, patient concentration, unknown cross-study participant overlap, missing reference files in the current checkout, and absent human review prevent stronger claims.

The final status remains **PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING**. Full HCC biological validation has not been established, and this result does not imply project-wide biological validation or clinical validity.

## 21. Reproducibility and artifact inventory

| Artifact | Current status and SHA-256 |
|---|---|
| Canonical HCC H5AD, data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad | Present; 73,589 × 2,000; 8bdc4a67af1fa6eb9875fc33c82345bfbd472fab2d941a0aff1196ea4215e56a (recomputed; matches prior record) |
| HCC cluster assignment, data/processed/experiments/clustering_v1/hcc_clusters_v1.csv.gz | Present; 73,589 rows, 21 clusters; 6d1bc2e3d88b96d901d28db6c035a24765c076fe42c5842774ed4246b650f646 (recomputed; matches prior record) |
| HCC clustering sidecar, data/processed/experiments/clustering_v1/hcc_clustering_v1.json | Present; 2dad645d706eda29357a22316274b0212d96c60709c884bb7536d5c6c45c45e4 (recomputed) |
| Full-gene raw reconstruction, data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad | Present; 73,589 × 33,694 CSR int32; f3c34033738ff94b967323dfa41d00a3cf63d076c6a81265a65902dcbfc38e50 (recomputed; matches prior record) |
| Reconstruction provenance, data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_reconstruction_report.json | Present; b26d9a18826553b5ce9b86a8ba778ff3641839ba87f69f5ecdf83a094954c018 (recomputed) |
| Source HCC MatrixMarket, genes, barcodes in AppData/Local/Temp/opencode/gse156625_audit | Present; hashes recomputed and match the values recorded in the reconstruction metadata: matrix a7ee36ff1bc4053bfa4e2289f149b8d44d6be77558acf9d238d2b8de17de4ea7; genes 71de95da6c780ed3fdc851c2aa5885921101d7927e8f981ed73300afbc9455ba; barcodes 7e747ffc57b63ddb9dbf59e05ad398a83950d97282e8ccac894843493f34a241 |
| Marker panel, docs/task_10d_73_hcc_marker_panel_v1.md | Present; 5c5400444f373915b9aebe31b45b7e88736a54eee22a67f8804d7f8bf2bf2ede (recomputed) |
| Criteria, docs/task_10d_73_hcc_validation_criteria.md | Present; 980164b3192136b61a75f083370c7eda7ef75a4a363b3176a74b37a13f901989 (recomputed; matches v4-bound criteria hash) |
| Same-study lineage map, data/processed/hcc_v2/cluster_lineage_map.csv | Present; a91b762c273d33b627669a43d52423f705fa829aa58f9da64429fd87c9040eab (recomputed); 29 legacy source IDs, not a direct mapping to 21 BSPAI clusters |
| Sample/patient crosswalk, data/processed/hcc_v2/sample_patient_crosswalk.csv | Present; c59bb60e4a30d97feef9dcc11cbb98cea2deb96ec310e7e93a6a71980d444227 (recomputed); 58 library/specimen rows |
| Corrected Task 10D.73 report, docs/task_10d_73_hcc_final_biological_validation_report.md | Present; contains the complete 21-cluster table and documented reference results |
| GSE149614 supplementary metadata/counts, versioned crosswalk, mapping JSON, script, and v4 result | Task 10D.73 records hashes/results, but the files under reference_inputs/task_10d_73_gse149614_v1 are absent from this checkout; not rehashed or recomputed in this audit |
| Human review package and final prior decision | docs/task_10d_75_hcc_qualified_human_scientific_review.md and docs/task_10d_76_hcc_final_biological_validation_decision.md; both state review pending |

## 22. Audit trail

- Task 10D.70: initial broad-lineage assessment, later superseded by explicit corrected criteria and classifications.
- Task 10D.71: separate GSE149614 study-level comparison; totals 3 Agree, 15 Partially agree, 3 Cannot assess, 0 Disagree; no proof of participant non-overlap.
- Task 10D.72: evidence audit documented reproducibility and reference-file limitations.
- Task 10D.73: corrected v4 HN1-excluded analysis and final 5/8/5/3/0 classifications; broad-lineage support only.
- Task 10D.74: investigated count provenance, patient concentration, T/NK ambiguity, and unknown participant overlap; readiness remained conditional.
- Task 10D.75: prepared human-review package; no review received.
- Task 10D.76: final status PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING.
- Task 10D.86: rehashed local HCC artifacts; verified canonical/cluster cell and sample alignment; checked HN1/patient/tissue counts; confirmed reference files are not in this checkout; retained prior decision. No previous report or biological artifact was modified.

**Scope confirmation:** PDAC biological validation was outside this task and was not started. NSCLC and HNSCC validation statuses were not changed. No datasets, cluster labels, database contents, feature stores, Docker resources, model artifacts, or unrelated work were modified. No commit or push was made.
