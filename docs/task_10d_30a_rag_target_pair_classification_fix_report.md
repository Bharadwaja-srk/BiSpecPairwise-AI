# Task 10D.30A — RAG Target-Pair Classification and Biological Accuracy Fix

**Assessment date:** 2026-12-05  
**Scope:** Target-pair relevance classification, biological target-role prompting, registry-status freshness, quote-warning regression coverage, and legacy report compatibility.

## Executive decision

The live PDAC label issue was reproducible from the current local RAG index. The `NCT05149326` record describes `KN046 (PD-L1xCTLA4 bispecific)`, but word-boundary target aliases did not match the fused `x` form. The previous pair rule also did not require a sufficiently specific relationship between the two target mentions and one intervention.

The classifier now recognizes `PD-L1xCTLA4`/`PD-L1×CTLA4`, keeps PD-1/PDCD1 distinct from PD-L1/CD274, and requires both requested targets to be joined in one sentence with explicit bispecific/dual-target or targeting language before calling the pair direct. A known named intervention such as KN046 may establish that relationship when the sentence also explicitly identifies both targets and calls the agent bispecific. Separate co-mentions remain unclear. Indication relevance, pair relevance, evidence directness/type, and citation correctness remain separate assessments.

The local indexed ENREACH-PDAC-01 source now assesses as **direct indication, direct target pair, direct evidence, clinical trial** for PDAC CD274 + CTLA4. Its text says the registry status was `UNKNOWN` at its last update in **2024-03**. The assessment records that date and marks the status **stale**; prompts and source display do not present it as current.

## Source review and expected classifications

I inspected the current nine-row `data/rag_store/vector_store.json` and assessed the actual indexed titles/text and source labels for the five examples in the request. The relevant source contents support these classifications:

| Indexed source | Content reviewed | PDAC CD274 + CTLA4 assessment |
|---|---|---|
| `NCT05149326` — ENREACH-PDAC-01 / KN046 | Phase III PDAC registry summary; explicitly says `KN046 (PD-L1xCTLA4 bispecific)`; reports status `UNKNOWN` at last registry update `(2024-03)` | Indication `direct`; target pair `direct`; evidence directness `direct`; type `clinical_trial`; status date `2024-03`, freshness `stale` |
| `NCI-zenocutuzumab-2025` | NCI summary describes NRG1-fusion NSCLC and pancreatic cancer, and HER3-NRG1 / HER2-HER3 biology | Indication `direct`; requested pair `indirect` (different intervention targets); directness `indirect`; type `regulatory` |
| `NCT05984277` — volrustomig | Phase III NSCLC source identifies a PD-1 × CTLA4 bispecific; its separate PD-L1 mention is a participant biomarker | Indication `indirect`; requested pair `indirect` (PD-1 is not PD-L1); directness `indirect`; type `clinical_trial` |
| `FDA-spotlight-bsAb` | General FDA overview, content marked current as of 2024-02-14; examples cover other bispecifics, not the requested PD-L1 × CTLA4 intervention | Indication `indirect`; target pair `unclear`; directness `indirect`; type `regulatory` |
| `doi:10.1007/s00432-024-05740-3` — BiSpec Pairwise AI | Methodological framework description; mentions PD-1 × CTLA4 examples, which are not CD274 × CTLA4 evidence | Indication `indirect`; target pair `indirect`; directness `indirect`; type `other`; not direct clinical evidence |

The ENREACH-PDAC-01 source classification is supported by the indexed record and the [ASCO/JCO trial abstract](https://ascopubs.org/doi/10.1200/JCO.2022.40.16_suppl.TPS4189), which describes KN046 as a bispecific and the Phase III study in advanced pancreatic cancer. The registry page is [ClinicalTrials.gov NCT05149326](https://clinicaltrials.gov/study/NCT05149326); its live page was not used to replace the locally indexed 2024 status. The report therefore preserves the index's historical status date and makes no claim about current registry status.

Additional reviewed sources were the [NCI zenocutuzumab summary](https://www.cancer.gov/news-events/cancer-currents-blog/2025/fda-zenocutuzumab-lung-and-pancreatic-cancers-nrg1-alteration), [ClinicalTrials.gov NCT05984277](https://clinicaltrials.gov/study/NCT05984277), the [FDA bispecific overview](https://www.fda.gov/drugs/spotlight-cder-science/bispecificantibodies-area-research-and-clinical-applications), and the [BiSpec Pairwise AI paper](https://doi.org/10.1007/s00432-024-05740-3).

## Biological accuracy and citation handling

The RAG system prompt now states the identity distinctions explicitly and prohibits swapping them:

- **CD274 encodes PD-L1**, a ligand that interacts with PD-1.
- **PDCD1 encodes PD-1**, a receptor; PD-1 is distinct from PD-L1/CD274.
- **CTLA4 encodes the inhibitory CTLA-4 receptor.**

These biology statements must be supported by an appropriate retrieved citation. If the retrieved evidence does not establish a role, the assistant is instructed to say so rather than state it as a verified biological fact. Primary reference sources reviewed for these definitions include [NCBI Gene CD274](https://www.ncbi.nlm.nih.gov/gene/29126), [NCBI MeSH PD-1 receptor](https://www.ncbi.nlm.nih.gov/mesh/68061026), [NCBI Gene PDCD1](https://www.ncbi.nlm.nih.gov/gene/5133), and [NCBI MeSH CTLA-4](https://www.ncbi.nlm.nih.gov/mesh/68060908).

The quote-too-short behavior was traced to `rag/validation/citations.py`: its default minimum quote length is **25 normalized characters**. A shorter quote is not accepted; it receives `quote_missing` with detail `quote too short to verify`, which is surfaced by the existing citation-warning display. The threshold and quote matching rules were not relaxed. A meaningful passage still must occur verbatim in the source text; semantic claim-support validation remains separate.

## Implementation changes

- Expanded compact target-symbol aliases so `PD-L1xCTLA4` and `PD-1xCTLA4` tokenize correctly without treating PD-1 as PD-L1.
- Restricted direct pair labels to same-sentence target relationships with explicit intervention context. Mere co-mention of both symbols is `unclear`; partial or explicitly different intervention evidence is `indirect`.
- Added dated registry status assessment. Clinical evidence with no identifiable status date receives `unavailable`; dates at least 12 months old are `stale`. The original source text/date is retained.
- Passed freshness metadata through source serialization and generation metadata, added it to prompt evidence headers, and displayed stale/historical or unavailable registry-status labels in source cards.
- Updated the scientific prompt to require accurate target-role terminology, cited support for those claims, and explicit date/staleness labeling for registry statuses.
- Added source-specific regressions for ENREACH-PDAC-01, zenocutuzumab, volrustomig, FDA overview, and the BiSpec Pairwise AI paper; added controls for independent target co-mentions, PD-1/PD-L1 distinction, short quotes, prompt biology rules, dated status, and legacy saved reports.

### Files changed

- `rag/retrieval/relevance.py`
- `rag/prompts/prompt_builder.py`
- `rag/schemas.py`
- `rag/pipeline.py`
- `rag/tests/test_evidence_relevance.py`
- `rag/tests/test_citations.py`
- `frontend/src/services/api.ts`
- `frontend/src/components/ResearchReportDisplay.tsx`
- `frontend/src/services/api.test.ts`
- `docs/task_10d_30a_rag_target_pair_classification_fix_report.md`

No dataset, vector-store record, stored research report, clinical label, feature, checkpoint, model, readiness gate, database record, or training behavior was changed. No model was trained, and no commit or push was made.

## Tests and validation

- `python -m pytest -q rag/tests/test_evidence_relevance.py rag/tests/test_citations.py rag/tests/test_pipeline.py rag/tests/test_rag.py` — **43 passed**.
- `python -m py_compile rag/retrieval/relevance.py rag/schemas.py rag/pipeline.py rag/prompts/prompt_builder.py rag/tests/test_evidence_relevance.py rag/tests/test_citations.py` — **passed**.
- `npm run test:api` — **22 passed** (includes legacy report compatibility).
- `npm run build` — **passed**. Vite reports the JavaScript chunk is larger than 500 kB; build completed successfully.
- `git diff --check` — passed after the report was added. Git emitted line-ending conversion notices for existing modified files; no whitespace errors were reported.

No Docker service was rebuilt and no live RAG report was regenerated in this task. The source-level tests validate the reproduced classification failure and expected source labels; they do not establish that a running container has loaded the change. The existing report `7276ad0d-5e5d-4a2d-b767-f3b2f8e8080e` was not edited or deleted.
