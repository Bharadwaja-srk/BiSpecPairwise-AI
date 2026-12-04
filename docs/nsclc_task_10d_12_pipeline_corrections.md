# NSCLC pipeline corrections — Task 10D.12

This note documents code-level safeguards added after the read-only Task 10D.11
review. No clinical CSV, AnnData file, feature store, or model artifact was
changed, and no feature store was generated.

## Implemented safeguards

- `ml/evaluation/pilot.py` uses the alphabetical uppercase canonical target
  pair as the feature-vector orientation. When a store row has its targets in
  reverse order, only `target_activity_1` and `target_activity_2` are swapped;
  order-independent features retain their values and positions.
- Attached rows retain the original clinical target order, original feature
  store target order, all source clinical-program records, and the canonical
  feature names.
- Multiple same-rank programs for one indication/pair are retained together
  as `clinical_programs` and remain one canonical target-pair group. Their
  individual program records are not counted as independent groups.
- Pairs with conflicting ranks are retained in `label_conflicts`, keep all
  program records, and are excluded from pairwise comparisons and evaluation
  folds until the outcome-label policy is reviewed. No minimum-rank selection
  is applied.
- Pairwise comparison metadata and fold plans carry the clinical source
  identifiers available in the input records (trial ID/NCT when recorded,
  otherwise the source URL). Missing IDs remain `None`.
- `ml/data/clinical_stages.py` separates the interpretation of development
  status from phase rank. `stage_to_rank` rejects mixed labels containing
  discontinuation/termination/withdrawal rather than substring-mapping
  “Phase 3 discontinued” to rank 1. Phase rank and outcome must be supplied
  and curated separately. Phase Ib/II maps to rank 2.

## Expression methodology — unresolved, no code change

The current NSCLC feature source is `data/processed/nsclc_feat.h5ad`, whose
matrix is recorded as raw UMI counts and whose observations include both
`tLung` and `nLung`. `feature_engineering/build_feature_store.py` selects
population labels, then calculates activity, positive/double-positive, and
correlation features across all matching origins. Safety means use separate
tumor and normal masks. The feature manifest describes log-normalized counts.

It is not yet established whether target activity, co-expression, and
correlation must use tumor-only cells, a tumor/normal split, or a documented
mixed reference. The appropriate expression normalization is also not
settled. Normal lung observations must not be assumed healthy solely from the
`nLung` label; their sample provenance and relationship to tumor samples need
review. Because these choices change scientific feature definitions, this
task does not alter the feature calculations or add an assumed selector.
Feature generation must remain paused until these questions are resolved and
the chosen selectors/scales have explicit validation.

## Provenance fields required for future stores

The current builder records some but not all source details. Future generated
stores should record the following as newly observed metadata, without
backfilling them into old stores as if historically captured:

| Area | Required fields |
|---|---|
| AnnData | source path, SHA-256, selected matrix/layer, expression scale |
| Cell selection | population column and values, tumor selector, normal selector, selected-cell counts, annotation source |
| Safety reference | reference type, source, matched/adjacent status, selector and counts |
| Pathways | resource ID, release/version, path and SHA-256 |
| Gene embeddings | resource ID, release/version, path and SHA-256 |
| Clinical evidence | trial/program ID, target pair, subgroup, stage, status/outcome, source URL and verification status |
| Generator | code version and feature-schema version |

For the legacy NSCLC store, the earlier read-only reproduction matched its
99/99 values when using `Sample_Origin=tLung` and `Sample_Origin=nLung` as the
safety selectors. That reproduces numeric lineage only; those selectors,
source hashes, expression scale, and biological suitability were not fully
recorded in the legacy store and are not retroactively asserted here.

## Remaining label and training limits

The current ordinal feature schema cannot represent the difference between
development phase and program outcome as separate learning targets. The
current NSCLC label file gives volrustomig for PDCD1–CTLA4 rank 4 after
discontinuation and cadonilimab plus anlotinib for the same pair rank 2. The
assembly now preserves both and excludes this pair from comparisons. A future
model schema must explicitly choose its target (for example, phase attained,
program outcome, or a carefully defined composite) before the pair is
eligible for training.

Rilvegostomig's two PDCD1–TIGIT trials remain two source records with distinct
subgroups but one target-pair group. This avoids treating two trials of the
same target pair as independent feature observations.

These corrections do not authorize an NSCLC pilot. The expression-scale and
tumor/normal methodology, outcome-label target, source-level verification,
and limited number of independent target-pair groups still require review.
