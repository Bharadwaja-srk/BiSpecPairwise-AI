# Task 10D.37B — Real Label Curation and Evidence Mapping Report

Evidence cutoff: 2026-12-06

Final decision: LABELS NOT VALIDATED

## Executive decision

All 28 source candidates were reviewed against original registries, FDA records, peer-reviewed studies, ASCO abstracts and sponsor records where necessary. Zero labels qualify for acceptance for BSPAI pairwise training. Several records do report genuine outcomes, but source endpoints, patient populations, comparators, regimen combinations and follow-up are not harmonized. Development phase is not efficacy, discontinuation is not a lower clinical rank, and target-pair expression features do not identify distinct clinical programs.

A versioned proposal preserves every label_value as null. Recommended statuses: 20 PENDING_REVIEW, 8 REJECTED for this label objective, 0 UNCERTAIN label records, 0 ACCEPTED. Rejected does not mean negative outcome. Two HCC candidates previously marked source-ineligible are now pending because trial identifiers became traceable; neither passed the endpoint/provenance gate.

## Candidate counts and validator results

| Dataset | Candidates | Accepted | Pending | Uncertain | Rejected | Provenance-valid |
|---|---:|---:|---:|---:|---:|---:|
| NSCLC GSE131907 | 15 | 0 | 10 | 0 | 5 | 0 |
| HCC GSE156625 | 6 | 0 | 4 | 0 | 2 | 0 |
| PDAC GSE205013 | 3 | 0 | 2 | 0 | 1 | 0 |
| HNSCC GSE164690 | 4 | 0 | 4 | 0 | 0 | 0 |
| Total | 28 | 0 | 20 | 0 | 8 | 0 |

The strict schema validated 28/28 serialized records. Provenance and pairwise eligibility passed 0/28: all lack an approved endpoint definition and label value, and some lack evidence type/identifier or a full ISO date. No candidate was promoted because its fields or a source record were complete. The existing NSCLC v2.3 pairwise table contains zero rows; the comparison-collection validator found zero formal records.

## Dataset-specific outcomes

### NSCLC

Clinical evidence ranges from mutation-specific approvals and randomized PFS results to single-arm responses, early-phase trials, trial-in-progress records and futility-related program disposition. The ivonescimab row combines HARMONi-2 results with HARMONi-3 status. Acasunlimab NCT06635824 is distinct from NCT05117242, a Phase II study terminated for portfolio reasons. Rilvegostomig NCT06692738 and NCT06627647 share one pair and have no outcomes. Volrustomig discontinuation remains separate from efficacy. No pairwise comparison is supported.

### HCC

KN046+lenvatinib and cadonilimab+lenvatinib have primary Phase II outcomes, but are distinct single-arm combination studies; both source-eligible groups share legacy rank 2. GEMINI-Hepatobiliary NCT05775159 is traceable as a Phase II HCC study with no result found. Cadonilimab+regorafenib NCT05773105 remains pending registry version, phase and results. No comparison is supported.

### PDAC

Zenocutuzumab eNRGy reports outcomes for an NRG1-fusion subgroup. KN046 NCT05149326 is a Phase III protocol with OS primary but no outcome in the cited trial-in-progress source. A biomarker-selected single-arm outcome and an unfinished randomized protocol are not comparable. Cadonilimab's retrospective PDAC outcomes are rejected for this prospective pair-ranking objective.

### HNSCC

Volrustomig NCT06129864 is a Phase III consolidation study without outcomes. eVOLVE-02 NCT06535607 is a different Phase II R/M study with interim response in an ASCO abstract. Its peripheral-blood RNAseq is pharmacodynamic, not tumor scRNA or clinical response. Petosemtamab LiGeR-HN1/NCT06525220 and HN2/NCT06496178 are same-pair Phase III trials with different lines/regimens and no reviewed outcomes; LGR5 has no attached feature row.

## Pairwise comparison disposition

No formal comparison records exist. Formal accepted/rejected/uncertain comparison counts are all zero. The pairwise validator was also run on five in-memory, directionless review diagnostics; all five were structurally valid but unaccepted and remained PENDING_REVIEW, each with six blocking issues (unapproved/missing endpoint, missing values/provenance, and no explicit direction). The evidence register separately recommends four diagnostic contrasts as UNCERTAIN (NSCLC rilvegostomig same-pair equal rank; HCC equal rank; PDAC phase/approval mismatch; HNSCC petosemtamab equal rank) and one as REJECTED (HNSCC volrustomig phase mismatch on the same target pair). These are not comparison rows or training examples.

## Independence and leakage

Label IDs are unique. The independence validator found six repeated dataset-scoped target-pair groups and eight warnings, including shared evidence sources across indications. Clinical evidence is not expression-derived, but patient_group_id is absent, study IDs are incomplete, and target-pair/program overlap must remain grouped. No splits were made. Independent evaluation is not ready.

## Versioned proposal

Created docs/target_universe/curated_label_proposal_v1.json with 28 source-preserving records, review metadata, null values, and training_eligible=false. It is proposal-only, not a usable labeled dataset. Candidate-specific references and decisions are in docs/task_10d_37b_label_provenance_register.md.

## Files changed

- ml/labels/schema.py: accepts JSON arrays for strict tuple fields only when all elements are strings, enabling JSON round-trip without relaxing scientific gates.
- tests/ml/labels/test_schema_provenance.py: label JSON round-trip regression.
- tests/ml/labels/test_comparisons_independence.py: comparison JSON round-trip regression.
- docs/target_universe/curated_label_proposal_v1.json: new versioned review artifact.
- docs/task_10d_37b_label_provenance_register.md: new 28-candidate register.
- docs/task_10d_37b_real_label_curation_report.md: new report.

No original candidate CSV, existing labels, pairwise tables, feature stores, datasets, checkpoints, model artifacts, readiness gates, database records or Docker volumes were modified. No XGBoost, predictions, clustering, commit or push was run.

## Tests and validation

Validation completed: python -m pytest tests\ml\labels -q — 19 passed; python -m pytest tests\ml\test_nsclc_pairwise_dataset.py -q — 10 passed; git diff --check — exit 0 with a pre-existing LF-to-CRLF warning for docs/feature_availability_matrix.csv. Applied the strict schema and provenance validators to the actual serialized proposal: 28 structurally valid, 0 provenance-valid, 0 pairwise-eligible. The independence audit found 0 duplicate IDs, 6 repeated target-pair groups, 8 warnings, and ready_for_independent_evaluation=false. Five review-only potential contrasts were sent through pairwise validation; none was accepted. No training dataset was created.
