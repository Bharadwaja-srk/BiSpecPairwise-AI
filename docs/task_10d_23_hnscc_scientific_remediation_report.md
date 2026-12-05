# Task 10D.23 — HNSCC Scientific Data Remediation Report

**Review date:** 2026-12-05
**Dataset:** HNSCC — GEO GSE164690
**Decision:** **BLOCKED for feature readiness.** GEO and the original study resolve sample/case/fraction identities, but the current feature build did not exclude PBL, uses unvalidated Leiden IDs as populations, computes expression features from raw UMI counts despite the log-normalized schema, and has no normal head-and-neck reference for `safety_score`. No versioned feature store was created.

## Executive decision

The 51 source libraries map to 18 HN case labels: 18 PBL, 18 tumor-derived CD45+, and 15 tumor-derived CD45− libraries. HN02–HN04 lack CD45−. GEO identifies matched PBL and tumor specimens; the primary study describes sorted CD45+ immune and CD45− epithelial/stromal fractions from freshly resected tumors. These are experimental fractions, not cell-type labels.

The repository's `sample` values retain GSM and HN case labels, allowing a source-backed GSM→case→fraction crosswalk. The local 27 Leiden clusters remain integer cluster assignments without a validated mapping to biological cell populations. The nine legacy feature rows use those clusters and have no per-row sample-fraction filter. Their matrix, `hnscc_leiden.h5ad`, is on raw UMI-count scale; the separate normalized checkpoint has only 2,000 HVGs and is scaled for PCA, so it is not a full-gene replacement matrix. All nine legacy rows have unavailable `safety_score`. The study contains peripheral blood, not normal head-and-neck tissue; PBL cannot serve as the normal reference.

No scientifically complete feature store can be made from the current local evidence without resolving population annotation and the required safety reference/schema. No code or test files changed. **HNSCC remains BLOCKED; it is not training-ready.**

## Evidence reviewed

### Project reports and local artifacts

- Read the four-dataset gate `docs/task_10d_14_four_dataset_training_readiness_gate.md` and Tasks 10D.15–10D.22 (`docs/task_10d_15_ml_pipeline_implementation_progress.md` through `docs/task_10d_22_pdac_scientific_remediation_report.md`). The preceding HNSCC decision was BLOCKED; these reports do not supply a new HNSCC cell mapping or normal-tissue source.
- Dataset and feature references: `docs/dataset_inventory.md`, `docs/feature_manifest.md`, `data/processed/qc_hnscc.json`, `data/processed/qc_hnscc_leiden.json`, and `data/processed/log_hnscc.txt`.
- Original data: `data/raw/GSE164690_RAW.tar` (753,121,280 bytes; 153 files, comprising 51 barcode/feature/matrix triplets).
- Matrices: `data/processed/hnscc_raw.h5ad` (1,558,650,256 bytes; 151,680 × 33,545); `data/processed/hnscc_leiden.h5ad` (1,539,554,794 bytes; 143,441 × 33,545); `data/processed/hnscc.h5ad` (2,389,799,522 bytes; 143,441 × 2,000).
- Cluster join and feature store: `data/processed/hnscc_leiden_map.csv`, `data/processed/qc_hnscc_leiden.json`, `data/precomputed_features_hnscc.json`.
- Implementation: `feature_engineering/build_feature_store.py`, `feature_engineering/preprocessing/pipeline.py`, `feature_engineering/feature_schema.py`, `feature_engineering/provenance.py`, and `feature_engineering/biological_features/safety.py`.

### Primary public sources

- [NCBI GEO GSE164690](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE164690) lists 51 GSM samples and describes 6 HPV-positive and 12 HPV-negative treatment-naïve HNSCC cases with matched peripheral blood. The GSM names specify PBL, CD45+, or CD45−.
- [Kürten et al., Nature Communications (2021), DOI 10.1038/s41467-021-27619-4](https://www.nature.com/articles/s41467-021-27619-4) describes sorted CD45+ immune and CD45− epithelial/stromal fractions from tumor specimens and reports CD45− tumor transcriptomes for 15 patients. Its published cell annotations do not themselves map this repository's separately generated 27 Leiden IDs to biological types.
- [GEO sample GSM5017031](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM5017031) is an example of the GSM-level source record.

## Source-data audit

| Area | Evidence and finding | Status |
|---|---|---|
| Accession/source | GSE164690; 10x triplets in `GSE164690_RAW.tar`; 153 archive members. | RESOLVED |
| Sample/case identity | Local `obs["sample"]` carries GSM and HN case labels (e.g. `GSM5017021_HN01`). Archive names and GEO titles restore fraction. There are 18 HN case labels and 51 unique sample labels. | RESOLVED for source case/fraction crosswalk; no additional clinical patient IDs locally |
| Fraction availability | 18 PBL, 18 CD45+, 15 CD45−. HN02–HN04 have only PBL and CD45+; remaining 15 have all three. | RESOLVED |
| Tissue and treatment | GEO and paper identify PBL as blood and CD45 fractions as tumor-derived. GEO describes cases as treatment-naïve. No normal head-and-neck specimens are listed. Per-case clinical fields are not retained in AnnData. | RESOLVED for tissue fractions; PARTIALLY_RESOLVED for local case-level metadata |
| Biological annotations | Study reports annotated cell populations, but local `hnscc_raw.h5ad` has only `sample` and `hnscc_leiden.h5ad` only `sample`/`leiden`. `hnscc_leiden_map.csv` maps cell ID to numeric cluster and sample; no local cluster-to-cell-type key was found. | PARTIALLY_RESOLVED at study level; UNRESOLVED for local clusters |
| Gene mapping | 33,545 unique raw-object gene symbols. All 12 distinct symbols in the nine existing feature rows occur exactly once: EGFR, MET, ERBB2, ERBB3, PDCD1, VEGFA, CD274, CTLA4, TIGIT, TNFRSF9, LGR5, LAG3. | RESOLVED for existing store targets |
| Expression scale | A chunked scan of every sparse nonzero `X/data` entry found 193,410,908 raw and 191,066,041 Leiden-checkpoint values, all finite and integer-valued, range 1–32,550 (stored float32). Thus these are count-scale matrices, not log-normalized. `hnscc.h5ad` carries QC/filter/normalize/HVG/PCA/cluster markers; `pipeline.py` specifies `normalize_total(target_sum=1e4)`, `log1p`, HVG subsetting, then scaling for PCA. | RESOLVED |
| Identifier QC | `qc_hnscc_leiden.json` reports 143,441 mapped cells, 8,239 QC-removed cells, zero duplicate raw/processed cell IDs, zero orphans, zero null cluster labels, zero sample mismatches, and 51 samples. | RESOLVED for recorded join integrity |

GEO and the paper describe 6 HPV+ and 12 HPV− cases at cohort level. The local AnnData does not carry per-case HPV status or detailed treatment fields; no such values were inferred.

## `safety_score` and feature pipeline

`feature_engineering/feature_schema.py` and `docs/feature_manifest.md` define `safety_score` using tumor and adjacent-normal means for both targets, calculated by `feature_engineering/biological_features/safety.py`. The builder requires an explicit tissue-normal selector, tumor selector, reference type, and source. Its own documentation says PBL is not an acceptable normal-tissue reference.

GSE164690 supplies matched peripheral blood, not normal head-and-neck tissue. Blood immune expression cannot establish healthy tissue expression in the target organ. Therefore HNSCC has no suitable safety reference, and `safety_score` must stay unavailable. Do not fill it with 0, borrow a reference from another cancer, or call PBL normal tissue. Also, the current formula is a signed expression contrast with a denominator edge case; it should not be described as a calibrated clinical toxicity estimate. This task did not alter the common schema or formula.

The old store has nine rows, each marked `feature_status: incomplete` with `safety_score: NaN`. Each row records `matrix: data/processed/hnscc_leiden.h5ad`, numeric `leiden` values as selected populations, and `normal_split: unavailable`. The HNSCC builder records `sample_selection.filter_applied: false` and PBL exclusion unverified. The cluster join QC validates row alignment only; it does not validate cell identity. Consequently the other ten numbers per row are not complete, reproducible HNSCC features: they use count-scale values against log-count feature definitions and populations not validated as biological cell groups, with no recorded tumor-only fraction mask.

## Annotation, sample fractions, and independent groups

A source-backed GSM→HN case→fraction crosswalk is reconstructable from GEO sample titles/archive filenames and the GSM/HN labels in `obs["sample"]`. The project does not persist this crosswalk or an explicit `fraction` column in the HNSCC objects. CD45+ and CD45− can be distinguished at the source-library level, and PBL can be excluded with such a verified crosswalk, but a fraction is not a finer cell identity.

The source has 18 case groups, not 51 independent patients. CD45− data are available for 15 cases; CD45+ and PBL for 18 each. Any future train/test or validation split must group by HN case, never by cell or GSM. Existing store features are pooled and do not form independent patient-level examples. Prior readiness records also show no approved feature-backed HNSCC pairwise comparison: repeated target-pair programs have conflicting ranks, and incomplete features cannot attach as training rows.

## Feature generation decision

**No `data/processed/hnscc_v2/` package or feature store was generated.** A source-backed fraction crosswalk is feasible, but it cannot resolve (1) the absent normal-tissue safety reference, (2) local cluster-to-cell-type mapping, or (3) the expression-scale mismatch in existing values. Creating a store now would encode an incomplete and biologically ambiguous 11-feature schema. No data, source or existing feature-store files were changed.

## Validation executed

- `git status --short` — recorded pre-existing working-tree edits and untracked reports/artifacts; preserved them. No NSCLC or PDAC paths were changed by Task 10D.23.
- `tar -tf data/raw/GSE164690_RAW.tar` and metadata-only counts — 153 triplet members, 51 GSMs, 18 HN labels, and fraction counts 18/18/15; HN02–HN04 lack CD45−.
- `anndata.read_h5ad(..., backed="r")` — inspected AnnData shapes and metadata without loading the full matrix into memory.
- Chunked HDF5 sparse-data scan — all 193,410,908 raw and 191,066,041 Leiden-checkpoint nonzero values examined; zero fractional and non-finite values, range 1–32,550.
- Raw `var_names` lookup — all 12 existing-store target symbols present once.
- `python -m pytest -q tests/feature_engineering/test_integrity_provenance.py backend/tests/test_feature_store_integration.py` — **19 passed**. These are existing tests; no code change warranted new tests.
- `git diff --check` — passed. Git emitted existing LF-to-CRLF notices for pre-existing modified files. The new untracked report was also checked directly for trailing whitespace; none found.

An initial `pytest` shell call failed because the executable was not on PATH. An initial module-test call used an incorrect test path; the corrected `python -m pytest` command above passed.

## Changed files and artifacts

- Created `docs/task_10d_23_hnscc_scientific_remediation_report.md` only.
- No versioned feature store or preprocessing artifact generated.
- No source code or test file changed; no NSCLC/PDAC artifacts changed.
- No raw dataset, checkpoint, model artifact, database, or Docker volume modified or deleted. No training, commit, or push occurred.

## Readiness decision

| Criterion | Status | Finding |
|---|---|---|
| Source accession and case/fraction crosswalk | REVIEW_REQUIRED | Source mapping is recoverable, but not persisted or applied in the existing feature rows. |
| Tumor/PBL separation | REVIEW_REQUIRED | GEO supports the distinction; the prior builder did not filter PBL. |
| Local biological population annotation | BLOCKED | No verified mapping from 27 Leiden IDs to cell identities. |
| Expression scale and preprocessing provenance | BLOCKED | Existing feature values use raw UMI-scale matrix; the normalized checkpoint is HVG-subsetted/scaled, not a full-gene feature input. |
| Normal tissue and safety feature | BLOCKED | No normal head-and-neck reference; PBL is unsuitable; all nine rows miss safety. |
| Complete reproducible feature attachment | BLOCKED | Current rows are incomplete and have unvalidated population/fraction provenance. |
| Patient-grouped independent evaluation | BLOCKED | 18 case groups are identifiable, but no case-level feature/label dataset or feasible validated comparison set exists. |

**Overall HNSCC status: BLOCKED.** Feature readiness is unmet; training readiness is also unmet.

## Minimum next steps

1. Persist and validate a GEO-sourced GSM→HN case→fraction crosswalk; explicitly exclude PBL from tumor-expression features.
2. Obtain original annotation tables and map/reproduce labels against the local barcodes, with review; do not infer identities from cluster numbers alone.
3. Approve a tumor expression estimand, then reconstruct full-gene values from raw counts using documented QC, per-cell normalization to 10,000, and `log1p`; retain CD45+/CD45− fractions and case IDs. Do not use the scaled 2,000-HVG PCA object for all-target feature values.
4. Obtain a provenance-linked normal head-and-neck reference and review the `safety_score` estimand, or seek explicit scientific approval to revise the schema and readiness gates.
5. Resolve the program-level HNSCC endpoint/pair conflicts before attempting any labeled pairwise dataset.
6. After evidence and decisions are approved, generate an isolated `data/processed/hnscc_v2/` package with config, schema, crosswalk, provenance, exclusions/missingness, hashes, and deterministic tests; reassess feature readiness before any training discussion.
