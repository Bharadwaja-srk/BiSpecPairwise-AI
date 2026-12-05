# Task 10D.30 — RAG Evidence Relevance and Scientific Interpretation Remediation

**Assessment date:** 2026-12-05  
**Scope:** in-place changes to source relevance assessment, semantic retrieval reranking, evidence interpretation, and report display.  
**Live verification:** not completed; Docker Desktop and application ports were inaccessible.

## Executive summary

The old report’s `Citation verified · relevance unclear` label combined two different questions. The RAG pipeline verified source IDs, verbatim quotes, and claim-to-source embedding similarity, but it did not independently assess whether the source covered the selected cancer and target pair. `evidence_scope` was supplied by the LLM (or defaulted to `unclear`), and the frontend combined that value with citation status.

The local RAG vector store contains nine documents, including PMID 39920148, the primary Phase II KN046 plus lenvatinib HCC study. Its title and abstract explicitly describe HCC and an anti-PD-L1/CTLA-4 bispecific. The new content-based assessment classifies this source as **direct indication relevance, direct target-pair relevance, direct evidence scope, clinical-trial evidence**. Citation verification remains a separate result and still depends on the existing strict validator.

Retrieval now reranks a bounded semantic candidate pool using indication, pair, and source-type labels, then returns the requested `top_k` count. No similarity cutoff or citation threshold changed. Reports distinguish ORR, PFS, OS, and TRAEs, constrain claims to the studied combination regimen, reject synergy conclusions from a single-arm study, and state when no directly relevant preclinical source was retrieved.

The source changes and focused tests are complete. The active Docker application was not rebuilt or tested: the Docker engine pipe denied access and ports 3000, 8000, and 8002 were unreachable.

## Evidence reviewed

- `data/rag_store/vector_store.json` was read without modification. It contains **9 rows**. The HCC paper is source ID `PMID:39920148`, title “KN046 (anti-PD-L1/CTLA-4 bispecific) + lenvatinib in advanced HCC phase II”; its indexed text is an abstract-level summary.
- The indexed summary identifies an open-label Phase II study, NCT04542837, with 55 participants receiving KN046 plus lenvatinib. It reports ORR 45.5%, median PFS 11.0 months, median OS 16.4 months, 30.9% serious adverse events, and 47.3% grade ≥3 treatment-related adverse events.
- The primary article reports the regimen-level outcomes and safety results: [Xu et al., Nature Communications (2025), DOI 10.1038/s41467-025-56537-y](https://doi.org/10.1038/s41467-025-56537-y) ([full text at PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC11806070/)). The reported ORR is 45.5% (95% CI 31.97–59.45), median PFS 11.0 months (95% CI 8.21–15.24), and median OS 16.4 months (95% CI 11.20–not estimable). The paper reports grade ≥3 TRAEs in 47.3% and serious adverse events in 30.9%; it also reports all-grade TRAEs in 100% and grade ≥3 immune-related adverse events in 5.5%.
- The trial registry is [ClinicalTrials.gov NCT04542837](https://clinicaltrials.gov/study/NCT04542837). Its single-group design is why the combination outcome cannot isolate KN046’s contribution from lenvatinib or prove synergy.
- Existing code reviewed: `rag/retrieval/retriever.py`, `rag/retrieval/vector_store.py`, `rag/validation/citations.py`, `rag/schemas.py`, `rag/pipeline.py`, `rag/prompts/prompt_builder.py`, `rag/app.py`, and the existing report display/API types and tests.

The report record itself and its persisted five-source list were not retrievable in this environment. Therefore, this assessment does not claim to have re-read that database row or adjudicated its individual unsupported claims and quote mismatch. The existing report was left untouched.

## Root causes

1. **Relevance was not independently computed.** `validate_claims` checks source identity, exact quote presence, and semantic claim support. It does not check indication or target-pair fit. The LLM-supplied `evidence_scope` was the only relevance-like label, so a topical source could still be shown as “relevance unclear.”
2. **Retrieval was cosine-only.** `VectorStore.search` returned the highest embedding similarities. Indication and target-pair terms were included in the query text, but source metadata did not provide reliable structured cancer, pair, or study-type filters and no relevance reranker used them.
3. **Evidence type was not distinguished.** Clinical trials, preclinical experiments, reviews, and other sources had no normalized type separate from their collection `source` label. That left the model to infer study type from prose.

## Relevance and retrieval changes

### Four independent dimensions

New source-level assessments are derived from the indexed title/text and existing source metadata:

| Dimension | Meaning | KN046 HCC source |
|---|---|---|
| Citation verification | Existing strict source/quote/claim validator result; not a relevance label | Depends on the claim’s actual source ID, quote, and support; unchanged |
| Indication relevance | Whether the source is about the requested cancer | `direct` |
| Target-pair relevance | Whether the source addresses both requested targets as one intervention or measured pair | `direct` — anti-PD-L1/CTLA-4 bispecific KN046 |
| Evidence directness | Whether the evidence directly addresses both indication and pair; secondary review/regulatory sources remain indirect | `direct` for the primary clinical study of the regimen in HCC |
| Evidence type | Clinical trial, in-vitro, animal, ex-vivo, review, regulatory, mixed, other, or unclear | `clinical_trial` |

`evidence_scope` remains as a compatibility alias for `evidence_directness`. If the LLM’s old scope value differs, it is retained as `model_evidence_scope`; it no longer overrides the deterministic source assessment. Claim-level assessments are aggregated from the sources cited by that claim. A topical source does not make an unsupported claim verified.

The matching rules use indication aliases and target aliases, recognize co-target/bispecific context, and classify source type conservatively. Clinical-trial classification takes precedence over incidental mentions of in-vitro or animal work in a clinical article’s background. Review and regulatory sources are not presented as primary direct experimental evidence.

### Reranking

`retrieve_query` retrieves up to three times the requested `top_k` (bounded by the current store size), reranks those candidates, and returns the original requested number. The final ranking score is a deterministic ordering score, not a probability:

- semantic cosine score is retained as `score` unchanged;
- direct indication: `+0.14`; indirect indication: `−0.06`;
- direct pair relevance: `+0.20`; indirect pair relevance: `−0.03`;
- primary clinical/preclinical evidence type: `+0.025`; review: `−0.02`.

There is no new minimum-score cutoff; indirect candidates remain eligible. The output top-K is not increased. The same assessment is passed through the `/retrieve` API, prompt evidence blocks, report source list, and claim records.

## KN046 HCC example: before and after

**Before:** PMID 39920148 could be retrieved and its quote could pass citation validation, while the LLM supplied `evidence_scope="unclear"`. The frontend displayed that combined result as `Citation verified · relevance unclear`; it did not independently determine the source’s HCC or pair relevance.

**After:** a regression test uses the indexed KN046 HCC article text and assesses it as HCC `direct`, CD274/CTLA4 `direct`, clinical trial, and evidence directness `direct`. A reranking test gives a generic HCC/lenvatinib candidate semantic score 0.75 and the KN046 direct-pair candidate 0.70: the topical pair source ranks first (rank scores 0.890 and 1.065, respectively) while the returned count remains one. The original cosine values remain unchanged.

The report must describe this as a **Phase II combination-treatment study of KN046 plus lenvatinib in HCC**. The reported ORR, PFS, OS, and adverse events are outcomes for that regimen. They do not isolate KN046’s contribution from lenvatinib. The single-group study does not prove synergy or independent efficacy of KN046. No clinical recommendation is generated.

## Scientific interpretation and preclinical handling

The prompt now requires the report to keep ORR, PFS, OS, and TRAEs distinct and only report values stated in retrieved evidence. It prohibits attributing a combination outcome to one drug independently, drawing synergy conclusions from a single-arm combination study, describing a clinical study as preclinical, or making clinical recommendations.

When no directly relevant in-vitro, animal, or ex-vivo source is among the retrieved sources for the indication and target pair, the pipeline adds this limitation:

> No relevant in-vitro, animal, or ex-vivo source was identified among the retrieved documents for this indication and target pair. This describes the retrieved set, not the entirety of published research.

The current nine-document store contains the HCC clinical paper but no directly relevant preclinical experiment for this pair. This limitation is about the retrieved set; it does not claim that no such research exists in the literature.

## Frontend changes

Each source and claim now displays separate compact labels for indication relevance, target-pair relevance, evidence directness, and evidence type. Claim citation verification remains a separate badge. Legacy reports that lack the new fields still render their query, sources, claims, quotes, and warnings; missing assessments display as not assessed rather than being backfilled as direct.

## Files changed

- Added `rag/retrieval/relevance.py` for source and claim assessments and relevance reranking.
- Updated `rag/retrieval/retriever.py`, `rag/schemas.py`, `rag/app.py`, and `rag/pipeline.py` to propagate the selected indication/pair and assessments through retrieval, report generation, and serialization.
- Updated `rag/prompts/prompt_builder.py` with scope-aware source context and safeguards for combination-trial and preclinical interpretation.
- Updated `frontend/src/services/api.ts`, `frontend/src/services/researchReportDisplay.ts`, `frontend/src/components/ResearchReportDisplay.tsx`, and `frontend/src/App.css` to display each dimension independently.
- Added/updated `rag/tests/test_evidence_relevance.py`, `rag/tests/test_pipeline.py`, `rag/tests/test_app_research.py`, and `frontend/src/services/api.test.ts`.
- Created this report.

No backend API, database schema, model, dataset, feature store, clinical label, training label, readiness gate, or stored report was changed. The new RAG relevance fields are generated assessment metadata. The initial Git status check returned `fatal: this operation must be run in a work tree`; a final `git status --short` succeeded and showed the repository's existing modified and untracked files alongside this task's changes. Those existing files were preserved. No reset, cleanup, commit, or push was attempted.

## Tests and validation

- `python -m pytest -q rag/tests/test_evidence_relevance.py rag/tests/test_pipeline.py rag/tests/test_rag.py rag/tests/test_citations.py` — **33 passed**.
- `python -m py_compile rag/retrieval/relevance.py rag/retrieval/retriever.py rag/schemas.py rag/app.py rag/pipeline.py rag/prompts/prompt_builder.py rag/tests/test_evidence_relevance.py rag/tests/test_pipeline.py rag/tests/test_app_research.py` — **passed**.
- `npm run test:api` — **21 passed**.
- `npm run build` — **passed**; Vite reports the existing-style warning that the minified JS bundle exceeds 500 kB.
- `git diff --check` — **passed**. Git emitted line-ending conversion notices for already-modified files; no whitespace error was reported.
- `python -m pytest -q rag/tests/test_app_research.py::test_retrieve_uses_target_pair_query` — **interrupted** after the test process stalled without output. The direct `/retrieve` route forwarding regression in `test_evidence_relevance.py` passed as part of the 33-test run.
- `python -m pytest -q backend/tests/test_rag_client.py` — **interrupted** after stalling without output. Backend code was not changed. Prior attempts in this Windows Python 3.14 environment showed `asyncio.run` hanging while creating the Proactor loop’s socket pair.

## Docker rebuild and live verification

`docker compose ps` was denied access to `npipe:////./pipe/dockerDesktopLinuxEngine`. Ports 3000, 8000, and 8002 also failed local TCP checks. No container was rebuilt or restarted; no application endpoint was reachable. The frontend production build and source-level tests do not prove that the running Docker app has these changes.

After Docker access is restored, rebuild/restart the existing RAG, backend, and frontend services, then verify a fresh HCC CD274+CTLA4 report and saved-report retrieval. Confirm the source labels, citation validation states, and preclinical limitation in the live report. Do not edit the existing saved report to make it match the new behavior.

## Remaining limitations

- The persisted report could not be opened, so its five individual sources, unsupported claims, and quote mismatch were not re-adjudicated. The known indexed KN046 paper was independently inspected locally.
- The relevance classifier is lexical and deliberately conservative; its synonym list is not a biomedical ontology. It can miss aliases, mixed-population review content, or papers whose titles/body do not clearly state the cohort or tested pair. Ambiguous sources stay `unclear` rather than being promoted.
- The nine-document local index is small and the scoring weights are heuristic. They are ranking aids, not validated relevance probabilities. Larger corpora need broader alias coverage and dedicated evaluation against expert relevance judgments.
- Clinical-study interpretation uses only retrieved source text and metadata. If the source omits design details or outcomes, the report cannot infer them; primary source/registry coverage remains important.
- Live RAG generation and persistence remain unverified until the Docker services can be rebuilt and accessed.
