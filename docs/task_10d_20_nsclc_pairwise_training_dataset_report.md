# Task 10D.20 — NSCLC Clinical Label Resolution and Pairwise Dataset Construction

**Date:** 2026-12-04  
**Decision:** A real labeled pairwise training dataset could not be scientifically constructed. The versioned package preserves source-level program evidence, exact feature attachments, and a typed zero-row comparison artifact. **NSCLC remains REVIEW_REQUIRED; XGBoost training is not justified.**

## Executive decision

The reviewed source table contains 15 NSCLC program records: 10 marked eligible by the existing curation table and 5 marked ineligible. Those 10 candidate programs cover 8 distinct target pairs; the feature store has 8 canonical pair rows. There are 11 exact program-to-feature attachments across all 15 records because an ineligible opamtistomig record shares a feature pair with an eligible acasunlimab record. These two programs are retained separately; the ineligible program receives no label.

No common pairwise endpoint is supported by the records. Phase attained can describe **program development maturity**, but does not measure efficacy. Disposition is not a rank. The available efficacy records do not share a common comparator, endpoint, population, follow-up, or regimen attribution. The two approval records therefore cannot be ranked against trials with unlike designs as efficacy outcomes. Repeated programs on a pair cannot be counted as independent pair examples or collapsed without an approved program-to-pair rule.

The final package at `data/training/nsclc_v2_3/` contains 0 valid unequal-label comparisons, 0 independent comparison groups, and no feasible grouped evaluation. No model, prediction, or performance metric was produced.

## Inputs and artifact integrity

The Task 10D.19 v2 feature artifacts were checked without rerunning preprocessing or changing them. All four documented SHA-256 values matched the Task 10D.19 report:

| Artifact | Size | Hash check |
|---|---:|---|
| `data/processed/nsclc_v2/specimen_patient_crosswalk.csv` | 6,966 B | matched |
| `data/processed/nsclc_v2/nsclc_log1p_norm.h5ad` | 348,019,447 B | matched |
| `data/processed/nsclc_v2/processing_manifest.json` | 1,336 B | matched |
| `data/features/nsclc_v2/nsclc_feature_store_v2.json` | 315,571 B | matched |

The feature store declares 8 pair rows, 11 ordered features, `training_ready=false`, and `clinical_labels_attached=false`. All 8 rows contained all 11 named values. The 22-specimen crosswalk represents 12 source patients, including 11 tumor-bearing patients used for tumor feature summaries and 10 matched tumor/normal patient pairs for the exploratory safety proxy. These are feature-source groups, not independent clinical-label or comparison groups.

Clinical inputs were `docs/target_universe/clinical_four_indication_draft_v3.csv`, the Task 10D.18 endpoint decision, Task 10D.19 feature report/store, Task 10D.17 scientific resolution, Task 10D.12 label-correction report, and `ml/data/pairwise.py` / `ml/evaluation/pilot.py`. A separately named Task 10D.11 report was not present at the expected `docs/task_10d_11*` path in this checkout; the later reports preserve the relevant provenance and endpoint decisions. Existing pilot `stage_rank` comparisons are not accepted as labels: the rank field combines maturity and outcome/discontinuation, including a volrustomig value of 4 for a Phase III program stopped for futility.

## Endpoint alternatives and decision

| Candidate formulation | Interpretation | Decision and reason |
|---|---|---|
| Highest phase attained at a fixed evidence cutoff | Program development maturity | Descriptive program-level field only. It cannot be transferred to a target-pair feature row when different programs on the same pair have different phases or scope. It is not efficacy. |
| Terminated/discontinued versus active/completed | Program disposition | Rejected as ordinal or binary clinical outcome. Disposition can reflect futility, portfolio decisions, or other causes. The volrustomig source says the IDMC expected PFS/OS endpoints to be unlikely in a specified PD-L1-negative subgroup; it does not establish a common lower efficacy rank for the whole program. |
| Binary success/approval | Clinical benefit or regulatory success | Unsupported as a shared binary label. Approval is tied to specific molecular populations, jurisdictions, indications, and evidence; investigational records do not have uniform outcome adjudication. |
| Common efficacy outcome | Comparative treatment effect | Unresolved and not harmonized. The reviewed records use different regimens, prior-therapy settings, histologies/biomarkers, comparators, endpoints, and timepoints. |

**Decision:** assign no ordinal or binary labels. Do not read `stage_rank` from the source table as an outcome. Keep development phase, disposition, and efficacy evidence in separate source fields. Preserve all programs separately. A future clinical endpoint requires an explicit scientific protocol that defines the estimand, outcome, comparator, population, timepoint, evidence cutoff, and program-to-feature unit.

## Clinical program review and feature mapping

The evidence table and feature mapping retain each source row and source URL, the curated source-quality value, a bounded confidence assessment for the recorded source claim, and specific unresolved source conflicts. Confidence applies only to the existence of source evidence for the recorded status/design; it does not imply confidence in an efficacy comparison. “Feature match” means an exact match after uppercase symbol normalization and lexicographic pair ordering; it does not confer label eligibility. “Unresolved” records are not counted as independent clinical validation.

| Program as recorded | Canonical pair | Phase / disposition kept separate | Feature match | Endpoint disposition |
|---|---|---|---|---|
| amivantamab | EGFR__MET | Approved; active | Yes | No pair label; approval is indication-specific |
| zenocutuzumab | ERBB2__ERBB3 | Accelerated approval; active | Yes | No pair label; NRG1-fusion population-specific |
| ivonescimab | PDCD1__VEGFA | Source row says indication Phase 3 and China approval overall; active | Yes | No label; indication/overall phase and efficacy source require primary-source reconciliation |
| KN046 | CD274__CTLA4 | Source row says Phase 3 initiated; active | Yes | No label; phase is maturity only and programs on this pair differ |
| rilvegostomig, ARTEMIDE-Lung02 | PDCD1__TIGIT | Phase 3; active/recruiting in the source record | Yes | No label; same-phase second histology study is a separate program, not another pair group |
| rilvegostomig, ARTEMIDE-Lung03 | PDCD1__TIGIT | Phase 3; active/recruiting in the source record | Yes | No label; same pair and maturity as Lung02 |
| volrustomig, eVOLVE-Lung02 | CTLA4__PDCD1 | Phase 3 attained; discontinued for futility per sponsor source | Yes | No efficacy rank; disposition does not reduce phase or establish a universal endpoint |
| acasunlimab, ABBIL1TY NSCLC-06 | CD274__TNFRSF9 | Phase 3; source says active | Yes | No label; phase maturity only, no efficacy results harmonized |
| tobemstomig (sabestomig as recorded) | LAG3__PDCD1 | Phase 1/2; active-not-recruiting as recorded | Yes | No label; program/alias/source identity and outcomes need curation review |
| cadonilimab + anlotinib, NCT04646330 | CTLA4__PDCD1 | Phase Ib/II; completed | Yes | No label; single-arm combination, endpoints and regimen attribution differ |
| SHR-1701 | CD274__TGFB1 | Phase 2; not-yet-recruiting as recorded | No | Excluded by source eligibility/target-format scope; no label |
| IBI363 | IL2__PDCD1 | Phase 3 as source row states; active | No | Excluded by source eligibility/target-format scope and review-only source |
| cibisatamab | CEACAM5__CD3E | Phase 1/2 as source row states; active | No | Excluded; NSCLC-specific indication/source is unresolved |
| opamtistomig | CD274__TNFRSF9 | Phase 2 as source row states; active | Yes | Excluded; source table marks company-PR-only / ineligible; do not inherit acasunlimab’s status |
| bintrafusp alfa | CD274__TGFB-PATHWAY | Phase 3 attained; discontinued for futility as recorded | No | Excluded by source eligibility/target-format scope; do not treat discontinuation as a label |

The two approvals are verified by [FDA’s amivantamab approval notice](https://www.fda.gov/drugs/cancer-approvals/fda-approves-amivantamab-vmjw-egfr-exon-20-insertion-mutated-non-small-cell-lung-cancer-indications) and [NCI’s zenocutuzumab approval summary](https://www.cancer.gov/news-events/cancer-currents-blog/2025/fda-zenocutuzumab-lung-and-pancreatic-cancers-nrg1-alteration). [NCI’s ARTEMIDE-Lung02 record](https://www.cancer.gov/research/participate/clinical-trials-search/v?id=NCI-2025-05416) and [ARTEMIDE-Lung03 record](https://www.cancer.gov/research/participate/clinical-trials-search/v?id=NCI-2025-02651) support their separate Phase III populations and same PDCD1__TIGIT pair. [Genmab’s ABBIL1TY NSCLC-06 trial record via NCI](https://www.cancer.gov/research/participate/clinical-trials-search/v?id=NCI-2025-02123) verifies the phase III study identity, and its [trial pipeline](https://www.files.genmab.com/genmabmedicalaffairs/resources/pdf/Interactive%20Clinical%20Trials%20Pipeline.pdf) provides sponsor-level program context. [AstraZeneca’s eVOLVE-Lung02 update](https://www.astrazeneca.com/media-centre/press-releases/2026/update-on-evolve-lung02-phase-iii-trial.html) documents stopping the Phase III trial after an IDMC review and specifies the primary analysis population; it does not support a generic “discontinued = low efficacy” rank. The [ClinicalTrials.gov NCT04646330 record](https://clinicaltrials.gov/study/NCT04646330) describes a completed single-arm Phase Ib/II cadonilimab-plus-anlotinib study with ORR/safety primary endpoints and PFS/OS secondary endpoints.

The source table’s other rows and their original URLs are preserved in `data/training/nsclc_v2_3/clinical_program_evidence.csv`; the table explicitly keeps original `stage_rank` for provenance while leaving both endpoint-label fields empty. Its conflict notes flag the ivonescimab overall-versus-indication phase scope, the mixed legacy rank for discontinued Phase III records, the tobemstomig/sabestomig alias, opamtistomig’s PR-only verification, and the NSCLC scope/source gaps for cibisatamab and IBI363. For remaining records, confidence reflects only the source category recorded in the existing clinical curation file; the primary source and outcome details still need independent source adjudication before any endpoint is approved. This report does not promote secondary reporting or unresolved source-table records into validated clinical labels.

## Feature-to-program attachment and comparison counts

`feature_program_mapping.csv` contains 15 program rows. Each record is independently matched by canonical symbols. No fuzzy matching is allowed. The mapping yields 11 exact program attachments among all records, including the ineligible opamtistomig row; the 10 source-marked eligible records map to 8 distinct feature pair rows. The feature row is attached for provenance only, not copied into clinical evidence as a label.

`pairwise_comparisons.csv` has its typed header but zero data rows. Its schema defines `label` as `int8` and each of the 11 pairwise feature-difference columns as `float64`. No equal-label, unequal-label, directed, or mirrored comparisons were emitted because there are no approved endpoint labels. Therefore there are zero valid unequal-label comparisons and zero independent comparison groups. The 8 candidate pair groups do not make grouped validation estimable without valid labels. No random split or split fallback was run.

The feature store summarizes the same 11 tumor-bearing patients for each pair (and uses 10 matched patients for the separate exploratory safety proxy). Thus, pair-group holdout alone would not make the cell-source cohort independent. No external clinical or expression evaluation cohort was identified in the reviewed inputs. Future evaluation must specify the generalization unit and guard against reuse of program identities, canonical pair identities, and shared patient/specimen-derived features. Patient-level grouping cannot be recovered from the current pair-level clinical label table.

## Versioned artifacts

Canonical final package: `data/training/nsclc_v2_3/` (dataset version `nsclc_pairwise_training/2.2.0`). It contains:

- `clinical_program_evidence.csv` — all 15 programs, source provenance, separate source phase/disposition fields, blank labels.
- `feature_program_mapping.csv` — exact canonical pair and feature-row mapping.
- `pairwise_comparisons.csv` — typed, empty comparison table.
- `program_exclusions.csv` — source eligibility exclusions and endpoint exclusion reason per program.
- `endpoint_assessment.json` — endpoint alternatives and decision.
- `dataset_schema.json` — typed comparison columns and actual group counts.
- `reproducibility.json` — source and feature-store hashes, versions, policy, and counts.

The earlier same-task output snapshots at `data/training/nsclc_v2/`, `data/training/nsclc_v2_1/`, and `data/training/nsclc_v2_2/` are retained as earlier versions; they were not written over. Use `nsclc_v2_3/` as the canonical Task 10D.20 artifact because it includes the typed 11-feature-delta schema, explicit eligible pair-group count, and source-confidence/conflict fields. No Task 10D.19 artifact was modified.

## Tests and validation

- `python -m ml.data.nsclc_pairwise_dataset` — emitted 15 program records, 10 source-marked eligible records, 5 source-marked ineligible records, 12 target pairs across all source records, 8 source-eligible target-pair groups, 8 exact feature-pair groups, 11 exact program attachments, 0 valid comparisons, and no feasible grouped folds.
- `python -m pytest tests/ml/test_nsclc_pairwise_dataset.py -q` — **10 passed**. Coverage includes canonical ordering, strict exact attachment, missing/duplicate feature pairs, preservation of source and phase/disposition without labels, distinct same-pair programs, duplicate program rejection, typed empty output, no overwrite, and reproducible output bytes.
- SHA-256 checks against the four Task 10D.19 documented hashes — **all matched**; feature-store 8-row / 11-feature structure and labels-disabled flags checked.
- `git diff --check` — passed; only pre-existing line-ending warnings were printed for three already-modified tracked files.
- No model fitting, prediction, or performance metric command was run.

## Readiness and next task

**NSCLC: REVIEW_REQUIRED; not ready for XGBoost.** The v2 expression and feature artifact passed integrity checks, but clinical endpoint consistency and program-to-feature labeling fail the readiness gate. There are 8 possible pair groups, but 0 supported comparison groups and no independent evaluation cohort. The source clinical curation also needs a primary-source reconciliation for records marked secondary, PR-only, alias-ambiguous, or review-only before any later label protocol is applied.

**Next scientifically justified task:** prepare a source-adjudication protocol and evidence table for the 10 candidate clinical programs. At minimum, resolve identity, registry ID, population, regimen, trial phase at a fixed cutoff, disposition reason, and available efficacy outcomes from primary registries/regulatory notices/publications. Then have the scientific owner choose between (a) a program-level maturity objective with program-context features, or (b) a harmonized efficacy estimand. Only after that decision should a separate task define and validate pairwise labels and grouped evaluation. Do not train until that passes the documented readiness gate.

## Changes and preservation

Added `ml/data/nsclc_pairwise_dataset.py`, `tests/ml/test_nsclc_pairwise_dataset.py`, the versioned outputs under `data/training/`, and this report. Existing tracked and untracked work was preserved. No source preprocessing, raw data, Task 10D.19 feature store, checkpoint, model, database, or Docker volume was modified. No commit or push was made.
