# Task 10D.87 — HNSCC Biological Validation Criteria v1

## Scope

Assess only the existing 27 computational clusters in data/processed/hnscc.h5ad and their matched existing label table. Do not recluster, transfer labels, change Leiden values, or alter dataset readiness. This is a first-pass marker plausibility screen, not independent validation or a clinical analysis.

## Expression rules

1. Use only the canonical 143,441 × 2,000 AnnData X representation in this screen.
2. Treat X as gene-wise scaled log1p signal based on artifact values, object metadata, sidecar and preprocessing implementation. It is not raw count data.
3. Do not calculate percent positive or detection rates from X. The matrix contains negative values and no exact zeros after scaling.
4. Summarize each present panel gene by cluster mean and SD. Interpret only as relative scaled signal; do not use p-values or claim differential expression.
5. Mark genes absent from the 2,000-HVG matrix as unavailable. Do not reconstruct them from a different artifact in this task.
6. Keep raw count artifacts read-only and separate. No raw-count reconstruction or feature regeneration was performed.

## Cluster classification rubric

The following are conservative, operational review rules for this initial screen; they are not validated universal statistical cutoffs.

- **Supported — broad lineage only:** at least two concordant, present markers from a broad-lineage panel show a coherent relative signal; the source fraction is compatible with that broad lineage; the pattern is represented in at least three study-coded HN case groups; and no major competing lineage module invalidates the broad interpretation. This status does not identify a fine subtype or malignancy.
- **Partially supported:** a plausible broad-lineage pattern exists, but key markers are absent, marker specificity overlaps, source fractions or case composition are mixed/concentrated, or subtype interpretation is unresolved.
- **Ambiguous:** available marker modules conflict or no single broad lineage pattern can be distinguished from other represented patterns.
- **Not assessable:** the retained gene set lacks essential markers or the cluster is too small for a defensible marker summary.
- **Unsupported:** direct evidence contradicts the proposed broad identity. None of the 27 clusters was placed in this category.

The marker modules were specified before cluster interpretation in task outputs. Material representation of a cluster in a source fraction that conflicts with its proposed lineage moves that finding to Partially supported; clusters 4 and 6 are treated this way due to CD45-negative representation. There is no validated numeric fraction cutoff. The thresholds above are descriptive screening rules, not significance thresholds. No inferential tests were used.

## Sample, fraction and independence rules

- Reconcile library IDs to GEO GSM and HN case labels using data/hnscc_geo_fraction_manifest.csv.
- Count each HN case label once for case-group breadth. Treat 51 libraries as repeated source fractions, not 51 independent patients.
- PBL is blood. It is not a normal head-and-neck reference.
- CD45-positive and CD45-negative are source sorting fractions. They do not assign a fine cell identity.
- CD45-negative specimens are tumor-derived according to the study and are not healthy normal tissue.
- Flag cluster concentration in one sample/case; do not infer that such a cluster is a technical artifact.
- Do not use sample/fraction concentration alone as biological validation.

## Evidence boundaries

- Existing computational clustering status remains validated_computational as documented by the sidecar; this task does not rerun or upgrade it.
- Marker concordance is a biological plausibility screen, not independent dataset validation.
- Do not call epithelial clusters malignant without orthogonal evidence such as validated CNV/genotype/pathology or author annotation tied to the same cells.
- Do not resolve T versus NK, CD4/CD8 subtype, dendritic subtype, macrophage state, pericyte versus myofibroblast, or Treg identity when key markers are unavailable or overlapping.
- Do not infer cell doublets from mixed cluster-mean expression; cell-level evidence would be required.
- No cluster label is an efficacy, target-pair, protein, safety, or clinical label.

## Review requirement

A qualified HNSCC biologist, tumor immunologist and single-cell/computational biology reviewer must review the marker panel, criteria, source crosswalk, expression-scale caveats and all cluster findings. Until a verifiable expert assessment is supplied, status remains HUMAN SCIENTIFIC REVIEW PENDING.
