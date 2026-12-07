# Task 10D.79 — NSCLC Local Marker Screening Report

**Decision:** `LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED`

**Scope:** Local marker screening and cluster-level biological plausibility for the 29 existing NSCLC Leiden clusters. This is not independent biological validation, clinical validation, or evidence of malignant identity.

## Executive result

Marker-expression screening did **not** run. The Task 10D.78 full-gene reconstruction artifact was absent at the expected path. A new guarded reconstruction attempt stopped during count streaming when available RAM fell below its 1 GiB abort threshold. It processed 8,000 gene rows (90,762,401 nonzero values recorded at the last checkpoint), left an explicitly partial artifact, and wrote no final reconstruction or success marker. The partial file is preserved and is not treated as a valid AnnData dataset.

The marker panel also requires scientific/document review before screening: its header states 52 markers, while a table inventory yields 143 marker occurrences and 123 distinct tokens (including the composite token `S100A8/A9`). No subset was selected. Therefore, all 123 rows in the marker summary are marked `NOT_RUN`; they contain no expression measurements.

The existing cluster assignments and annotations were reconciled as metadata. All 208,505 cluster cells join to the source annotation table by exact cell identifier. Cluster order, sample IDs, and Leiden labels match the canonical H5AD with zero row-level mismatches. This validates metadata alignment only; it does not validate cluster biology.

All 29 clusters are classified **Not assessable** for marker-based lineage interpretation. Twelve clusters exceed the 80% dominant sample-origin threshold; their C5 expected-origin exceptions remain unadjudicated. Patient mapping covers only 22 of 58 sample IDs and is partial. The independent-reference concordance criterion C7 is unavailable because candidate reference datasets were not present as locally processed inputs.

## Inputs and provenance

| Input | Path | Result / SHA-256 |
|---|---|---|
| Raw UMI matrix | `data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz` | Present; `b44a9c6635d0b59ec66b5eb6b40b40e7292c3a75aaf8afc4f933eb0550a26372` |
| Canonical NSCLC H5AD | `data/processed/nsclc.h5ad` | Present; 208,505 × 2,000; `99fae24111be4ffa2d6ec6afad80b605186aa9523f703b212dcd276c08aafea0` |
| Expected full-gene reconstruction | `data/processed/experiments/NSCLC_raw_reconstruction/NSCLC_raw_counts_208505x29634.h5ad` | **Absent**; no verified full-gene matrix |
| Raw reconstruction partial | `data/processed/experiments/NSCLC_raw_reconstruction/.NSCLC_raw_counts_20261206T214046Z_e4564f2d.partial.h5ad` | Incomplete; 144,431,591 bytes at inspection; SHA-256 `3DCE86786D52816A2247917204B39BBDE257A09B9563527A990923140806EAA5` |
| Run status | `data/processed/experiments/NSCLC_task_10d_79/run_status_20261206T214046Z_e4564f2d.json` | `FAILED_OR_INCOMPLETE`, phase `count_streaming`; RAM guard failure; partial path recorded |
| Marker panel v1 | `docs/task_10d_78_nsclc_marker_panel_v1.md` | SHA-256 `3ff6c1665738e68ba1202c2e8f1ef1ac021ded0d1f750f1e15d0f1186d88953a` |
| Criteria v1.1 | `docs/task_10d_78_nsclc_validation_criteria_v1_1.md` | SHA-256 `c147087b1834b8e9455ce33fa028ade246ac03cee657bd5a242b5306a59973ef` |
| Cluster assignment CSV | `data/processed/experiments/clustering_v1/nsclc_clusters_v1.csv.gz` | SHA-256 `106fe83a6b57d63336f1639a143330f842ed474bc6c0b0efeaa19e5332f29b0f` |
| Clustering provenance sidecar | `data/processed/experiments/clustering_v1/nsclc_clustering_v1.json` | SHA-256 `400de8cb30bb2bd4fcc5c51219cde5d7f8bf21d2fec4c5a5ee9255c5b379007b` |
| Source annotation | `data/raw/GSE131907_Lung_Cancer_cell_annotation.txt.gz` | SHA-256 `9d017652a31a489c1f62cacc436936d48a5b07bb554fc0dbe602da7474532205` |
| Sample/patient crosswalk | `data/processed/nsclc_v2/specimen_patient_crosswalk.csv` | SHA-256 `ec4020fbc220030755b477146b88491fe9c00cce0104f86c97d223e517c74ee9` |

The canonical observation metadata contains 58 `Sample` groups and 29 Leiden clusters. The raw count source has 208,506 cell identifiers; all 208,505 canonical IDs are present. The exact raw-only ID is `GGGTCTGTCATAGCAC_NS_03`. Canonical cell order differs from raw source order, so the reconstruction used an explicit ID-to-column map; it did not assume order identity or substitute missing indices.

The cluster assignment file contains 208,505 rows. Join validation found zero mismatches for cell order, `sample_id` versus canonical `Sample`, and cluster assignment versus canonical `leiden`. The source annotation has 208,506 unique cell rows; all 208,505 canonical/cluster cells matched by exact ID. Its seven sample-origin categories are `PE`, `mBrain`, `mLN`, `nLN`, `nLung`, `tL/B`, and `tLung`.

## Reconstruction and screening status

The Task 10D.78 report asserted that the full-gene artifact had been created and verified, but the expected file was absent in this task’s filesystem inspection. Its report also stated that raw and canonical cell order were identical; current source-to-canonical ID checks showed that an explicit mapping was required. The prior report’s reconstruction-success and ordering statements are not accepted as current artifact evidence. No earlier report was overwritten.

The new reconstruction builder performs ID uniqueness and exact-set checks, checks free disk and available RAM, streams bounded gene batches into a same-directory partial output, and only finalizes after validation. The successful preflight reported a conservative sparse-output cap of 50,000,000,000 bytes and a 15,000,000,000-byte free-disk reserve. At preflight, free disk was 74,709,979,136 bytes; available RAM was 2,280,722,432 bytes before metadata access and 2,053,427,200 bytes afterward. During the run, the process stopped when available RAM fell below 1,000,000,000 bytes. The failure was safe: no final artifact was created, and no success marker was written.

The run-status checkpoint recorded 134,420,167 partial bytes; the later filesystem inspection measured 144,431,591 bytes. The partial file was not reopened as a valid AnnData object. It is retained for diagnosis and must not be used for expression analysis or treated as a successful reconstruction.

No expression-dependent calculations were performed:

- No per-marker UMI detection fractions.
- No raw-count means or normalized expression summaries.
- No expression distributions or co-detection.
- No lineage-marker combination scoring.
- No patient-level marker recurrence.
- No C1, C2, or C3 pass/fail results.
- No normalized matrix or feature output.

The planned, but **not executed**, expression summary method was per-cell library-size normalization over all 29,634 genes to a target sum of 10,000 followed by `log1p`; raw UMI counts would have been retained for detection (`count ≥1`). No normalized values are reported here.

## Marker panel and independent evidence

The panel document labels its inventory as 52 markers, but the rendered tables yielded 143 symbol occurrences and 123 distinct tokens. There are 20 repeated occurrences, and `S100A8/A9` is represented as one composite token alongside separate `S100A8` and `S100A9`. The declared count and table-derived token inventory do not reconcile. The correct marker set cannot be established without review of the panel source; selecting the first 52, deduplicating automatically, or silently expanding the panel would alter the scientific input and was not done.

C7 is unassessable. The existing independent-reference readiness report identifies candidate studies, but no independent reference artifact had been downloaded and processed for this task. Same-study author annotations are not independent confirmation.

## Resource and reproducibility details

- Python: 3.14.4
- AnnData: 0.13.4
- Scanpy: 1.11.5
- NumPy: 2.5.1
- SciPy: 1.18.1
- h5py: 3.16.0
- pandas: 3.0.5
- Run ID: `20261206T214046Z_e4564f2d`
- Run duration: approximately 9 minutes 14 seconds from recorded start to failure.
- Raw source count streaming reached 8,000 genes and 90,762,401 nonzeros at the last recorded checkpoint.
- The observed partial file is diagnostic only; no output matrix integrity validation was completed.

## Criteria application across all 29 clusters

The table records source metadata and the exact state of C1–C7. `UNASSESSABLE` means the criterion could not be evaluated; it is not a biological negative result. C5 is reported as an >80% sample-origin flag, not as a judgment that the origin is unexpected. C6 only reports tissue-context metadata and forbids inferring malignancy from origin alone. The table’s author labels come from the same study and are not independent validation.

*Patient counts are based only on the partial 22/58 sample crosswalk and must not be interpreted as complete independent patient counts.*

| Cluster | Cells | Dominant same-study annotation (fraction) | Dominant sample origin (fraction) | Sample IDs (crosswalked / total) | Mapped patients* | C1 | C2 | C3 | C4 | C5 | C6 | C7 | Classification |
|---:|---:|---|---|---:|---:|---|---|---|---|---|---|---|---|
| 0 | 38577 | T/NK cells (71.9%) | nLN (39%) | 22 / 57 | 12 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | NO_GT80_PERCENT_ORIGIN_FLAG | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 1 | 23162 | B lymphocytes (99.5%) | nLN (40.6%) | 22 / 56 | 12 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | NO_GT80_PERCENT_ORIGIN_FLAG | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 2 | 19126 | T/NK cells (70.4%) | tLung (31.8%) | 22 / 58 | 12 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | NO_GT80_PERCENT_ORIGIN_FLAG | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 3 | 17048 | Myeloid cells (99.7%) | tLung (28.9%) | 22 / 58 | 12 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | NO_GT80_PERCENT_ORIGIN_FLAG | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 4 | 14755 | T/NK cells (62.8%) | nLung (66.8%) | 22 / 58 | 12 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | NO_GT80_PERCENT_ORIGIN_FLAG | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 5 | 13733 | Myeloid cells (99.8%) | nLung (86.1%) | 22 / 35 | 12 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | FLAG_GT80_PERCENT_ORIGIN; EXPECTED_ORIGIN_EXCEPTION_NOT_ADJUDICATED | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 6 | 10216 | Myeloid cells (99.1%) | nLung (36.5%) | 22 / 58 | 12 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | NO_GT80_PERCENT_ORIGIN_FLAG | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 7 | 7142 | T/NK cells (64.4%) | nLN (62%) | 21 / 53 | 12 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | NO_GT80_PERCENT_ORIGIN_FLAG | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 8 | 6577 | Epithelial cells (99.3%) | tLung (39.5%) | 11 / 35 | 9 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | NO_GT80_PERCENT_ORIGIN_FLAG | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 9 | 6402 | T/NK cells (87%) | tLung (38.1%) | 22 / 56 | 12 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | NO_GT80_PERCENT_ORIGIN_FLAG | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 10 | 5393 | Epithelial cells (99.8%) | nLung (55.6%) | 22 / 29 | 12 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | NO_GT80_PERCENT_ORIGIN_FLAG | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 11 | 5193 | Epithelial cells (98%) | mBrain (99.9%) | 1 / 6 | 1 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | FLAG_GT80_PERCENT_ORIGIN; EXPECTED_ORIGIN_EXCEPTION_NOT_ADJUDICATED | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 12 | 4623 | Epithelial cells (100%) | tL/B (99.9%) | 1 / 7 | 1 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | FLAG_GT80_PERCENT_ORIGIN; EXPECTED_ORIGIN_EXCEPTION_NOT_ADJUDICATED | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 13 | 4133 | Fibroblasts (91.5%) | tLung (41.7%) | 22 / 56 | 12 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | NO_GT80_PERCENT_ORIGIN_FLAG | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 14 | 3826 | B lymphocytes (96.1%) | tLung (39.9%) | 22 / 58 | 12 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | NO_GT80_PERCENT_ORIGIN_FLAG | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 15 | 3652 | T/NK cells (73.1%) | PE (87.8%) | 20 / 45 | 12 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | FLAG_GT80_PERCENT_ORIGIN; EXPECTED_ORIGIN_EXCEPTION_NOT_ADJUDICATED | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 16 | 3614 | MAST cells (93.7%) | tLung (50.8%) | 22 / 52 | 12 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | NO_GT80_PERCENT_ORIGIN_FLAG | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 17 | 2832 | Epithelial cells (99.5%) | mBrain (99.9%) | 0 / 6 | 0 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | FLAG_GT80_PERCENT_ORIGIN; EXPECTED_ORIGIN_EXCEPTION_NOT_ADJUDICATED | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 18 | 2718 | Epithelial cells (100%) | mBrain (99.9%) | 1 / 3 | 1 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | FLAG_GT80_PERCENT_ORIGIN; EXPECTED_ORIGIN_EXCEPTION_NOT_ADJUDICATED | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 19 | 2433 | Epithelial cells (99.9%) | tLung (99.7%) | 7 / 9 | 6 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | FLAG_GT80_PERCENT_ORIGIN; EXPECTED_ORIGIN_EXCEPTION_NOT_ADJUDICATED | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 20 | 2265 | Endothelial cells (92.6%) | nLung (58.9%) | 22 / 49 | 12 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | NO_GT80_PERCENT_ORIGIN_FLAG | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 21 | 2206 | Epithelial cells (50.5%) | mBrain (100%) | 0 / 1 | 0 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | FLAG_GT80_PERCENT_ORIGIN; EXPECTED_ORIGIN_EXCEPTION_NOT_ADJUDICATED | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 22 | 1962 | T/NK cells (37.8%) | mLN (41.2%) | 21 / 56 | 12 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | NO_GT80_PERCENT_ORIGIN_FLAG | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 23 | 1686 | Epithelial cells (93.4%) | tL/B (80.7%) | 9 / 30 | 8 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | FLAG_GT80_PERCENT_ORIGIN; EXPECTED_ORIGIN_EXCEPTION_NOT_ADJUDICATED | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 24 | 1368 | Epithelial cells (99.3%) | mBrain (99.8%) | 2 / 3 | 2 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | FLAG_GT80_PERCENT_ORIGIN; EXPECTED_ORIGIN_EXCEPTION_NOT_ADJUDICATED | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 25 | 1290 | Epithelial cells (99.8%) | mLN (100%) | 0 / 1 | 0 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | FLAG_GT80_PERCENT_ORIGIN; EXPECTED_ORIGIN_EXCEPTION_NOT_ADJUDICATED | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 26 | 960 | Epithelial cells (97.8%) | nLung (71.2%) | 19 / 29 | 12 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | NO_GT80_PERCENT_ORIGIN_FLAG | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 27 | 890 | Unavailable (60.3%) | PE (33.1%) | 22 / 49 | 12 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | NO_GT80_PERCENT_ORIGIN_FLAG | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |
| 28 | 723 | Unavailable (99.3%) | mBrain (100%) | 0 / 8 | 0 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE | FLAG_GT80_PERCENT_ORIGIN; EXPECTED_ORIGIN_EXCEPTION_NOT_ADJUDICATED | DESCRIPTIVE ONLY | UNASSESSABLE | Not assessable |

## Criterion decisions

- **C1 — Per-gene detection:** Unassessable; no usable full-gene raw-count matrix.
- **C2 — Panel prevalence:** Unassessable; panel inventory conflict remains unresolved, and no count summaries exist.
- **C3 — Same-cell co-detection:** Unassessable; no marker-level cell detection was calculated.
- **C4 — Patient recurrence:** Unassessable for the full cohort; only 22/58 sample IDs map to 12 patient labels. Cluster-level mapped counts are incomplete and cannot establish recurrence across the cohort.
- **C5 — Sample-origin concentration:** 12 clusters are over 80% from one `Sample_Origin`. The criteria specify expected-origin exceptions, but whether those exceptions apply depends on biological interpretation not established by this marker screen. Flags are retained without calling them technical artifacts or biological identities.
- **C6 — Tissue context:** Pass for descriptive reporting only. All seven categories and cluster-level proportions are in `docs/task_10d_79_nsclc_sample_origin_assessment.csv`. This does not establish malignant identity.
- **C7 — Independent reference concordance:** Unassessable; no candidate reference was downloaded/processed in this task.
- **C8 — Final rule:** Not scorable because the required marker criteria cannot be evaluated. The 29 “Not assessable” labels are an honest statement of missing evidence, not a claim that the clusters lack biological identity.

## Cluster-level summary

The complete 29-row table above reports cell counts, same-study annotation summaries, sample-origin composition, partial sample-to-patient crosswalk coverage, C1–C8 assessment states, and classification. Full origin-category cell counts for each cluster are in `docs/task_10d_79_nsclc_sample_origin_assessment.csv`. Dominant author annotation and its fraction are descriptive annotations from the source study only; no annotation was transferred or upgraded. Mapped patient counts are drawn from the incomplete crosswalk and are not complete independent patient counts.

## Deliverables created

- `docs/task_10d_79_nsclc_local_marker_screening_report.md`
- `docs/task_10d_79_nsclc_cluster_classifications.csv` — 29 rows; all marker-based classifications `Not assessable`.
- `docs/task_10d_79_nsclc_marker_screening_summary.csv` — 123 listed tokens, each `NOT_RUN`; no expression statistics.
- `docs/task_10d_79_nsclc_sample_origin_assessment.csv` — 203 cluster-by-origin rows (29 clusters × 7 categories).
- `data/processed/experiments/NSCLC_task_10d_79/build_nsclc_raw_reconstruction.py`
- `data/processed/experiments/NSCLC_task_10d_79/export_nsclc_cluster_metadata.py`
- `data/processed/experiments/NSCLC_task_10d_79/metadata_assessment_12cc2e39.json`
- `data/processed/experiments/NSCLC_task_10d_79/preflight_20261206T214009Z_e5a24ad6.json`
- `data/processed/experiments/NSCLC_task_10d_79/run_status_20261206T214046Z_e4564f2d.json`
- `data/processed/experiments/NSCLC_raw_reconstruction/.NSCLC_raw_counts_20261206T214046Z_e4564f2d.partial.h5ad` — preserved incomplete diagnostic output; not valid input for analysis.

## Commands and validation results

- Read-only backed AnnData inspection of `data/processed/nsclc.h5ad`: passed for shape, observation fields, sample count, and cluster labels.
- Raw matrix header and exact cell-ID checks: passed; 208,505/208,505 canonical cells found; one raw-only ID identified. Exact identifier mapping was used.
- Cluster assignment reconciliation against canonical AnnData: passed; 208,505 rows, 0 order, sample, or Leiden-label mismatches.
- Source annotation join: passed for all 208,505 assignment cells by exact identifier; one extra source annotation/raw cell is outside the canonical subset.
- Reconstruction script static AST syntax check: passed.
- Metadata exporter: after fixing a missing `ctypes` import and panel-table parsing, ran successfully; generated metadata-only CSV/JSON outputs. No expression calculation.
- Reconstruction preflight: first attempt aborted below RAM floor; second passed with `PREFLIGHT_PASSED_WITH_MARKER_PANEL_REVIEW_REQUIRED` and explicitly noted the 52 versus 123-token panel discrepancy.
- Full-gene reconstruction: failed safely with `MemoryError` when available RAM fell below 1 GiB during streamed count construction after 8,000 genes. No final matrix or completion marker was produced. The partial output and failed status were preserved.
- Marker screening: **not run**. No gene detection, normalization, expression, co-detection, marker classification, or biological scoring commands were executed.
- Automated unit tests: none were run; this task added analysis scripts/outputs and did not modify application code.
- Changes validation (`git diff --check`): not run for this scientific output task.

## Limitations and next steps

1. Resolve and formally approve the 52-marker versus 143-occurrence/123-token panel inventory before any screening. Do not select an arbitrary subset.
2. Any future full-gene reconstruction attempt requires a controlled environment with sufficient guaranteed RAM or an alternative bounded external-memory strategy. Do not resume from the partial as if it were a verified artifact; first design and validate resumability or restart with a new versioned run while preserving this partial.
3. Before screening, reproduce the completed artifact and independently verify its shape, order, integer counts, values, hashes, and preservation of canonical `obs`/Leiden labels.
4. Obtain and process an appropriate independent NSCLC reference for C7, following access and provenance requirements.
5. Resolve complete sample-to-patient provenance or retain C4 as limited/unassessable; 22/58 mapped samples cannot represent all cohort patients.
6. Review the C5 exceptions cluster by cluster after marker evidence is valid. Do not treat concentration as artifact or malignancy.

**Final decision:** `LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED`. This is not final biological validation and does not authorize target ranking, clinical inference, or supervised model training.

