# Task 10D.89 — NSCLC Reviewer Response Template

**Role:** Authoritative **operative blank reviewer response template** (use with `docs/task_10d_92_nsclc_human_review_questionnaire_v2.md` and `docs/task_10d_92_nsclc_human_review_addendum_v1.md`).  
**Status:** Blank template for an actual qualified human reviewer. **HUMAN SCIENTIFIC REVIEW PENDING.** No reviewer identity, response, or approval has been prefilled. AI-assisted assessments (`Task 10D.98`, `Task 10D.107`, `Task 10D.110`, `Task 10D.111`) are documentation audits only and do not substitute for qualified human scientific review.

## Reviewer information

- Reviewer name (optional until formally supplied): ____________________________________
- Institutional affiliation: ____________________________________
- Relevant qualifications and expertise: ____________________________________
- Review date (YYYY-MM-DD): ____________________________________
- Documents and artifacts reviewed: ____________________________________
- Conflicts of interest or relevant relationships: ____________________________________

## Scope of review

Please indicate the evidence you reviewed and any access limitations. This package reports 208,505 cells, 2,000 HVGs (`nsclc.h5ad`), 58 `Sample` groups, and 29 computational clusters for GSE131907 (plus pre-existing full-gene UMI matrices documented in the Task 10D.92 addendum). Marker screening was not run, all 29 clusters were recorded as not assessable for marker-based validation, the marker inventory is inconsistent (52 declared vs 123 tokens), the persisted patient crosswalk covers only 22/58 samples (58/44 GEO-derived only in Task 10D.90 report, not persisted), pairwise outcome labels are absent (`0` accepted labels / no approved scientific endpoint), and independent-reference comparison has not been completed. Validation criteria C1–C8 are therefore not satisfied: all 123 marker-screen rows remain `NOT_RUN`, C4 (patient recurrence) and C7 (independent-reference concordance) are unassessable, and no cluster has marker-based support.

- Scope actually reviewed: ____________________________________
- Materials unavailable or not inspected: ____________________________________
- Review limitations: ____________________________________

## Itemized Questionnaire v2 Responses (Items 1–11)

For each item in `docs/task_10d_92_nsclc_human_review_questionnaire_v2.md`, independently select **one** unchecked option (`Cannot assess — insufficient evidence` is always valid), provide your written rationale/evidence, confidence (`Low / Moderate / High`), and recommended follow-up:

### Item 1 — Expression artifact and provenance
- [ ] Supported  [ ] Partially supported  [ ] Not supported  [ ] Cannot assess — insufficient evidence
- Evidence and rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

### Item 2 — Processed UMI counts versus raw reads
- [ ] Supported  [ ] Partially supported  [ ] Not supported  [ ] Cannot assess — insufficient evidence
- Evidence and rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

### Item 3 — Marker-panel defects and re-curation
- [ ] Supported  [ ] Partially supported  [ ] Not supported  [ ] Cannot assess — insufficient evidence
- Evidence and rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

### Item 4 — Gene coverage versus marker evidence
- [ ] Supported  [ ] Partially supported  [ ] Not supported  [ ] Cannot assess — insufficient evidence
- Evidence and rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

### Item 5 — Patient mapping and repeated samples
- [ ] Supported  [ ] Partially supported  [ ] Not supported  [ ] Cannot assess — insufficient evidence
- Evidence and rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

### Item 6 — Patient concentration and C4
- [ ] Supported  [ ] Partially supported  [ ] Not supported  [ ] Cannot assess — insufficient evidence
- Evidence and rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

### Item 7 — Tissue origin and patient effects
- [ ] Supported  [ ] Partially supported  [ ] Not supported  [ ] Cannot assess — insufficient evidence
- Evidence and rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

### Item 8 — Marker screen and cluster-level claims
- [ ] Supported  [ ] Partially supported  [ ] Not supported  [ ] Cannot assess — insufficient evidence
- Evidence and rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

### Item 9 — Independent reference / C7
- [ ] Supported  [ ] Partially supported  [ ] Not supported  [ ] Cannot assess — insufficient evidence
- Evidence and rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

### Item 10 — Provenance correction
- [ ] Supported  [ ] Partially supported  [ ] Not supported  [ ] Cannot assess — insufficient evidence
- Evidence and rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

### Item 11 — Overall decision and additional work
- [ ] Supported  [ ] Partially supported  [ ] Not supported  [ ] Cannot assess — insufficient evidence
- Evidence and rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

## Overall assessment

- Overall assessment of the evidence and its interpretation: ____________________________________
- Are the claims appropriately bounded by the available evidence? Yes / Partly / No / Cannot assess
- Rationale and supporting evidence: ____________________________________
- Confidence: Low / Moderate / High

## Cluster-level comments

Do not infer identity from cluster number. If commenting on a cluster, identify the evidence source and distinguish computational, same-study annotation, marker, and independent-reference evidence.

| Cluster(s) or group | Assessment | Evidence and rationale | Confidence | Recommended follow-up |
|---|---|---|---|---|
|  |  |  |  |  |
|  |  |  |  |  |
|  |  |  |  |  |

## Methodological concerns and additional evidence

- Marker panel and coverage concerns: ____________________________________
- Expression input / reconstruction concerns: ____________________________________
- Patient, sample, tissue, or batch concerns: ____________________________________
- Computational stability or clustering concerns: ____________________________________
- Independent-reference requirements: ____________________________________
- Additional evidence or analyses required: ____________________________________

## Final recommendation

Select one or more as appropriate and explain:

- [ ] Supports limited broad-lineage interpretation
- [ ] Supports only computational findings
- [ ] Biological evidence insufficient
- [ ] Major additional work required
- [ ] Cannot assess / insufficient evidence
- [ ] Other (explain): ____________________________________

Explanation: ______________________________________________________________________

## Reviewer confirmation

- Reviewer signature or confirmation, if applicable: ____________________________________
- Date: ____________________________________

This template does not constitute a review until completed by the reviewer. Reviewer identity, qualifications, affiliation, conflicts, response, date, and signature must not be fabricated or inferred.
