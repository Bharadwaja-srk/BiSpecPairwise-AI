# Task 10D.114 — NSCLC patient-level evidence pipeline

Read-only analysis of GSE131907 local artifacts for the NSCLC biological-validation
review. Nothing here changes cluster labels, source matrices, metadata, existing
classifications, or the authoritative decision:

> **NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED**

## Inputs

| Artifact | Use |
|---|---|
| `data/processed/nsclc.h5ad` | canonical `obs` (Sample, Sample_Origin, leiden, author labels); `X` never loaded |
| `data/processed/nsclc.stage_filtered.h5ad` | full-gene CSR `int32` UMI matrix, block-streamed for marker detection |
| `data/raw/GSE131907_Lung_Cancer_cell_annotation.txt.gz` | per-sample raw cell counts (208,506 rows) |
| `data/processed/nsclc_v2/specimen_patient_crosswalk.csv` | pre-existing 22-row crosswalk used as a consistency check |
| GEO SOFT `GSM3827114`–`GSM3827171` | official `patient id`, tumor stage, tissue-origin metadata |
| `docs/task_10d_90_nsclc_evidence_inventory.md` | reported 58/44 map and per-cluster values used for reproduction tests |

## Steps

```powershell
python scripts/task_10d_114/run_all.py          # 00-06, fetches GEO metadata
python scripts/task_10d_114/run_all.py --skip-fetch   # reuse cached GEO metadata
python scripts/task_10d_114/verify_outputs.py
python -m pytest scripts/task_10d_114/test_pipeline_outputs.py -q
```

| Script | Output |
|---|---|
| `00_inspect.py` | structural inspection, stdout only |
| `01_fetch_geo.py` | `geo_raw/GSM*.txt`, `geo_gsm_metadata.csv` |
| `02_build_crosswalk.py` | `nsclc_patient_crosswalk.csv`, `crosswalk_validation.json`; publishes to `docs/` only if all checks pass |
| `03_cluster_composition.py` | cluster × patient/sample/origin counts, `cluster_patient_summary.csv`, `consistency_vs_10d90.csv` |
| `04_patient_sensitivity.py` | `patient_sensitivity_lopo.csv`, `origin_exclusion_sensitivity.csv` + summaries |
| `05_marker_feasibility.py` | streamed detection/co-detection tables, `marker_feasibility_summary.json` |
| `06_summarize_markers.py` | top-5 markers, group presence, patient-recurrence feasibility tables |
| `verify_outputs.py` | `MANIFEST.json` with SHA-256 and invariant checks |
| `test_pipeline_outputs.py` | 11 pytest checks |

## Key design choices

- **Crosswalk only if verified.** The 58-row crosswalk is written to `docs/` only when all hard checks pass: 58 unique GSMs, exact canonical sample-set match, 44 unique GEO `patient id` values, origin match with canonical `Sample_Origin`, 22/22 agreement with the pre-existing crosswalk, and cell totals 208,505 / 208,506.
- **Explicit denominators.** Every cluster share is `cells in cluster for that patient / all cells in cluster`. Patient-concentration flag = `top_patient_share > 0.60 AND patients_with_ge20_cells < 3`.
- **Marker probe is not the panel.** `05_marker_feasibility.py` uses 27 individually named standard lineage markers, not the defective 52-declared/123-token panel. Results are descriptive detection fractions, not C1–C3 screening, not an approved panel, and not cell-identity assignment.
- **Memory safety.** The CSR matrix is streamed in 5,000-row blocks; measured peak Python allocation was ~117 MiB and runtime ~25 s, well below the earlier 1 GiB failure mode.
- **No identity or malignancy claims.** Same-study author labels are reported only as descriptive context; no cluster label, classification, or decision is changed.

## Outputs

All under `data/processed/experiments/NSCLC_task_10d_114/` plus the published
crosswalk `docs/task_10d_114_nsclc_patient_crosswalk.csv` and the report
`docs/task_10d_114_nsclc_patient_level_scientific_validation.md`.
