# BSPAI Feature Manifest — 11-feature schema (source of truth: `feature_engineering/`)

 reference methodology: Zhang et al. 2024 (`paper.txt`, `BiSpec_Pairwise.pdf`).
 Expression inputs are log-normalized counts unless stated; threshold `T`
 defaults to `0.0` (`ml/config.py:DEFAULT_EXPR_THRESHOLD`; paper does not
 publish `T` — recorded deviation).

| # | Name | Definition | Units / range | Required inputs | Missing policy |
|---|---|---|---|---|---|
| 1 | `target_activity_1` | Mean expression of target 1 in top expressing cell pops (`target_activity.mean_expression`) | log-counts, `[0, inf)` | expr vector target 1 | NaN |
| 2 | `target_activity_2` | Same for target 2 | log-counts, `[0, inf)` | expr vector target 2 | NaN |
| 3 | `single_ratio_max` | Max of the two single-positive proportions `P_gene = mean(I(expr>T))` | fraction, `[0, 1]` | expr vectors, T | NaN |
| 4 | `single_ratio_min` | Min of the two single-positive proportions | fraction, `[0, 1]` | expr vectors, T | NaN |
| 5 | `double_positive` | `P_g1,g2 = mean(I(e1>T) & I(e2>T))` (`double_positive_proportion`) | fraction, `[0, 1]` | expr vectors, T | NaN |
| 6 | `safety_score` | `dx*dy/(dx+dy)`, `d = expr_tumor - expr_normal` per target (`safety.safety_score`, verbatim paper) | log-count diff, `(-inf, inf)` | tumor + adjacent-normal means per target | NaN; `0.0` if `dx+dy==0` |
| 7 | `pathway_similarity` | Jaccard of the supplied pathway membership resource (`pathway.pathway_features`) | `[0, 1]` | loaded pathway membership map (GMT/CSV) | fallback `0.0` only with explicit unavailable-source provenance; not evidence of no overlap |
| 8 | `pathway_shared_count` | Count of shared pathways in the supplied resource | count, `[0, inf)` | same map | fallback `0.0` only with explicit unavailable-source provenance |
| 9 | `gene_embedding_similarity` | `1/(1+d)` over Gene2Vec vectors (Du et al. 2019, `dim_200_iter_9`, manifest + SHA pinned) | `(0, 1]` | embedding dict | NaN (missing gene; former-symbol aliases VSIR/NECTIN4/MS4A1 per manifest) |
| 10 | `gene_embedding_distance` | Euclidean `d(x,y)` | `[0, inf)` | same | NaN |
| 11 | `pearson_correlation` | Pearson `r` across single cells (`correlation.pearson_correlation`) | `[-1, 1]` | expr vectors (≥3 cells) | NaN (<3 cells); `0.0` if zero variance |

Grouped cell-type expression (paper method): activity/positive/double-positive
features are computed within the top-2 expressing populations
(`target_activity.top_expressing_populations`, `celltype_activity`), selected
per target pair from the dataset's cell-type obs column — not whole-matrix.
`feature_builder.build_features()` takes caller-sliced vectors; the offline
store script (`feature_engineering/build_feature_store.py`) performs the
grouped slicing with provenance recorded per row.

Store rows (including the indication-specific stores): pair IDs, tumor type,
all 11 values, source dataset ID, generator version, provenance (cell
populations, T, embedding/pathway versions), and missing-feature status. NaN
stays NaN in stores. Current ML inference and primary pairwise training reject
non-finite features; baseline fitting and scoring also reject them. There is no
automatic missing-value imputation in these current paths. The archived
2026-10 pilot evaluator did convert missing values to zero; that historical
method is documented in `docs/pilot_v3_reconciliation.md` and is not current
behavior. Backends report `feature_status: incomplete` for missing keys (see
`docs/api/api.md`).

## Pathway source scope

The feature formula is generic over the pathway sets supplied to the GMT
loader. The feature-store CLI currently accepts one GMT file. Existing stores
record `data/pathways/kegg_hsa_universe.gmt`, so their recorded source is KEGG
only. There is no configured GO GMT resource or GO-specific adapter in the
current build. A zero overlap from a loaded GMT is distinct from the fallback
zero used when the resource is unavailable; the builder records source status,
pathway count, and SHA-256 for newly generated stores.
