# Task 10D.60 — HCC On-Demand Expression and RNA Co-Detection Report

## Decision

HCC target pairs in the Target Pair Explorer now use on-demand, exact-symbol RNA measurements from the all-gene HCC raw-count artifact instead of returning `pair_measurements_unavailable` for valid pairs. The implementation returns descriptive gene-level summaries and same-cell RNA co-detection for every verified HCC pair whose exact symbols exist in the matrix. It does not substitute synonyms or other genes, and it does not produce protein co-expression, efficacy, safety, clinical, ranking, or target-approval evidence.

The 64-gene target universe remains **PROPOSED CANDIDATES — NOT APPROVED**.

## Source artifact and provenance

- Artifact: `data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad`
- Reconstruction report: `data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_reconstruction_report.json`
- Shape: 73,589 cells × 33,694 genes
- Matrix: sparse CSR, `int32` raw UMI counts, 49,790,525 nonzero entries
- SHA-256: `f3c34033738ff94b967323dfa41d00a3cf63d076c6a81265a65902dcbfc38e50`
- Metadata used: `obs.patientno`, `obs.patient_tumorsection`, `obs.NormalvsTumor`
- Gene identifiers: Ensembl IDs in `var_names`; exact gene symbols in `var.gene_symbol`
- Dataset accession: GSE156625

At request time the backend verifies the report status, artifact path, shape, and full-file SHA-256 before reading any values. It also verifies that the selected values are integer-like and non-negative and that usable cells have positive finite library sizes. A mismatch returns a provenance error instead of a measurement.

The canonical 2,000-HVG checkpoint `data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad` is intentionally **not** used for these measurements: it is scaled, retains only a subset of the draft symbols, and has no raw UMI counts. No artifact is rewritten.

## Measurement method

For each usable cell and selected gene:

```text
normalized_expression = log1p(raw_count * 10000 / total_counts_across_all_genes)
```

- Tumor mean for a `patientno`: arithmetic mean of `normalized_expression` over that patient's usable cells with `NormalvsTumor = T`.
- Reference mean for a `patientno`: arithmetic mean over that patient's usable cells with `NormalvsTumor = N`.
- Tumor − reference: difference of the two patient-group means.
- Same-cell RNA co-detection: within a patient's usable tumor cells,

```text
co_detection_fraction = cells with raw_count_gene1 > 0 and raw_count_gene2 > 0
                        / usable tumor cells
```

- Detection threshold is zero raw UMIs. Fractions are cell-level; tumor/reference means are patient-group arithmetic means of cell-level values.
- Missing values are not imputed and are never replaced with zero.

Reads are bounded to 4,096-cell chunks so the backed sparse matrix is not fully materialized.

## Verified example calculation

Pair CTLA4 + CD274, patient group P1 (recomputed from the raw artifact and matched to the existing persisted values):

| Quantity | Value |
| --- | --- |
| CTLA4 tumor mean (log1p, 10,000-normalized) | `0.10472583238077406` |
| CD274 tumor mean (log1p, 10,000-normalized) | `0.012606081845603209` |
| Same-cell co-detection fraction | `0.0014312977099236641` (≈0.1431%) |

A small synthetic matrix fixture in the backend tests independently verifies the means and co-detection formula.

## Coverage and error behavior

- Exact candidate coverage: 62 of 64 draft symbols are present in `var.gene_symbol`.
- Absent symbols: `VSIR` and `NECTIN4`. Former symbols `C10ORF54` and `PVRL4` are **not** substituted.
- One or both requested symbols absent → HTTP 422 `gene_not_available`, naming every missing symbol and stating that no synonym or other gene was substituted.
- A symbol mapping to multiple features → HTTP 422 `gene_ambiguous`, with no feature selected.
- Identical gene selected twice → HTTP 422 `invalid_target_pair`.
- Artifact/hash/shape mismatch → HTTP 503 provenance or artifact error.
- Unknown or unsupported pairs do not fall back to computed values.
- Dataset switching keeps HCC, PDAC, HNSCC, and NSCLC routing separate. NSCLC/PDAC/HNSCC behavior is unchanged by the HCC path.

Observation scope: 14 source patient groups, 57 of 58 source specimens used, and healthy donor HN1 excluded because it has no matched tumor/reference pair.

## Frontend behavior

The Target Pair Explorer result now shows:

- Gene 1 and Gene 2 summaries with group-mean range, reference range, tumor − reference range, and expression unit.
- Pair-level same-cell RNA co-detection range, percent, and per-group records.
- Source observation counts and types (patient groups, specimens/GEO records, cell counts).
- Artifact, reconstruction report, gene-mapping, normalization, and measurement-level provenance.
- Explicit missing-measurement alerts that state values are not imputed.
- Limitations and the unapproved draft-candidate status.

The page calls only `POST /api/expression-analysis`; it does not call ML prediction or ranking endpoints.

## Files touched for this HCC work

Backend:

- `backend/app/services/expression_analysis.py` — HCC artifact verification, metadata validation, exact-symbol resolution, chunked on-demand calculation, co-detection, provenance, limitations, and HCC gene-coverage support.
- `backend/app/schemas/expression_analysis.py` — optional group-level fields and the gene-coverage response model.
- `backend/tests/test_expression_analysis.py` — HCC present/missing/duplicate cases, provenance failures, dataset routing, coverage, small known-matrix calculations, and unchanged PDAC/HNSCC/NSCLC behavior.

Frontend:

- `frontend/src/pages/ExpressionAnalysis.tsx` — gene summaries, co-detection, observation levels, missing-data alert, provenance, limitations, and label pluralization.
- `frontend/src/pages/ExpressionAnalysis.render.test.mjs` — HCC rendering and missing-data regression tests.
- `frontend/src/services/api.ts` — HCC gene-coverage request and response typing.
- `frontend/src/services/api.test.ts` — HCC coverage, dataset-switch, and no-ML tests.

Documentation:

- `docs/task_10d_60_hcc_on_demand_expression_measurement_report.md` (this file)

## Verification run

| Check | Result |
| --- | --- |
| Backend focused tests (non-external) | 14 passed, 11 deselected |
| Backend focused tests (`external_artifact`) | 11 passed, 14 deselected (≈125 s) |
| Frontend API tests | 30 passed |
| Frontend UI render tests | 18 passed |
| Frontend lint | passed (no output) |
| Frontend production build | passed; existing >500 kB chunk-size warning only |

The backend tests cover both genes present, one missing, both missing, duplicate selection, dataset switching, the correct HCC artifact and identifiers, small known-matrix calculations, and absence of fallback. NSCLC/PDAC/HNSCC tests remain green.

## Limitations and non-claims

- HCC remains `REVIEW_REQUIRED`. Patient and specimen labels are retained; they are not independently validated patients or malignant-cell masks.
- Tumor summaries use all cells in source-labeled tumor specimens; no cell-lineage selection is applied.
- Tumor and reference means are descriptive arithmetic means of cell-level RNA values, not differential-expression tests, per-cell distributions, or clinical measurements.
- RNA co-detection is same-cell transcript detection only. It is not protein co-expression, physical interaction, antibody engagement, efficacy, safety, or therapeutic-window evidence.
- Symbol availability does not establish nonzero expression in every specimen or biological relevance.
- Draft candidate symbols and pairs remain **PROPOSED CANDIDATES — NOT APPROVED**.
- No model training, pairwise ranking, clinical labels, fabricated values, or target approval is introduced.

## Deployment requirement

The running containers do not automatically pick up these changes:

- Rebuild and redeploy the backend image so the new measurement and coverage code is active.
- Rebuild and redeploy the frontend image so the new result presentation and API types are served.
- Confirm the HCC artifact and reconstruction report exist at the configured paths inside the backend container.
- No dataset, database, or Docker volume was modified; nothing was committed or pushed.
