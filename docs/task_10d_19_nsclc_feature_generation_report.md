# Task 10D.19 — NSCLC Versioned Preprocessing and Feature Store Generation

**Date:** 2026-12-04
**Decision basis:** Task 10D.18 expression estimand and endpoint decision
**Outcome:** Versioned NSCLC preprocessing and feature generation completed and independently checked. **NSCLC remains REVIEW_REQUIRED; model training remains disabled.**

## Executive summary

This implementation used the existing 22-specimen raw UMI object, normalized it per cell to 10,000 counts followed by natural log1p in sparse blocks, and wrote a new float32 AnnData checkpoint. A machine-readable source crosswalk validates 22 specimens from 12 people, including ten matched tumor/normal pairs and two unmatched specimens. The new v2 feature store contains eight canonical NSCLC pair rows, all 11 existing feature names, patient-level records and a separately calculated matched-normal expression proxy.

Clinical program records are provenance only. No clinical labels or training comparisons are attached.

The first feature-build attempt exposed an index-space bug after the normalized matrix had been written and validated. The matrix was preserved, the target-column mapping was fixed, regression tests were added, and generation resumed from the checksum-validated checkpoint. The final feature store passed structural, mask, aggregation, range and checksum checks.

## Baseline and preservation

Initial Git state was main...origin/main. Existing tracked modifications were present in backend, frontend and ML service files; the Task 10D.14–10D.18 reports were preserved. No existing source file, raw or processed source dataset, legacy feature store, checkpoint, clinical label file, model, database or Docker volume was overwritten or modified. No commit or push occurred.

New source additions for this task:

- feature_engineering/nsclc_v2_pipeline.py
- tests/feature_engineering/test_nsclc_v2_pipeline.py

New data and report artifacts are listed below.

## Input and expression-scale validation

### Input

- Matrix: data/processed/nsclc_feat.h5ad
- Shape: 88,144 cells × 29,634 genes; backed sparse CSR AnnData; int32.
- Nonzero entries: 142,739,272; nonzero count range: 1 to 26,141.
- Invalid source values: zero negative, non-finite or fractional nonzero entries.
- Cell and gene identifiers: unique.
- Sample aliases: 22; tissue origins: 45,149 tLung cells and 42,995 nLung cells.
- All 11 distinct NSCLC target genes in the eligible v3 pair set are present: CD274, CTLA4, EGFR, ERBB2, ERBB3, LAG3, MET, PDCD1, TIGIT, TNFRSF9 and VEGFA.

Input metadata identifies X as raw UMI counts, derived from data/processed/nsclc_raw.h5ad and selected from tLung+nLung specimens by the existing nsclc-feat/1.0 step. No additional QC filtering ran in this task. GEO separately describes a deposited normalized representation as log2(TPM-like+1); that file was not parsed or used.

### Transformation and validation

Output matrix: data/processed/nsclc_v2/nsclc_log1p_norm.h5ad.

For each cell, raw gene counts were divided by that cell’s total UMI count, multiplied by 10,000, then natural log1p transformed. This is the Task 10D.18 recommendation and the project’s documented Scanpy normalize-total + log1p method. It was implemented with SciPy sparse operations because Scanpy is unavailable; no dense full-matrix copy was made. Chunk size was 512 rows.

The output is 88,144 × 29,634 float32, with 142,739,272 nonzero entries and zero zero-count cells. For every cell, inverse log1p values were checked against raw row totals and recovered the 10,000 target sum within tolerance. Cell/gene identifiers, tissue metadata, patient IDs and GEO accessions were checked after writing. Existing source objects remain unchanged. The derived matrix is not GEO’s deposited log2(TPM-like+1) representation and was not normalized twice.

## Specimen and patient crosswalk

Machine-readable crosswalk: data/processed/nsclc_v2/specimen_patient_crosswalk.csv.

The ten matched sample pairs are listed in peer-reviewed Supplementary Table S1 for the [Tian et al. 2025 analysis](https://cdn.amegroups.cn/journals/pbpc/files/journals/5/articles/100589/public/100589-PB1-5742-R1.pdf?filename=TLCR-24-1027-final.pdf&t=1748487714#page=18). The unpaired specimens are supported by NCBI BioSample attributes for [LUNG_N01 / P0001](https://www.ncbi.nlm.nih.gov/biosample/SAMN11882900) and [LUNG_T25 / P0025](https://www.ncbi.nlm.nih.gov/biosample/SAMN11882845). The [GSE131907 GEO series](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE131907) lists the sample accessions and tissue origins.

Validation found 22 unique aliases and GEO accessions; 12 source patient identifiers; ten matched pairs (20 specimens), one normal-only person and one tumor-only person. All tissue labels agree with AnnData Sample_Origin. Every output cell maps to a crosswalk specimen, patient and GEO accession. Matched specimens carry the same patient_id. No patient identifiers were inferred from sample suffixes; the full cohort count of 44 was not used as the feature subset’s independent patient count.

## Feature generation

### Population and aggregation

Tumor activity, positive fractions, double-positive fraction and Pearson correlation use only cells with Sample_Origin=tLung. They represent the primary tumor microenvironment, including captured immune, stromal and epithelial cells; they are not malignant-epithelial-only measurements.

Broad cell-type labels were not independently marker-validated here. To avoid using unvalidated cell-type labels as if they were established populations, this v2 pipeline does not select top cell types; it uses all primary-tumor-origin cells and records that selector in feature provenance. The 11 feature names and formulas are retained; the NSCLC v2 population selector is explicitly recorded.

Each pair has per-patient values for 11 tumor patients. Aggregate rows average patient-level values equally, regardless of captured cell count. Patient records include patient ID, tumor specimen/accession, tumor cell count, and feature values.

### Separate matched-normal proxy

The safety feature is calculated within each of ten matched patients from that patient’s tLung and nLung means on the same normalized scale, using the existing dx*dy/(dx+dy) formula where dx and dy are target-specific tumor-minus-normal differences. Patient scores are equally averaged.

- Normal cells are excluded from tumor expression, positive fraction, double-positive and correlation calculations.
- Normal-only P0001 is not used in tumor features or matched safety.
- Tumor-only P0025 contributes tumor expression; its patient-level safety is null because no matched normal exists. It is not filled with zero.
- Aggregate safety uses ten matched patients. This is an exploratory normal-lung expression proxy, not a clinical toxicity, validated safety or therapeutic-window estimate.

### Results

Feature store: data/features/nsclc_v2/nsclc_feature_store_v2.json.

- Eight canonical pair rows are derived from ten eligible v3 program records. Repeated programs are retained separately under program_records.
- Each pair has 11 patient feature records: 11 tumor summaries and ten matched safety contributions; 88 patient-pair records total.
- The 11 feature fields remain target activity 1/2, single ratio max/min, double positive, safety score, pathway similarity/shared count, gene embedding similarity/distance, and Pearson correlation.
- All eight aggregate rows are complete and passed finite/range checks. Pathway features use the staged KEGG GMT; embedding features use the staged Gene2Vec resource.
- Feature provenance records formula, input genes, matrix, normalization, population, patient IDs, specimens, cell counts, threshold where applicable, and feature/processing versions.
- Program records are provenance only. Clinical labels are not attached; clinical_labels_attached and training_ready are false.

Complete numeric feature rows do not establish training readiness. The legacy store was not changed.

## Versioned artifacts and checksums

| Artifact | Size | SHA-256 |
|---|---:|---|
| data/processed/nsclc_v2/specimen_patient_crosswalk.csv | 6,966 B | 84e734d45493ab98184d0df08278891f9d771ceadfcd5eb37ba4d7cf23a54f6b |
| data/processed/nsclc_v2/nsclc_log1p_norm.h5ad | 348,019,447 B | adfd43d6174ea033aec427f2ef5dfae687956ea7e8246f5adc0cac79f56223d1 |
| data/processed/nsclc_v2/processing_manifest.json | 1,336 B | 2d80dc79df15ac494f8476ea2dff9d2cffceb470db86c384cde27fc02e09c3a4 |
| data/features/nsclc_v2/nsclc_feature_store_v2.json | 315,571 B | 13342734264c18c7cc1c2fc0d686a5927f7ab78b415af1a9f34987850fb778c8 |

The processing manifest records source/crosswalk/output hashes, shape, normalization parameters, target genes, chunk size and Python/NumPy/SciPy/AnnData/pandas versions. Feature-store metadata records expression, clinical-source, code and pathway/embedding hashes.

## Tests and validation

- python -m pytest tests/feature_engineering/test_nsclc_v2_pipeline.py -q — **12 passed**.
- python -m py_compile feature_engineering/nsclc_v2_pipeline.py tests/feature_engineering/test_nsclc_v2_pipeline.py — passed.
- Independent artifact validation passed for checksums, matrix dimensions/identifiers, tissue and patient counts, eight pair rows, 11 feature fields, patient rows, ten matched-normal contributors, equal-weight aggregates and specimen cell counts.
- git diff --check — passed.

Tests cover crosswalk integrity and mismatch rejection, count-scale validation, sparse normalization, gene uniqueness/coverage, tissue selection, equal patient weighting, missing safety, feature ranges, deterministic calculation, H5AD round-trip and overwrite protection. One non-failing test warning remains because AnnData 0.13.4 deprecates its __version__ attribute. The full suite was not run.

## Resource use

Before processing, Windows reported 15.64 GiB total RAM, 3.88 GiB available and 87.21 GiB free on C:. After generation, 3.81 GiB RAM and 86.88 GiB disk were available. Processing was single-process and chunked at 512 rows. Peak process RSS was not captured. The normalized matrix is about 348 MB; the feature JSON is about 316 KB.

## Readiness reassessment

**NSCLC remains REVIEW_REQUIRED; it is not ready for training.**

The expression scale and transform, patient crosswalk, tumor/normal separation, gene coverage and reproducible feature attachments have been implemented and validated for this version.

Training remains blocked because Task 10D.18 did not approve a clinical target. Phase attained can describe program maturity, but is not an efficacy scale. Programs sharing a target pair remain separate and there is no harmonized efficacy endpoint/comparator/population/timepoint policy. Eight candidate pair groups do not provide independent external evaluation; patient-level expression samples do not create independent pair outcomes. No model, predictions or performance metrics were generated, and readiness gates were not weakened.

## Exact next task

Task 10D.20 should approve the clinical target and evaluation unit before model fitting:

1. Choose program development maturity or a harmonized efficacy endpoint.
2. For maturity, approve a program-level model unit and program-context features; do not collapse programs to a single target-pair label.
3. For efficacy, define endpoint, comparator, analysis population, timepoint, regimen handling and source policy; then curate missing records.
4. Identify independent target-pair/program evaluation data and a leakage-safe split.
5. Reassess readiness against that endpoint before authorizing training.
