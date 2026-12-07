# Task 10D.96 — HNSCC Human Review Package Independent Audit

**Audit date:** 2026-12-07
**Scope:** Documentation and artifact consistency only
**Verdict:** **PASS WITH MINOR CORRECTIONS**

## 1. Audit scope and method

I independently checked the three Task 10D.95 documents against the five Task 10D.87 source reports and the versioned HNSCC cluster-assessment, marker-summary, clustering-provenance, and fraction-manifest artifacts. The review was read-only. No biological analysis was repeated, and no source documents, datasets, matrices, metadata, labels, or decisions were changed. No external sources were newly retrieved; source traceability was checked against the references and paths recorded in Task 10D.87.

## 2. Documents and completeness

All three requested documents exist and are readable:

- `docs/task_10d_95_hnscc_human_review_readiness.md`
- `docs/task_10d_95_hnscc_human_review_questionnaire.md`
- `docs/task_10d_95_hnscc_reviewer_response_template.md`

The readiness document explains that the package prepares existing evidence for expert review and does not itself validate biology or represent a human review. The questionnaire has 11 numbered items covering the requested limitations. The response template provides reviewer identity, affiliation, qualifications, date, reviewed materials, conflicts, scope, overall and cluster-level assessment, evidence, confidence, follow-up, recommendation, and confirmation fields.

## 3. Consistency with Task 10D.87

The classifications were checked against `data/processed/experiments/hnscc_biological_validation_v1/hnscc_cluster_assessment.csv` (27 rows):

| Assessment | Clusters | Count | Audit |
|---|---|---:|---|
| Supported — broad lineage only | 2, 8, 11, 13, 15, 25 | 6 | Matches |
| Partially supported | 1, 3, 4, 5, 6, 7, 12, 14, 17, 18, 19, 21, 22, 24 | 14 | Matches |
| Ambiguous | 0, 9, 16, 20 | 4 | Matches |
| Not assessable | 10, 23, 26 | 3 | Matches |
| Unsupported | None assigned | 0 | Matches Task 10D.87 |

The total is 27. The package explicitly says these results do not establish a validated 27-cell-type taxonomy. It retains “PARTIALLY BIOLOGICALLY SUPPORTED — broad-lineage marker support only” and “HUMAN SCIENTIFIC REVIEW PENDING.” No human review or independent biological validation is represented as completed.

## 4. Questionnaire audit

All 11 items are present, and each has a response field with the options Supported, Partially supported, Not supported, and Cannot assess — insufficient evidence. The associated rationale, confidence, and follow-up fields are blank. The questions address:

1. Broad-lineage interpretation.
2. Marker-panel appropriateness.
3. Missing pan-T and CD4 markers.
4. Scaled signal summaries versus detection evidence.
5. PBL and tumor-derived fractions.
6. GEO/local cell-count discrepancy.
7. Case-group breadth and replication.
8. Cluster-level conclusions.
9. Independent references and participant overlap.
10. Malignancy and normal-tissue claims.
11. Overall caution and additional evidence.

Most wording is open-ended and permits downgrading, disagreement, or inability to assess. One minor wording concern is listed in Section 8. No question asserts a cluster identity as established or equates clustering with biological validation.

## 5. Reviewer identity and response fields

The reviewer name, affiliation, expertise, review date, reviewed-document list, conflicts, scope, conclusions, confidence, rationale, cluster comments, follow-up, recommendation, and signature/confirmation are unfilled. Recommendation checkboxes are unchecked. No reviewer identity, qualification, response, or approval has been fabricated. The readiness document states that human review remains pending.

## 6. Critical limitation checks

| Topic | Task 10D.87 evidence | Task 10D.95 package | Result |
|---|---|---|---|
| Fraction composition | 37,782 PBL; 63,202 tumor-derived CD45+; 42,457 tumor-derived CD45− cells | Same counts and distinctions | Consistent |
| PBL interpretation | Peripheral blood; not healthy head-and-neck tissue | Explicitly not a normal head-and-neck reference | Preserved |
| CD45− interpretation | Tumor-derived non-immune fraction; not synonymous with malignant epithelium | Explicitly not treated as proof of malignancy | Preserved |
| Marker coverage | 47 of 73 markers present; 26 absent | Same counts | Consistent |
| Pan-T genes | CD3D, CD3E, TRAC, CD2 absent | All four named as missing | Preserved |
| Marker summaries | Cluster means/SD of scaled log1p signal; no detection percentages | No detection or positive-cell rate is claimed | Preserved |
| Cell counts | GEO 134,606; canonical local 143,441; discrepancy unresolved | Same values and explicitly unresolved | Consistent |
| Independent reference | GSE103322 and GSE172577 candidates not compared; participant overlap unverified | Described as candidates only; no independent validation claimed | Preserved |
| Human review | Pending in Task 10D.87 | Pending in all relevant package statements | Preserved |

The fraction counts and manifest breadth were also checked against `data/hnscc_geo_fraction_manifest.csv` (51 library records, 18 study-coded case groups: PBL 18, CD45+ 18, CD45− 15). The marker summary contains 1,971 rows, 73 unique panel genes and 27 cluster IDs; 47 genes are present and 26 unavailable. Each of CD3D, CD3E, TRAC, and CD2 is marked unavailable. These checks agree with the package and Task 10D.87.

## 7. Traceability and wording

The readiness document points reviewers to the five Task 10D.87 reports, clustering sidecar and assignments, cluster assessment and marker summary CSVs, source-fraction manifest, QC records, and canonical/count AnnData artifacts. It describes independent references as candidates and cites the Task 10D.87 source documentation rather than claiming new validation. The important numbers and interpretations sampled in this audit agree with those records.

No conflicting counts, missing questionnaire items, prefilled human responses, or overstatement of a complete cell-type taxonomy were found. The most material scientific qualifications—PBL versus tumor tissue, CD45− versus malignant identity, marker-scale limits, missing pan-T genes, the unresolved cell count, and lack of completed independent comparison—are retained.

## 8. Issue found and proposed correction

**Severity: Minor wording issue; does not invalidate package contents.**

Questionnaire item 5 says: “Confirm that PBL is peripheral blood rather than normal head-and-neck tissue, and that CD45− is not equivalent to malignant epithelium.” Although these interpretations are supported by the Task 10D.87 source mapping, “Confirm” frames the answer toward agreement. To keep the review maximally neutral, consider replacing it with:

> “Does the source evidence support describing PBL as peripheral blood rather than normal head-and-neck tissue, and CD45− as a tumor-derived non-immune fraction rather than as an automatic malignant-epithelial label? If you disagree, cite the evidence and explain the alternative interpretation.”

No Task 10D.95 document was edited. The correction is proposed for the package owner to approve or apply separately.

## 9. Final audit verdict

**PASS WITH MINOR CORRECTIONS.** The package is complete and materially consistent with Task 10D.87 and is suitable to send to a qualified human reviewer with its stated limitations. The neutral rephrasing above is recommended before distribution. This verdict means documentation readiness only; it is not scientific validation, human review, or approval of any cluster identity.

## 10. Files inspected and validation

Task 10D.95 documents:

- `docs/task_10d_95_hnscc_human_review_readiness.md`
- `docs/task_10d_95_hnscc_human_review_questionnaire.md`
- `docs/task_10d_95_hnscc_reviewer_response_template.md`

Task 10D.87 baseline and supporting artifacts:

- `docs/task_10d_87_hnscc_initial_biological_validation_report.md`
- `docs/task_10d_87_hnscc_marker_panel_v1.md`
- `docs/task_10d_87_hnscc_validation_criteria_v1.md`
- `docs/task_10d_87_hnscc_metadata_completeness.md`
- `docs/task_10d_87_hnscc_evidence_provenance_inventory.md`
- `data/processed/experiments/hnscc_biological_validation_v1/hnscc_cluster_assessment.csv`
- `data/processed/experiments/hnscc_biological_validation_v1/hnscc_marker_summary_v1.csv`
- `data/processed/experiments/clustering_v1/hnscc_clustering_v1.json`
- `data/hnscc_geo_fraction_manifest.csv`

No tests were run; this was a documentation-only audit. No source data, matrices, metadata, cluster labels, or Task 10D.87 decisions were changed. No commit or push was performed.
Git validation note: `git diff --check` and read-only `git status` were attempted against the project path, but Git returned `fatal: cannot change to 'C:\Users\Bharadwaja\OneDrive\Desktop\BiSpecPairwise AI main': Permission denied` (exit code 128). Therefore a repository-level diff check could not be completed. No Git mutation command was run.