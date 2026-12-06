# Four-dataset artifact verification

Tested revision `d2c926d`. The results below describe the Cloud workspace. Other installations can hold different external files.

| Dataset | Evidence checked | Reproducibility limit |
| --- | --- | --- |
| NSCLC, GSE131907 | The legacy store reports nine complete rows. The separate v2 store records tumor and distant-normal masks, expression scale, and patient-level aggregation. | The v2 processing manifest, specimen crosswalk, and normalized expression matrix are needed for source-level checks. |
| HCC, GSE156625 | The legacy store reports nine numerically complete rows requiring provenance review. The study supports a patient-matched tumor/adjacent-tissue comparison. | Patient safety values, the specimen-to-patient crosswalk, and the v2 artifact manifest are needed to verify the descriptive endpoint. |
| HNSCC, GSE164690 | Each of nine legacy rows lacks a safety score. | Quantifying a normal-tissue comparison requires an appropriate head-and-neck tissue reference. The blood samples have a different biological role. Cell-type analyses also require verified fraction and annotation mappings. |
| PDAC, GSE205013 | Opened the actual 200,000 × 2,000 H5AD in backed mode from a sibling checkout. All cell IDs were unique. All 27 per-sample cell totals matched the processing report exactly. | The separate full-gene target-preserving output is pending. The existing checkpoint retains 22 of 64 target genes. |

The 51 metadata, feature-store integration, and provenance tests passed. A separate run explicitly selecting external-artifact tests from the expression-analysis and NSCLC pipeline suites returned 12 failures and 13 deselections. Patient-level source reproduction remains incomplete in this installation.

The four datasets currently support no validated clinical outcome prediction. See the [analysis suitability matrix](task_10d_40_analysis_suitability_matrix.md) for each supported descriptive use and its limitations.
