# Task 10D.38 — Pairwise Training Feasibility and Data Gap Analysis

Assessment date: 2026-12-06
Scope: feasibility of constructing a defensible supervised pairwise clinical ranking dataset from current BSPAI artifacts. This is a read-only scientific and technical assessment.

## Executive decision

**NO-GO: current data cannot support the intended supervised clinical ranking objective.**

The Task 10D.37B candidate proposal contains 28 records: 20 PENDING_REVIEW, 8 REJECTED, zero ACCEPTED, and zero records with a label value. The implemented validators report 28 structurally valid serialized records, but zero provenance-valid and zero pairwise-eligible records. There is no validated endpoint and no accepted comparison. This is a deliberate scientific outcome, not a data-loading failure.

No indication presently has the combination of a prespecified common endpoint, independently supported outcome labels, comparable outcome measurements, valid non-tied comparisons, adequate independent groups, complete feature attachments, and an external grouped evaluation design. Feature vectors, clinical program records, expression cohorts, and development-stage fields cannot be joined into efficacy labels by assumption.

The decision applies to supervised clinical ranking. It does not prohibit separately governed descriptive expression analysis. NSCLC and HCC have limited patient-level descriptive artifacts; PDAC and HNSCC do not currently have equivalent supported patient-level outputs. None of these descriptive analyses are clinical predictions or rankings.

## Evidence reviewed

- Task 10D.37B report: docs/task_10d_37b_real_label_curation_report.md.
- Candidate-level provenance register: docs/task_10d_37b_label_provenance_register.md.
- Proposal: docs/target_universe/curated_label_proposal_v1.json.
- Four-dataset current readiness: docs/task_10d_25_final_four_dataset_readiness_assessment.md and docs/task_10d_14_four_dataset_training_readiness_gate.md.
- NSCLC pairwise package: data/training/nsclc_v2_3/endpoint_assessment.json, dataset_schema.json, pairwise_comparisons.csv, clinical_program_evidence.csv, program_exclusions.csv, and reproducibility.json.
- Pairwise implementation: ml/data/pairwise.py, ml/data/clinical_stages.py, ml/training/train_pairwise.py, ml/evaluation/pilot.py.
- Label infrastructure: ml/labels/schema.py, provenance.py, comparisons.py, independence.py, and adapters.py.
- Descriptive analytical objective: docs/task_10d_28_analytical_objective_implementation_report.md.

Task 10D.37B contains the original-source review and candidate-specific recommendations. This report does not promote or revise candidate decisions.

## Current feasibility by indication

| Indication | Feature-generation state | Candidate evidence / endpoint state | Valid comparisons now | Evaluation feasibility |
|---|---|---|---:|---|
| NSCLC, GSE131907 | Versioned v2 candidate store: 8 pair rows, 11 feature values each; candidate generation only, not training-ready. | 15 candidates; 10 pending, 5 rejected. v2.3 explicitly records NO_DEFENSIBLE_PAIRWISE_ENDPOINT; phase is descriptive maturity only, disposition is not ordinal, and efficacy dimensions are not harmonized. | 0. The v2.3 comparisons CSV has zero rows. | Not feasible. Eight attached pair vectors do not equal eight labeled independent groups; no validated comparison groups or independent outcome-linked cohort. |
| HCC, GSE156625 | Versioned candidate package: 9 numeric rows with 10 patient-pair exclusions; feature coverage/meaning remain under review. | 6 candidates; 4 pending, 2 rejected. Two source-eligible clinical groups have equal legacy phase rank 2; stage is not HCC efficacy. | 0. | Not feasible. Patient groups in expression data do not supply independent clinical outcome labels; no external evaluation set. |
| PDAC, GSE205013 | No validated indication-specific feature store. Target-preserving preprocessing is not a validated feature package. | 3 candidates; 2 pending, 1 rejected. The two in-scope records describe different target pairs and distinct development evidence, not one approved efficacy endpoint. | 0 feature-attached and 0 accepted. | Not feasible. Two candidate pairs are insufficient, no valid feature attachments, and no independent outcome-linked cohort. |
| HNSCC, GSE164690 | Legacy store has 9 rows, all missing safety_score; scale and population annotations remain unresolved. | 4 candidates; 4 pending. Candidate records include a same-pair rank conflict and duplicate EGFR-LGR5 records at equal phase rank; these are not outcomes. | 0 valid feature-backed comparisons. | Not feasible. Two pair groups do not yield a valid contrast, and no case-level outcome table or external set exists. |

Counts are from Task 10D.37B and the current-artifact verification recorded in Task 10D.25. Do not combine historical comparison counts from superseded assemblies with the current curated proposal.

## Technical implementation and objective fit

The current pairwise builder in ml/data/pairwise.py expects one finite feature vector and one integer rank per row. It generates comparisons only within an indication, between distinct canonical target pairs, and only when ranks differ. Each comparison is mirrored into two opposite orientations. A tie is omitted. Duplicate canonical pair rows within an indication raise an error. These mechanics do not establish that the ranks are scientifically comparable.

The builder''s ordering target is “more advanced” under a lower-is-better rank. ml/data/clinical_stages.py maps approval and phase categories to ordinal ranks; it rejects some explicit termination strings but retains a legacy stage mapping. Task 10D.37B and the NSCLC v2.3 endpoint assessment establish that development phase, approval, discontinuation, and clinical efficacy are distinct concepts. Phase/disposition cannot be silently used as the requested clinical efficacy ranking objective.

ml/training/train_pairwise.py fits XGBoost after comparisons are built, but does not itself establish endpoint validity or perform a leakage-safe independent evaluation. The strict group_split helper in ml/data/pairwise.py groups rows by canonical target-pair IDs only. That cannot guarantee separation by patient, clinical study, evidence source, or repeated program. The label independence validator can flag overlaps when those identifiers and assignments are present, but the current candidate records lack patient_group_id and many lack a complete study/source identifier. No valid split assignments were made.

The pairwise implementation is therefore reusable software infrastructure, not evidence that its current legacy rank input is valid for clinical training.

## Evidence needed to make a candidate a valid label

For each proposed label, all of the following must be established and retained:

1. A scientific owner-approved prediction unit and estimand: specify whether the observation is a regimen/program within an indication, a target pair, or another unit. Preserve program identity. Define how a multi-target bispecific and combination regimen map to the proposed unit without conflating them.
2. A named endpoint with an operational definition, direction, timepoint/follow-up rule, eligible population, treatment line and biomarker/subgroup rules. A generic “clinical success” or a development phase is insufficient.
3. A traceable primary source identifier and version/date, plus the exact source passage/table/result supporting the value. Registry snapshots must be date-stamped; registry status alone is not an outcome.
4. An independently verified outcome value and any uncertainty/censoring, denominator, comparator, regimen attribution, and analysis population needed by the chosen endpoint. If sources conflict or omit these, retain PENDING_REVIEW or UNCERTAIN.
5. A prespecified mapping from program/regimen evidence to a target-pair label. It must state what happens for monotherapy versus combination therapy, multiple target pairs, repeat trials, same-pair programs, negative/failed trials, missing results, and ties. No arbitrary transfer from a program outcome to all instances of a pair.
6. Provenance fields required by ml/labels/provenance.py: source, identifier, valid evidence date, endpoint name/definition, dataset/indication consistency, verified provenance state, and scientific approval reference. Populated fields alone do not grant acceptance.
7. Independence metadata: study_group_id and, where applicable, patient_group_id/cohort identifier. Distinguish patient-level outcomes from study-level aggregates. Preserve duplicate programs and repeated specimens rather than counting them as independent.
8. Feature independence: demonstrate the outcome was not calculated from predictor features; keep clinical evidence and expression features separate until an approved join key and mapping exist.
9. A validated matching feature row with complete, scientifically reviewed features for the same target-pair/indication unit. A label without a justified matching feature is not trainable.
10. A pairwise comparison only after two accepted labels share the same endpoint definition, compatible populations and measurement rules, have independently justified values, and differ under the declared comparison rule. Ties are not forced into an order.

## Common endpoint and outcome comparability

**Status: Missing for the current proposed task.** The four indications contain candidate records from heterogeneous programs, source types, populations, settings, regimens and evidence dates. Current evidence includes regulatory approvals, trials with results, trial-in-progress/registry records, combination regimens, subgroup outcomes and program dispositions. The proposal has no approved endpoint definition, and the candidate fields intentionally retain null label values.

A future endpoint may be possible if the scientific owner selects a narrow estimand and primary-source evidence can be harmonized at that unit. This assessment does not choose an endpoint or assert that response rate, survival, phase, approval, or discontinuation is a valid common target. A target pair alone is not a program identity or an outcome measurement unit.

## Independent evaluation and leakage

Independent evaluation is **not feasible now**. No accepted comparison groups exist. Expression patient groups and clinical trial populations are not crosswalked, so expression sample counts cannot be counted as outcome groups. Clinical candidate metadata have no patient_group_id; study grouping is incomplete and must be resolved from primary records. No independent outcome-labeled cohort is staged.

Potential leakage routes that must be addressed before any future split:

- Same canonical target pair represented by multiple programs, trials, arms or lines.
- Same clinical study or evidence source repeated across records or indications.
- Repeated participants or shared control populations across studies.
- Multiple specimens/libraries from the same expression patient.
- Paired orientations of one comparison split across partitions.
- Feature rows summarized from a cohort whose same cohort supplies the label, without a declared generalization target.
- Any label derived from expression, co-expression, PCA, clustering, feature values, or a feature-derived eligibility rule.
- Endpoint, trial status, or evidence date information leaking into features.

The current pair-only GroupKFold concept is insufficient for multi-axis grouping. Future split design must match the intended generalization claim and keep every connected patient/study/source/pair unit together.

## Separate descriptive objective

A restricted descriptive objective is feasible for existing persisted outputs: Task 10D.28 exposes patient-level target expression and same-cell co-expression summaries for NSCLC and patient-level target means / matched adjacent-normal transcript contrasts for HCC. These are descriptive measurements with documented coverage limitations; NSCLC is broad tLung rather than malignant-cell-specific, and HCC selected-population features/exclusions remain under review. PDAC and HNSCC are unavailable in that endpoint under current gates.

This can support carefully worded summaries of the available expression artifacts. It cannot answer which clinical bispecific program is more effective, cannot create positive/negative labels, cannot substitute for a clinical endpoint, and cannot be fed into the supervised ranking task as if it were outcome evidence.

## Dataset and worktree limitations

A direct read-only Git status attempt at the supplied project directory returned “fatal: this operation must be run in a work tree.” Repository files were accessible for direct inspection, but Git could not verify branch or complete current worktree changes during this task. No Git repair or metadata operation was attempted. This limits claims about the full changed-file inventory; the report files are newly created only after checking for pre-existing destination files.

## Recommended next task

Conduct a scientific-owner endpoint and unit decision, followed by a primary-source endpoint protocol and candidate crosswalk. That task should define the claim the model would make before assigning any values. Then re-curate candidates against that protocol, resolve program/study identity and patient/cohort grouping, and reassess feature attachment and independent evaluation. Training should remain paused until those gates pass. If no endpoint can be supported, keep the supervised ranking objective NO-GO and continue only with explicitly descriptive analysis.

## Validation and changes

This task was read-only with respect to source code, labels, datasets, feature stores, checkpoints, database, Docker and model artifacts. No model, prediction, ranking, PCA, clustering or preprocessing was run. No tests were run because no implementation code changed. The requested report, gap register and dependency map are documentation-only deliverables.
