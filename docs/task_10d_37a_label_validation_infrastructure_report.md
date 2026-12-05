# Task 10D.37A — Label Validation Infrastructure Report

## Executive decision

An isolated, reusable label-validation package has been implemented under `ml/labels`. It defines versioned evidence records, separates structural validity from provenance and scientific approval, validates pairwise comparisons, reports independence and leakage risks, and adapts the existing four-indication clinical curation table without assigning label values.

The package is infrastructure only. Existing candidate records remain unapproved and unlabelled. The implementation does not permit training, create model-ready labels, infer efficacy, or change existing ML behavior.

## Architecture implemented

The package has four layers:

- `schema.py`: strict Pydantic v2 records for labels, endpoint definitions, and comparisons.
- `provenance.py`: structural parsing plus independent provenance/endpoint/scientific review checks.
- `comparisons.py`: endpoint compatibility, provenance, explicit direction, equal-value handling, conflicts, and duplicate-comparison checks.
- `independence.py`: duplicate IDs/pairs, patient/study repetition, shared evidence, missing group identifiers, feature-derived label leakage, and train/test overlap diagnostics.
- `adapters.py`: read-only adapter from the existing indication-scoped clinical curation CSV to candidate records.

The package is not imported by or wired into the training service. It does not replace `ml/data/nsclc_pairwise_dataset.py` or `ml/data/pairwise.py`, and it does not change existing clinical labels or feature artifacts.

## Schema and validation rules

`LabelRecord` uses schema version `1.0` and includes label ID, canonical target pair, indication, dataset accession, optional label value, allowed status, endpoint name/definition, evidence type/source/identifier/date, provenance status, optional evidence quality, patient/study group IDs, exclusion reason, conflict markers, scientific review fields, label origin, feature-input trace, and source metadata.

Allowed label statuses are exactly `ACCEPTED`, `REJECTED`, `UNCERTAIN`, and `PENDING_REVIEW`. An accepted record requires an explicit value; a rejected record requires a reason. Missing information remains missing and is never converted to a negative.

Structural validation accepts exact serialized enum values while rejecting unrelated types and unknown fields. Provenance validation separately checks required evidence traceability, source/identifier/date, endpoint registry membership and definition match, dataset-indication mapping, conflict flags, scientific-owner approval/reference, and label origin. Complete fields alone cannot make a label scientifically valid or eligible.

Pairwise validation requires two distinct records from the same dataset, indication, endpoint, and definition; each must pass provenance checks. It requires an explicit direction and checks that direction against numeric values when those values are comparable. Equal values remain unresolved/equal and are not arbitrarily ordered. Conflicting evidence and duplicate/reversed comparisons are reported.

Independence diagnostics flag duplicate IDs, repeated target-pair observations, repeated patient and study groups, shared evidence, missing patient/study group identifiers on accepted labels, feature-derived label inputs, and train/test overlap by target pair, patient, study, or evidence. These checks produce diagnostics only; no split is generated.

## Dataset adapters

The adapter reads `docs/target_universe/clinical_four_indication_draft_v3.csv` and maps:

- NSCLC → GSE131907
- HCC → GSE156625
- PDAC → GSE205013
- HNSCC → GSE164690

It preserves target pairs and source metadata. Legacy stage rank/status remain metadata only and are never translated into labels. Candidate rows have `label_value=None`, `provenance_status=UNVERIFIED`, and `PENDING_REVIEW`, unless the source curation explicitly excludes the candidate; that case is `REJECTED` with an exclusion reason explicitly saying it is not a negative clinical label. Missing source rows/files return `BLOCKED`. Dataset and indication identity are checked against the adapter map.

Read-only adapter inspection of the current table produced:

| Indication | Dataset | Candidate rows | Adapter status |
|---|---|---:|---|
| NSCLC | GSE131907 | 15 | PENDING_REVIEW |
| HCC | GSE156625 | 6 | PENDING_REVIEW |
| PDAC | GSE205013 | 3 | PENDING_REVIEW |
| HNSCC | GSE164690 | 4 | PENDING_REVIEW |

These are source-record candidates, not validated labels. All candidate label values remain null.

## Files created or modified

New implementation files:

- `ml/labels/__init__.py`
- `ml/labels/schema.py`
- `ml/labels/provenance.py`
- `ml/labels/comparisons.py`
- `ml/labels/independence.py`
- `ml/labels/adapters.py`

New synthetic unit tests:

- `tests/ml/labels/test_schema_provenance.py`
- `tests/ml/labels/test_comparisons_independence.py`
- `tests/ml/labels/test_adapters.py`

No existing tracked project files were edited for this task. The repository already contained unrelated modified and untracked files; they were preserved. In particular, pre-existing changes include backend dataset metadata, reports, demo files, and RAG files. Git status showed branch `main` behind `origin/main` by 13 commits; no Git synchronization or mutation was performed.

## Tests and validation

Completed successfully:

- `python -m pytest tests\ml\labels -q` — **18 passed**.
- `python -m pytest tests\ml\test_nsclc_pairwise_dataset.py -q` — **10 passed**.
- Read-only adapter inspection via `python -c ... adapt_all_datasets()` — returned the four candidate counts shown above; no records were written.
- `git diff --check` — exit code 0. Git emitted a line-ending warning for the pre-existing `docs/feature_availability_matrix.csv` (LF will be replaced by CRLF the next time Git touches it); that file was not changed by this task.

Synthetic CSV fixtures exist only in pytest temporary storage and are not part of a scientific dataset or training artifact. No XGBoost training, predictions, feature generation, preprocessing, clustering, database operation, or Docker operation was run.

## Existing labels and artifacts

Existing clinical curation rows, pairwise tables, feature stores, model artifacts, and readiness gates were not edited or overwritten. No database records or Docker volumes were touched. No commit or push was performed.

## Remaining scientific validation requirements

Before any candidate may become an accepted label, scientific owners still need to define and approve endpoint semantics, verify primary-source evidence and dates, adjudicate conflicting evidence, confirm program identity and target-pair identity, establish dataset/indication mapping, and provide patient/study grouping where supported. Evidence quality must be assessed with a justified rubric. Pairwise comparison groups and the evaluation design require separate scientific review.

The current endpoint registry is intentionally empty/unapproved unless supplied explicitly by a caller. The validators do not infer endpoints from legacy clinical stage fields or molecular expression. The adapters preserve source-record candidates only; they do not establish efficacy, treatment outcomes, independent patients, or negative examples.

## Readiness conclusion

The implementation is ready to support controlled real-label curation as a validation layer, provided an independently reviewed endpoint registry and source evidence are supplied. It is not evidence that any current label is scientifically accepted, that a pairwise training dataset exists, or that model training is permitted.
