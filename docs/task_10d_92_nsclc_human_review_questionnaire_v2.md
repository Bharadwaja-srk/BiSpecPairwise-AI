# Task 10D.92 — NSCLC Human Scientific Review Questionnaire v2

**Role:** Authoritative operative NSCLC review questionnaire (supersedes `docs/task_10d_89_nsclc_human_review_questionnaire.md`).  
**Use with:** `docs/task_10d_92_nsclc_human_review_addendum_v1.md` (including §10 reading order and §11 consolidated limitations), `docs/task_10d_98_nsclc_remaining_evidence_gap_assessment.md`, `docs/task_10d_107_nsclc_scientific_evidence_reassessment.md`, and the operative blank `docs/task_10d_89_nsclc_reviewer_response_template.md`.  
**Current decision (unchanged):** NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED.  
**Review status (unchanged):** HUMAN SCIENTIFIC REVIEW PENDING.

This questionnaire is for an actual qualified human reviewer. Any cited AI-assisted reassessments (`Task 10D.98`, `Task 10D.107`, `Task 10D.110`, `Task 10D.111`) are documentation/evidence audits only and do **not** constitute qualified human scientific review or validation. No qualified human review has yet been completed. Evaluate all evidence independently without assuming any cluster identity or outcome; for every item, **Cannot assess — insufficient evidence** is a fully valid response.

Task 10D.88A reports **zero accepted clinical/experimental outcome labels and zero valid pairwise comparison rows**. Do not use the recovered expression matrices, clustering, or this questionnaire to imply training eligibility; supervised pairwise training remains paused.

For each question, select: **Supported / Partially supported / Not supported / Cannot assess — insufficient evidence**, and provide the rationale, confidence, and recommended follow-up.

## 1. Expression artifact and provenance

Task 10D.92 reports existing full-gene H5AD matrices (`nsclc_raw.h5ad`, 208,506 × 29,634 CSR `int32`; `nsclc.stage_filtered.h5ad`, 208,505 × 27,578 CSR `int32`) and a 2,000-HVG normalized/scaled canonical artifact. Do these data and provenance records support a future marker-expression analysis? What additional checks are essential before use, such as artifact hashes, full-value validation, normalization definition, and reproducible source-to-cell mapping?

- Response: ____________________________________
- Evidence/rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

## 2. Processed UMI counts versus raw reads

Is the package's distinction clear that the local full-gene matrices contain processed raw UMI counts, while raw sequencing reads are a separate controlled-access data type? Is that distinction sufficient for the proposed biological review?

- Response: ____________________________________
- Evidence/rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

## 3. Marker-panel defects and re-curation

The historical panel declares 52 markers, but the audited tables contain 122 distinct Section 2 tokens and 123 distinct tokens including the ambiguity table; the file also contains literal `\n` sequences, invalid/misdescribed symbols, and incorrect Ensembl IDs. What should be retained, removed, corrected, or supported with new sources? Is the panel suitable for screening before such review?

- Response: ____________________________________
- Evidence/rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

## 4. Gene coverage versus marker evidence

Coverage is reported as 121/122 tokens in the raw H5AD, 120/122 in the filtered H5AD, and 83/122 in the canonical HVG matrix. Does this support only technical gene availability, as stated, or any stronger conclusion? Which genes or aliases require explicit mapping decisions?

- Response: ____________________________________
- Evidence/rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

## 5. Patient mapping and repeated samples

Task 10D.90 documents 58 sample aliases and 44 patient IDs, while the persisted CSV still has 22 rows/12 patients and canonical `obs` lacks `patient_id`. Is the documentation sufficient for review? What independent record-level validation and crosswalk format are required before patient-level summaries? How should the 14 patients with repeated samples be handled?

- Response: ____________________________________
- Evidence/rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

## 6. Patient concentration and C4

Task 10D.90 reports patient concentration in clusters 11 (99.9%), 12 (99.9%), 17 (99.6%), 18 (99.9%), 19 (99.3%), 21 (100%), 23 (82.3%), 24 (99.8%), and 25 (100%). The existing C4 definition, however, requires at least three patients with at least 20 **panel-expressing** cells and an expected-direction criterion; no marker screen exists. Is it correct to treat the concentration observations as descriptive while leaving C4 unassessed? What additional analysis is required?

- Response: ____________________________________
- Evidence/rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

## 7. Tissue origin and patient effects

How should the patient-concentration and tissue-origin observations be evaluated alongside the documented sample-specific dissociation protocols? What would distinguish plausible tissue biology from patient, processing, or batch effects without assuming any one explanation?

- Response: ____________________________________
- Evidence/rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

## 8. Marker screen and cluster-level claims

All 123 prior marker-screen rows remain `NOT_RUN`, and all 29 clusters remain not assessable by marker-based criteria. Which cluster-level statements, if any, can currently be retained as descriptive same-study annotation correspondence? Which identity or malignancy claims must remain withheld?

- Response: ____________________________________
- Evidence/rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

## 9. Independent reference / C7

Candidate independent references are documented, but none is locally processed or compared. What reference is suitable for the intended broad-lineage questions? What gene, tissue, annotation, and batch compatibility checks are necessary? How must overlapping GSE131907 cells be excluded?

- Response: ____________________________________
- Evidence/rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

## 10. Provenance correction

The corrected source attribution is GSE131907 / Kim et al., *Nature Communications* 2020; earlier NSCLC marker-panel material misattributed the accession. Is the updated provenance statement sufficient, and what source records should accompany a corrected panel and future analysis?

- Response: ____________________________________
- Evidence/rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

## 11. Overall decision and additional work

Is **NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED** still the scientifically appropriate decision? What precise evidence would justify reconsideration? Does the current package support only review of evidence boundaries and plans, rather than endorsement of cluster identities?

- Response: ____________________________________
- Evidence/rationale: ____________________________________
- Confidence: Low / Moderate / High
- Recommended follow-up: ____________________________________

## Reviewer summary

- Claims supported by evidence reviewed: ____________________________________
- Claims that must remain withheld: ____________________________________
- Priority additional evidence/analysis: ____________________________________
- Overall recommendation: ____________________________________
- Reviewer comments: ____________________________________

## Review record

Complete the original Task 10D.89 reviewer-response template for reviewer identity (if supplied), affiliation, relevant expertise, review date, documents reviewed, conflicts, recommendation, and confirmation. Leave those fields blank until an actual reviewer completes them. Human review remains pending until the response is received and recorded.
