# Task 10D.38 — Training Dependency Map

Assessment date: 2026-12-06
Decision: **NO-GO now** for supervised clinical pairwise ranking. This map describes prerequisites only; it does not authorize training.

## Dependency flow

    Define intended claim and prediction unit
                     |
                     v
    Scientific owner approves endpoint protocol
                     |
                     v
    Adjudicate primary-source outcomes and cutoff
                     |
                     v
    Preserve program / regimen / trial / arm identity
                     |
                     v
    Approve mapping from evidence unit to target-pair unit
                     |
                     v
    Re-curate candidate labels, provenance and conflicts
                     |
                     v
    Validate same-endpoint, non-tied pairwise comparisons
                     |
                     +----------------------+
                     |                      |
                     v                      v
    Validate feature attachment     Build patient/study/cohort
    for each included unit           and shared-source crosswalk
                     |                      |
                     +----------+-----------+
                                |
                                v
                     Leakage graph and independent
                     group-count assessment
                                |
                 +--------------+----------------+
                 |                               |
                 v                               v
    Design grouped internal evaluation     Obtain independent external
    matching generalization claim           outcome-labeled evaluation data
                 |                               |
                 +---------------+---------------+
                                 |
                                 v
                     Reassess indication-specific
                     training readiness and approval
                                 |
                                 v
                     Training may be considered in a
                     separate explicitly authorized task

Any failed upstream gate stops downstream promotion. A feature store or a software validator cannot satisfy the clinical endpoint gates.

## Dependency register

| Node | Prerequisite / output | Current status | Blocking evidence and completion condition |
|---|---|---|---|
| D0. Claim and prediction unit | State intended scientific claim and whether a row is program/regimen, target pair, or another unit. | Missing | Owner must define the population and inference claim. Must address multiple programs/trials per pair and combinations. |
| D1. Endpoint protocol | Versioned endpoint name, definition, direction, population, treatment line, biomarker, comparator, timepoint/follow-up, censoring, source cutoff, and missingness rules. | Missing | No validated common endpoint exists; NSCLC assessment explicitly rejects current phase/disposition/efficacy mixing. |
| D2. Primary-source outcome evidence | Dated source snapshots and independently supported measurements for included programs. | Partially available | 37B traced some primary outcomes/registries, but evidence is heterogeneous and 0/28 pass provenance validation. Need outcomes under D1 with source identifiers, actual result support and conflict adjudication. |
| D3. Unit crosswalk | Program, regimen, trial, arm, combination partners and target pair mapped without losing identity. | Partially available | Program names and some trial IDs exist; stable study/arm/regimen mapping and pair transfer policy are incomplete. |
| D4. Curated labels | New versioned proposal with values only for labels passing structural, provenance and scientific review. | Blocked | Current proposal retains null values, 20 pending and 8 rejected. Recurate only after D0-D3 are approved. |
| D5. Pairwise comparisons | Directional comparisons between accepted labels under identical endpoint definitions and compatible populations. | Blocked | Current accepted comparisons = 0. Require non-tied independently supported outcomes and explicit direction. Equal values remain ties; no arbitrary order. |
| D6. Feature alignment | Versioned and scientifically reviewed feature row for each eligible observation at the approved unit. | Partially available | NSCLC and HCC have candidate stores with review restrictions; PDAC lacks a validated store; HNSCC store is incomplete and scientifically unresolved. Feature generation readiness is not label readiness. |
| D7. Independence crosswalk | Patient, study, arm, cohort and source relationships, repeated specimens and shared controls. | Partially available | Clinical label proposal has no patient_group_id and incomplete study grouping. Expression patient IDs do not map to trial outcomes. |
| D8. Leakage graph and group counts | Connected components at target-pair/program/study/patient/source levels and usable independent group count. | Blocked | Current metadata are insufficient and no valid labels exist. Pair-only grouping can leak studies and evidence sources. |
| D9. Evaluation protocol | Predeclared grouped validation and independent external cohort matched to the claim. | Missing | No current independent outcome cohort; no valid comparison group count. Choose fold count only after eligible independent groups are known. |
| D10. Readiness gate review | Evidence-backed, indication-specific pass/fail for endpoint, labels, features, leakage and evaluation. | Blocked | No indication currently passes all essential gates. Do not lower gates to make training executable. |
| D11. Model training | Separate authorized implementation and model-fitting task after D10 passes. | Not applicable now | No training in Task 10D.38. Training remains paused until a distinct approval/task follows readiness review. |

## Data lineage and leakage controls required before any future split

Treat the following as grouping edges, not independent samples:

- Labels from the same patient or overlapping patient population.
- Repeated arms or reports from the same trial/study.
- Programs with duplicated evidence sources or shared controls.
- Repeated programs attached to the same target pair when the claim is generalization to unseen pairs.
- Both mirrored orientations of a single pairwise comparison.
- Repeated libraries/specimens from one expression patient.
- Feature summaries and labels derived from the same cohort where the evaluation claim is generalization to new cohorts.

The split should be designed for the intended deployment claim. If predicting new target pairs, keep the target-pair group and all its program/study evidence together. If claiming generalization to new clinical studies or cohorts, group on those units too. Where multiple grouping dimensions form connected overlaps, split connected components together or state that the desired evaluation is infeasible. The existing pair-only GroupKFold helper is not sufficient by itself.

## Independent evaluation gate

Before training is reconsidered, identify an external, outcome-labeled dataset that:

1. Uses the same prespecified endpoint or a justified mapping.
2. Preserves regimen, indication, population and timepoint compatibility.
3. Has source-supported group IDs and non-overlapping patients/studies/evidence.
4. Can be mapped to features under the same versioned schema without deriving labels from those features.
5. Is designated for evaluation before model fitting.

If such evidence cannot be obtained, report the narrower claim that can be evaluated, or retain NO-GO. Do not call expression cohort samples “independent clinical validation” when they have no linked clinical outcomes.

## Reconsideration checklist

Training may only be reconsidered after all are true:

- [ ] Scientific owner approves a prediction unit and endpoint protocol.
- [ ] Primary-source outcome evidence and dated records satisfy that protocol.
- [ ] Program, regimen, trial, arm and target-pair crosswalk is auditable.
- [ ] Candidate labels pass provenance and scientific review; missing is not negative.
- [ ] At least two independent eligible outcome units form a valid non-tied contrast for pairwise construction; actual required group count is set by the evaluation design, not this minimum.
- [ ] Feature rows are complete, reviewed and aligned to the approved unit for one indication.
- [ ] Patient/study/source overlaps and repeated specimens are mapped.
- [ ] Leakage-safe grouped split is demonstrated at the intended generalization level.
- [ ] Independent external evaluation data and metric protocol are predeclared, or the claim is explicitly narrowed and justified.
- [ ] Readiness gate is rerun against current artifacts; only then can a separate training task be discussed.

Passing a checklist item is not a model result. This document records dependencies, not authorization to train.
