# Feature-store integrity and provenance review

**Reviewed 2026-12-04. Existing feature JSON files were read only.**

## HCC — GSE156625

The current canonical preprocessing artifact is
`data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad`. Its
run log records raw-count reconstruction followed by the canonical filter,
normalization, HVG, and PCA steps. It contains 73,589 cells, 2,000 HVGs with
Ensembl identifiers, and no `louvain` observation column. It is authoritative
for the current canonical preprocessing run, but it is not a drop-in input for
the existing feature store.

The existing store records `data/processed/hcc_logcounts.h5ad`, generated as
`build_feature_store/1.0`, with `louvain` populations. The matrix is present;
its `uns["bspai_hcc_feat"]` records that it derives from `data/processed/hcc.h5ad`
using the author's raw log-scale slot and retains `louvain` and
`NormalvsTumor` metadata. It is a legacy feature-source artifact distinct from
the current canonical artifact. The store was not replaced.

Read-only reproduction against `hcc_logcounts.h5ad`, its `louvain` labels, the
recorded KEGG GMT, and Gene2Vec matched all **99/99 stored values** across the
nine pairs and eleven features (numeric comparison `rtol=1e-10`,
`atol=1e-12`). The safety values specifically reproduce when tumor cells are
`NormalvsTumor=T` (57,254 cells) and normal cells are `N` (16,335 cells).
The existing store's `normal_split: computed` did not state this selector; the
read-only reproduction establishes it from the source metadata and saved
values. This confirms the legacy numeric lineage, not the biological meaning
of its unannotated `louvain` populations. HCC feature rows remain
`review_required` until those cluster labels receive a verified biological
interpretation.

## HNSCC — GSE164690

`hnscc_leiden.h5ad` has only `sample` and `leiden` observation columns; the
companion cell map contains cell ID, Leiden ID, and sample ID. The QC report
states that Leiden values are cluster IDs and that no cluster-to-cell-type
source exists in the repository. `sample` values are GSM identifiers; the
available matrix does not include a verified PBL/fraction annotation or a
documented exclusion mask. The input includes 51 samples, and the dataset
inventory describes matched PBL fractions.

The builder therefore marks the population annotation as review-required and
PBL exclusion as unverified. It does not infer cell types from cluster
numbers, infer PBL absence, or exclude any cells without explicit metadata.
All nine current HNSCC rows still lack `safety_score`; no PBL values are used
as normal head-and-neck tissue.

## Safety-reference validation

The feature builder now requires separate normal and tumor observation
selectors and an explicit adjacent/matched tissue reference type and source
before calculating safety. Unspecified reference data remain unavailable.
Missing numeric means remain unavailable; nonnumeric or infinite means are
invalid. PBL/peripheral-blood selectors are rejected, and selector values must
match nonempty, disjoint cell groups. No existing feature store was rebuilt.

## Pathway sources

`pathway.py` loads generic GMT files; the build CLI accepts one resource at a
time. The existing stores record only
`data/pathways/kegg_hsa_universe.gmt`. No GO resource is configured. New stores
record whether the pathway source was loaded, its path, format, number of sets
and genes, and SHA-256. If no source is supplied, the fallback zeros are
marked unavailable and the two pathway features remain incomplete for
backend readiness; a zero from a loaded source remains a valid zero-overlap
value.
