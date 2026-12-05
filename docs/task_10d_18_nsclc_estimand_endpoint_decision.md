# Task 10D.18 — NSCLC Expression Estimand and Clinical Endpoint Decision

**Date:** 2026-12-04
**Scope:** evidence review and decision record for GSE131907 expression estimand, specimen/patient mapping, and clinical label policy. No data, feature store, code, or model was changed.

## Executive decision

1. **Recommended expression estimand: Alternative C.** Use primary tumor (tLung) cells for expression activity, co-expression/double-positive, and correlation features. Use distant-normal lung (nLung) only in a separately calculated, explicitly named **matched normal-lung expression contrast proxy** for the safety feature. Never pool the two origins in the same tumor-expression estimate.
2. **Recommended matrix route:** start from the existing full-gene raw UMI count matrix, normalize each cell to a fixed total of 10,000 and apply log1p, using the project’s documented Scanpy transform. Do not treat the existing scaled/HVG PCA object as a feature matrix. The GEO-deposited log2(TPM-like+1) representation is a real, distinct alternative, but its local values have not been parsed or independently compared; do not silently substitute it.
3. **Patient structure:** the 22-sample feature subset is 11 tumor and 11 distant-normal specimens from **12 people**: ten matched tumor/normal pairs, one normal-only person, and one tumor-only person. Patient-level grouping is supportable after persisting and validating the specimen-to-patient crosswalk. Tumor features can use 11 tumor patients; the matched normal contrast can use only the ten matched pairs.
4. **Clinical target:** separate program phase attained from program disposition and efficacy. The current stage_rank is not a common efficacy endpoint: it assigns rank 4 to a discontinued Phase III program and ranks other rows by phase. No current target-pair-level supervised comparison is approved. Distinct programs sharing a pair remain distinct records and cannot be collapsed to manufacture a single pair label.
5. **Readiness remains REVIEW_REQUIRED.** The expression estimand and a reproducible starting transform are recommended, but implementation/validation, predeclared cell-coverage rules, source crosswalk persistence, and a scientifically approved clinical model target remain outstanding. No model training is justified.

## Evidence reviewed

### Project records and code

- Task 10D.14 readiness gate: docs/task_10d_14_four_dataset_training_readiness_gate.md
- Task 10D.15 implementation progress: docs/task_10d_15_ml_pipeline_implementation_progress.md
- Task 10D.16 remediation progress: docs/task_10d_16_scientific_remediation_progress.md
- Task 10D.17 scientific resolution: docs/task_10d_17_nsclc_hcc_scientific_resolution.md
- Task 10D.13 NSCLC expression methodology audit: docs/nsclc_task_10d_13_expression_methodology_audit.md
- docs/feature_manifest.md; docs/nsclc_task_10d_12_pipeline_corrections.md; docs/target_universe/clinical_four_indication_draft_v3.csv
- data/processed/nsclc_feat.h5ad; data/processed/nsclc_raw.h5ad; data/processed/nsclc.h5ad; data/precomputed_features_nsclc.json
- feature_engineering/build_feature_store.py; feature_engineering/preprocessing/pipeline.py; feature_engineering/feature_schema.py; feature_engineering/biological_features/safety.py; ml/data/clinical_stages.py; ml/evaluation/pilot.py

### Public source records

- [GEO GSE131907](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE131907) lists the cohort design, 11 tLung and 11 nLung samples in this subset, sample accessions, and separate raw UMI, normalized log2TPM-like, and annotation supplementary files.
- [GEO GSM3827134 / LUNG_T31](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM3827134) and [NCBI BioSample SAMN11882839](https://www.ncbi.nlm.nih.gov/biosample/SAMN11882839) identify a tumor-lung specimen, patient P0031, and tLung origin. The corresponding [GEO LUNG_N31 record](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM3827123) identifies the normal-lung sample.
- [GEO GSM3827127 / LUNG_T09](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM3827127) describes Cell Ranger 2.1.0 UMI quantification and a separate normalized matrix described as TPM-like, log2(TPM+1). [BioSample LUNG_N09](https://www.ncbi.nlm.nih.gov/biosample/SAMN11882897) and the tumor sample’s BioSample identify P0009 for this matched example.
- Original study linked from GEO: [Kim et al. 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7210975/). A later peer-reviewed analysis describes tumor and non-malignant lung samples separately ([JTD 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10482613/)).
- Clinical examples: [ClinicalTrials.gov NCT04646330](https://clinicaltrials.gov/study/NCT04646330) records the completed Phase Ib/II cadonilimab plus anlotinib study and its endpoints. [AstraZeneca eVOLVE-Lung02 update](https://www.astrazeneca.com/media-centre/press-releases/2026/update-on-evolve-lung02-phase-iii-trial.html) describes the volrustomig Phase III futility discontinuation as a program outcome/status.

GEO establishes that distinct representations were deposited; it does not establish that the normalized file equals the project’s Scanpy normalization or settle which biological estimand BiSpecPairwise should target.

## Expression representation and estimand

### Present representations

| Local representation | Observed/recorded content | Decision |
|---|---|---|
| data/processed/nsclc_feat.h5ad | 88,144 × 29,634; int32 UMI counts; 22 samples, 11 tLung (45,149 cells) and 11 nLung (42,995 cells); source metadata says raw UMI. Current feature-store input. | Raw counts, not normalized expression; future expression features must normalize. |
| data/processed/nsclc_raw.h5ad | 208,506 × 29,634; raw integer counts and all 58 specimens. | Full raw source; explicit origin masks required. |
| data/processed/nsclc.h5ad | 208,505 × 2,000; floating point, QC/HVG/PCA markers. feature_engineering/preprocessing/pipeline.py specifies normalize_total(target_sum=1e4), log1p, 2,000-HVG subsetting, then scale(max_value=10) before PCA. Inspected object has no retained raw/layer copy. | Unsuitable feature matrix: HVG-subset and scaled, not the declared feature-store source. |
| data/raw/GSE131907_Lung_Cancer_normalized_log2TPM_matrix.rds.gz | Present locally. GEO describes the deposited representation as TPM-like log2(TPM+1), distinct from raw UMI. Not parsed or numerically validated in the earlier audits. | Do not use until decoded, dimensions/genes/cells aligned, transformation semantics checked, and values validated. |
| data/raw/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz | Present locally as the raw UMI matrix source. | Reproducible input candidate, subject to checksums and cell/gene alignment. |

The feature-store builder reads adata.X and selects populations using its configured annotation, but the legacy store does not use or document an origin selector for activity, double-positive, and correlation features. Its nine complete rows do not constitute documented tumor-only measures. normal_split: computed does not specify masks for those expression features.

### Alternatives compared

| Alternative | Biological question | Required input and masks | Normalization and aggregation | Strengths / limits | Existing-data support |
|---|---|---|---|---|---|
| A. Tumor-only expression | Which pairs are expressed/co-expressed in the primary lung tumor microenvironment? | Full-gene raw UMI or validated normalized equivalent; restrict expression features to Sample_Origin=tLung; retain cell labels within tumor. | Per-cell normalize_total(1e4), then log1p; calculate per patient before equal-weight patient aggregation. | Clear tumor interpretation; no safety feature without normal reference. | Input and mask exist; current 11-feature schema requires safety_score. |
| B. Separate tumor and distant-normal profiles | How do tumor and distant-normal profiles differ separately? | Same matrix with independent tLung and nLung masks; distinct feature outputs. | Same transform in both; patient/specimen summaries kept distinct and people equally weighted. | Transparent two-tissue description; requires schema expansion. Only ten matched people; unmatched specimens remain separate. | Masks and ten pairs exist; current schema does not provide two profiles. |
| C. Tumor expression + separate normal-reference safety proxy (recommended) | Which pairs are expressed in primary tumor, and how do their target means compare with matched distant-normal lung in this cohort? | Tumor features use tLung only. Safety is calculated separately from tLung/nLung cells of the ten matched people. | Same per-cell normalization; per-patient summaries, equal patient weighting; within-person contrast before group aggregation. | Fits current tumor/safety feature distinction. nLung is distant non-malignant lung, not healthy donor; contrast is not a toxicity or therapeutic-window estimate. | Data support origin masks and matched pairs; current store does not implement/document them. |

### Recommended matrix, masks, and aggregation

- For a first reproducible implementation, use the full-gene UMI counts in the existing 22-sample object with an explicit Sample_Origin mask. Compute per-cell normalize_total(target_sum=1e4) and log1p in a new versioned output. This matches the documented Scanpy transform and yields log-normalized relative abundance. It is not GEO’s deposited log2(TPM-like+1).
- Use tLung for tumor activity, positive proportions, double-positive/co-expression, and correlation. “Tumor” here is primary tumor microenvironment, including annotated immune, stromal, and epithelial cells. Do not restrict every feature to malignant epithelial cells: some candidate targets are immune-checkpoint genes.
- For selected cell type/subtype, calculate sample/patient contributions separately before aggregation. Equal-weight people, not cells. Retain per-patient cell counts and summaries.
- For safety_score only, form within-person contrasts on the same scale for ten matched pairs, using the formula in feature_engineering/biological_features/safety.py. Exclude normal-only P0001 and tumor-only P0025 from matched safety. Call this a normal-lung expression proxy, not clinical toxicity.
- Apply source annotations within tissue masks. Record annotation version/source and validate relevant populations with marker evidence. Existing Cell_type, Cell_type.refined and Cell_subtype labels were not independently re-annotated here.
- Predeclare minimum cell/sample coverage for each population statistic and missingness behavior. Current evidence does not justify a numeric threshold; do not convert absent populations to zero.
- Preserve the existing feature store until a versioned candidate passes numeric, mask, patient-weighting and provenance checks.

## 22-specimen crosswalk and independent groups

The feature subset comprises these aliases in data/processed/nsclc_feat.h5ad. Sample-origin and cell counts were inspected from existing metadata without loading or recomputing the expression matrix. Patient IDs follow source GEO/BioSample specimen attributes. GEO lists the aliases/accessions; GSM3827134/BioSample is a directly checked example. Persist the full accession-to-patient table with source accession metadata before implementation.

| Patient | Distant-normal specimen | Tumor specimen | Group |
|---|---|---|---|
| P0001 | LUNG_N01 / GSM3827114 | — | Normal-only |
| P0006 | LUNG_N06 / GSM3827115 | LUNG_T06 / GSM3827125 | Matched |
| P0008 | LUNG_N08 / GSM3827116 | LUNG_T08 / GSM3827126 | Matched |
| P0009 | LUNG_N09 / GSM3827117 | LUNG_T09 / GSM3827127 | Matched |
| P0018 | LUNG_N18 / GSM3827118 | LUNG_T18 / GSM3827128 | Matched |
| P0019 | LUNG_N19 / GSM3827119 | LUNG_T19 / GSM3827129 | Matched |
| P0020 | LUNG_N20 / GSM3827120 | LUNG_T20 / GSM3827130 | Matched |
| P0025 | — | LUNG_T25 / GSM3827131 | Tumor-only |
| P0028 | LUNG_N28 / GSM3827121 | LUNG_T28 / GSM3827132 | Matched |
| P0030 | LUNG_N30 / GSM3827122 | LUNG_T30 / GSM3827133 | Matched |
| P0031 | LUNG_N31 / GSM3827123 | LUNG_T31 / GSM3827134 | Matched |
| P0034 | LUNG_N34 / GSM3827124 | LUNG_T34 / GSM3827135 | Matched |

**Counts:** 22 specimens = 12 people; 11 tumor specimens from 11 people; 11 distant-normal specimens from 11 people; ten matched pairs plus two unmatched people. Do not infer the independent count from all 44 GEO patients. The nLung/tLung suffix is not a patient key. The prior Task 10D.13 local audit directly checked P0009 only, so the full mapping must be persisted with accession links and independently revalidated before implementation.

**Leakage implication:** group linked tumor/normal specimens by patient in any sample-level split. The nine existing feature rows are cohort-level target-pair summaries, not patient-level replicates; they cannot support patient-held-out evaluation. Independent evaluation also requires held-out target-pair/program groups or external data.

## Clinical endpoint and pairwise-label decision

### Current eligible NSCLC program records

The v3 label file contains ten eligible NSCLC program records representing eight canonical pairs. Its stage_rank mixes development phase and discontinuation status.

| Program record | Pair | Scope/status in v3 | Meaning |
|---|---|---|---|
| amivantamab | EGFR–MET | EGFR exon 20 insertion; approved, rank 0 | Development maturity in biomarker-defined population; not a common efficacy magnitude. |
| zenocutuzumab | ERBB2–ERBB3 | NRG1 fusion-positive; accelerated approval, rank 0 | Maturity in molecularly defined population. |
| ivonescimab | PDCD1–VEGFA | Metastatic first-line, PD-L1+; Phase III, rank 1 | Phase attained; efficacy is regimen/population-specific. |
| KN046 | CD274–CTLA4 | EGFR-TKI progressed / first-line scopes; Phase III initiated, rank 1 | Phase attained; preserve each program scope. |
| rilvegostomig, ARTEMIDE-Lung02 | PDCD1–TIGIT | Squamous; Phase III, rank 1 | Separate trial from non-squamous record. |
| rilvegostomig, ARTEMIDE-Lung03 | PDCD1–TIGIT | Non-squamous; Phase III, rank 1 | Distinct program, same pair and stage; not an independent pair group. |
| volrustomig, eVOLVE-Lung02 | PDCD1–CTLA4 | First-line metastatic; Phase III stopped for futility, rank 4 | Phase III attained; disposition is separate from phase. |
| acasunlimab, ABBIL1TY NSCLC-06 as recorded | CD274–TNFRSF9 | Post-ICI; Phase III, rank 1 | Retain as recorded; verify program identity/source at snapshot before use. |
| tobemstomig/sabestomig record | PDCD1–LAG3 | NSCLC; Phase I/II, rank 2 | Phase attained; retain source, program and subgroup context. |
| cadonilimab + anlotinib, NCT04646330 | PDCD1–CTLA4 | PD-L1 TPS≥1%; completed Phase Ib/II, rank 2 | Combination program; ORR/safety and time-to-event measures do not directly match eVOLVE-Lung02. |

Five NSCLC rows marked ineligible in v3 are excluded: SHR-1701 and bintrafusp alfa (target/format outside the stated universe), IBI363 (IL-2 fusion/target outside universe), cibisatamab (indication/source review unresolved), and opamtistomig (company-PR-only verification). They must not silently enter this label candidate set.

### Endpoint definition and comparison policy

**Recommended clinical representation:** one row per distinct program in a specified NSCLC population/regimen, including program/trial ID, canonical pair, histology/biomarker, treatment line/prior therapy, combination regimen, highest phase attained at a fixed cutoff, separate disposition/status/date, and efficacy outcomes with comparator, endpoint, population, timepoint and source.

A program-level ordering (preclinical < Phase I < Phase II < Phase III < approval) may describe development maturity at a fixed cutoff. It is not an efficacy scale. A discontinued Phase III remains Phase III attained, with futility/discontinuation recorded separately. Do not rank discontinuation below preclinical or Phase I/II. Approval in a biomarker-defined subgroup is not evidence of the same treatment effect across unselected NSCLC.

A common efficacy endpoint cannot be formed from this file: regimens, lines, histology/biomarker populations, comparators, endpoints, follow-up and trial designs differ or are missing. NCT04646330 is a single-arm combination Phase Ib/II study with ORR/safety primary endpoints; eVOLVE-Lung02 futility concerned PFS/OS versus a different regimen/comparator.

**Pairwise rules:**

- Preserve each program/trial as a separate evidence record. Multiple records for one target pair are not independent target-pair examples.
- The two rilvegostomig histology trials stay separate, both at Phase III. They create no within-pair ordering and cannot count as two independent pair groups.
- Volrustomig and cadonilimab+anlotinib map to PDCD1–CTLA4 but represent different molecules/regimens/settings. Keep both records and separate Phase III attained, Phase Ib/II attained, and futility disposition. Do not make one pair-level rank or train on their apparent rank conflict.
- No current cross-pair comparison is approved as an efficacy comparison. The 14 unequal-rank contrasts reported by Task 10D.14 are contrasts in the mixed stage_rank construct, not validated efficacy labels.
- If a future, explicitly approved **program-level maturity** analysis uses phase attained at one evidence cutoff, the phase-only descriptive ordering is: the two approval records (amivantamab and zenocutuzumab) above the Phase III records (ivonescimab, KN046, rilvegostomig’s two separately retained trials, acasunlimab, and volrustomig) above the Phase I/II records (tobemstomig/sabestomig and cadonilimab+anlotinib). This is an ordering of program records, not efficacy. Same-phase records are ties. It does not yield target-pair training examples: rilvegostomig’s two records share one pair, and the two PDCD1–CTLA4 programs share one pair feature but have distinct maturity/status records. The current rank 4 for volrustomig must not be used as maturity rank; record Phase III attained and futility disposition separately.
- Therefore, **defensible now:** preserving these source-level program facts and their separate phase/status fields; **excluded now:** every claimed efficacy ordering from stage_rank, the two rilvegostomig records as separate independent pair examples, and any collapsed PDCD1–CTLA4 label/contrast; **unresolved for training:** whether to model program maturity with program-context features or efficacy after harmonization. No pairwise training comparison is approved under either target today.
- If the objective is program development maturity, a future model must be explicitly program-level and include program context; target-pair-only expression features cannot distinguish programs sharing a pair. If the objective is efficacy, scientific review must specify a harmonized endpoint, comparator, population, timepoint and source policy. Until one objective is approved, there is no model-ready pairwise clinical label.

### Resolved alternatives and remaining review

- **Resolved:** tLung/nLung are separable in local metadata; current feature-store source is raw UMI; the deposited normalized representation is a distinct source.
- **Recommended, not implemented:** Alternative C best fits the tumor-feature/safety-feature concepts and available matched sample structure, with limitations described above.
- **Partially resolved:** the subset maps to 12 people and ten matched pairs. The source-linked crosswalk must be persisted and revalidated.
- **Unresolved scientific decision:** choose whether the prediction target is development maturity or clinical efficacy. For maturity, approve a program-level unit and context features. For efficacy, define the exact comparable outcome and recover missing trial outcomes. Do not train pairwise labels pending this decision.
- **Unresolved protocol/data requirements:** cell/sample minimum coverage, missingness semantics, and independent target-pair evaluation data.

## Future feature-generation requirements

1. Write a new versioned output; preserve source AnnData and current feature store. Hash inputs, code and resources.
2. Persist and validate the 22-row alias ↔ GSM ↔ patient ID ↔ tissue-origin mapping. Assert 11 tLung, 11 nLung, 12 people, ten matched pairs and the two unmatched records; fail closed on mismatch.
3. Apply per-cell normalize_total(1e4) + log1p to full-gene raw counts once, retaining raw counts as immutable source; record exact scale and annotation alignment.
4. Restrict activity, ratio, positive proportion, double-positive and correlation features to tLung. Keep population labels and selection rules explicit.
5. Calculate safety proxy separately from matched patient tumor/normal summaries on the same scale. Exclude P0001 and P0025 from matched safety. Do not label this clinical toxicity.
6. Predeclare/test cell coverage, missingness, population selection and equal-patient aggregation; retain per-patient diagnostics.
7. Reproduce a versioned feature store; compare to old store diagnostically only. Replacement requires independent review and acceptance of units, masks, weighting, completeness and provenance.
8. Keep clinical sources program-level with separate phase, disposition and efficacy. Do not collapse programs into target-pair labels. No training label until endpoint and independent evaluation design are approved.
9. Validate target coverage, units/ranges, pair-order invariance, matched-group handling, reproducibility and leakage-safe splits. Hold out independent pair/program groups as required by the final model unit.

## Updated NSCLC readiness

**Overall: REVIEW_REQUIRED; not ready for training.**

| Criterion | Status | Reason |
|---|---|---|
| Expression scale/provenance | REVIEW_REQUIRED | Raw input established and transform recommended; no versioned normalized output or numeric comparison to deposited RDS. |
| Tumor/normal separation | PARTIALLY_RESOLVED | Origin masks and matched structure exist; existing activity features are not documented tumor-only. |
| Specimen/patient provenance | PARTIALLY_RESOLVED | 12-person/10-pair crosswalk identified; persist and independently validate source-linked crosswalk. |
| Biological annotations | REVIEW_REQUIRED | Source labels exist; not independently re-annotated and cell-coverage thresholds are undefined. |
| Clinical endpoint | UNRESOLVED | Phase describes maturity, not efficacy; program-level target decision and comparable endpoint remain unapproved. |
| Independent evaluation | BLOCKED | Small number of target-pair groups, no external pair evaluation; cohort patient counts cannot substitute for independent pair labels. |
| Feature attachment/provenance | REVIEW_REQUIRED | Existing nine rows are finite but do not meet recommended scale, masks and patient-weighting provenance. |

The readiness gate does not pass and this decision does not authorize model training or feature-store replacement.

## Changes and validation

- Created only this report.
- No source code, raw/processed dataset, annotations, clinical label file, feature store, checkpoint, model, database or Docker volume was modified.
- No model training, feature generation, preprocessing or tests were run. No code changed, so targeted code tests were not applicable.
- git diff --check and a trailing-whitespace check on the new report were run after writing.
- Existing Task 10D.14–10D.17 reports and all pre-existing working-tree changes were preserved. No commit or push was made.
