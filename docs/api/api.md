# BSPAI — Backend API Contract (for frontend)

Base URL (local): `http://localhost:8000`. Frontend talks **only** to the backend.
Backend → ML: `http://ml:8001` (compose) · Backend → RAG: `http://rag:8002` · DB: `postgres:5432`.
Never use `localhost` for inter-container calls.

## Endpoints

### GET /api/health
`200 {"status":"healthy"|"degraded","service","version","environment","database":"connected"|"disconnected"}`

### GET /api/features/stores
Read-only availability summary for HCC, HNSCC, NSCLC, and PDAC, including
canonical feature order, row completeness, and missing-feature counts. PDAC is
reported unavailable until a genuine store exists.

### POST /api/research
First-class, ML-independent research query. The backend proxies the RAG
service; it never needs a trained model.

Request:
```json
{
  "query": "CD274 + CTLA4 bispecific antibody evidence in HCC",
  "cancer_type": "HCC",
  "target1": "CD274",
  "target2": "CTLA4",
  "top_k": 5,
  "prediction_information": {
    "prediction_score": 0.93, "rank": 0, "model": "xgboost_pairwise",
    "is_test_fixture": false
  },
  "is_test_fixture": false
}
```
`query` is required (3–2000 chars). `target1`/`target2` are optional but must
be supplied together and differ. `prediction_information` is forwarded verbatim
and echoed unchanged; the LLM may not alter score/rank.

Response `200` (report fields are additive; legacy aliases included):
```json
{
  "report_id": "...", "query": "...", "cancer_type": "HCC",
  "target_pair": {"target1": "CD274", "target2": "CTLA4"},
  "prediction_information": {"prediction_score": 0.93, "rank": 0},
  "evidence_summary": "...", "biological_rationale": "...",
  "cancer_relevance": "...", "mechanism": "...",
  "ml_prediction_interpretation": "...",
  "supporting_sources": [{"source_id": "PMID:...", "chunk_id": "...", "source_title": "...", "relevance_score": 0.81}],
  "claims_and_citations": [{"claim_id": "C1", "nature": "evidence", "source_ids": ["PMID:..."], "quotes": [{"source_id": "PMID:...", "quote": "verbatim span"}], "support_status": "verified|unsupported|unknown_source|quote_missing|quote_mismatch", "support_score": 0.61}],
  "limitations": ["..."], "final_summary": "...",
  "provider": "ollama", "model": "qwen3:8b",
  "generation_metadata": {"retrieval": {"retrieved_count": 3}, "retrieved_source_ids": ["..."], "validation": {"status": "passed|warnings", "claim_support": {"verified": 2, "total": 2}}, "is_test_fixture": false},
  "summary": "...", "biological_interpretation": "...", "mechanistic_rationale": "...",
  "safety_considerations": "...", "clinical_evidence": "...",
  "retrieved_evidence": [], "limitations_text": "...", "confidence": "low|medium|high",
  "is_test_fixture": false
}
```
On success, the backend also returns `persistence: "persisted"` and a database
`created_at` timestamp. The RAG-issued `report_id` is retained unchanged and
stored in the standalone `research_reports` table. If the database cannot save
the report, the endpoint returns `503 research_report_persistence_unavailable`
instead of claiming the report was saved.
Errors: `422` validation · `502` provider/invalid response · `503` config/RAG
unavailable · `504` timeout · `429` upstream rate limit. Error bodies use
`{"error":{"code","message"},"status_code":N}`. A failed research call returns
no report; it is never replaced by a mock.

### GET /api/research-reports?limit=25&offset=0
Lists standalone RAG research reports, newest first. Each item includes the
original `report_id`, question, indication, creation time, fixture flag,
provider/model, source count, and citation-validation metadata.

### GET /api/research-reports/{report_id}
Retrieves the complete saved RAG report, its source references, citation
validation metadata, provider/model, timestamp, and fixture status. Unknown
IDs return `404`; malformed IDs return `422`. These records are separate from
ML-linked reports returned by `GET /api/reports/{analysis_id}`.

### POST /api/analyze
Request: `{"target1":"CD274","target2":"CTLA4","features":{...optional 11-key dict...}}`
Optional: `query`, `cancer_type`, `top_k`, `is_test_fixture`.
Set `cancer_type` to `HCC`, `HNSCC`, `NSCLC`, or `PDAC` to select an
indication-specific store. Only that indication's file is read. Complete HCC
and NSCLC vectors may be included in a structured `503 model_unavailable`
response when the model artifact is absent; they are not prediction results.
HNSCC returns `503 features_incomplete` while `safety_score` is unavailable.
PDAC returns `503 feature_store_unavailable` until a real store exists. These
error details preserve the ordered feature vector, missing-feature metadata,
and row provenance when available.
Symbols are uppercased; same-gene or empty → `422`. Optional `features` keys are the 11
`FEATURE_ORDER` names (see `GET /api/features`); with an indication and no
caller-supplied features, values resolve from its matching store. Without an
indication, the legacy optional `FEATURE_STORE_PATH` or explicit incomplete
status is used.

Response `200`:
```json
{
  "target1": "CD274", "target2": "CTLA4", "status": "completed",
  "prediction": {
    "prediction_score": 0.93, "rank": 0,
    "features": {"safety_score": 0.0012, "target_activity_1": null, "...": null},
    "discretized_features": {"safety_score": "safe", "...": "..."},
    "missing_features": ["target_activity_1", "..."],
    "feature_status": "incomplete",
    "feature_source": "nan-fill",
    "feature_importance": [{"feature": "safety_score", "importance": 0.6, "rank": 1}],
    "model": "xgboost_pairwise"
  },
  "prediction_information": {
    "available": true, "is_test_fixture": false,
    "prediction_score": 0.93, "rank": 0, "model": "xgboost_pairwise",
    "features": {"safety_score": 0.0012}, "feature_importance": {"safety_score": 0.6}
  },
  "is_test_fixture": false,
  "retrieved_evidence": [],
  "report": {"summary": "...", "prediction_information": {"prediction_score": 0.93},
    "biological_interpretation": "...", "mechanistic_rationale": "...",
    "safety_considerations": "...", "clinical_evidence": "...",
    "retrieved_evidence": [], "claims_and_citations": [],
    "limitations": ["..."], "confidence": "low|medium|high"},
  "rag_error": null,
  "persistence": "persisted|skipped"
}
```
Notes: `rank: 0` = single-pair score (real ranks come from `/api/ranking`). `features` values are
`null` when unknown — never fabricated. `feature_status:"incomplete"` means the score is **not
biologically valid** on its own. `report:null + rag_error` set when RAG is down (ML result kept).
`model:"mock-*"` (or mock RAG) marks test fixtures; `is_test_fixture` is always set. When DB
persistence succeeds the response additionally carries `analysis_id`; `created_at`/`completed_at`
are always present. Errors: `422` validation · `502/503/504` ML unreachable/model-missing/timeout.

### GET /api/ranking?top_k=10&candidate=T1:T2&indication=HCC (candidate repeatable)
`200 {"items":[{"rank":1,"target1":"...","target2":"...","prediction_score":0.9,"model":"..."}],"total":N,"source":"caller-supplied"|"dev-candidates (NOT real biology)"}`.
`indication` selects only its matching store. HNSCC incomplete rows and the
unavailable PDAC store are blocked. HCC/NSCLC vectors are included in structured
model-unavailable details if no model artifact is present. No `candidate`
params → small clearly-marked dev set (flagged via `source`). Maps to ML
`POST /rank`.

### GET /api/targets → `{"items":[{"gene_symbol","gene_name"}],"total":N,"source":"database"|"dev-catalogue (NOT real biology)"}`
### GET /api/targets/{symbol} → one target or `404`
### GET /api/features → 11-name feature schema (`name/description/source/range/missing`)
### GET /api/reports/{analysis_id} → persisted analysis+prediction+report or `404` (`503` when DB down).
The report now also includes `query`, `cancer_type`, `evidence_summary`,
`biological_rationale`, `cancer_relevance`, `mechanism`,
`ml_prediction_interpretation`, `claims_and_citations`,
`prediction_information`, `generation_metadata`, and `is_test_fixture`.

## RAG service (backend-internal, not for frontend)

`POST /research {query,cancer_type?,target1?,target2?,top_k?,prediction_information?,is_test_fixture?}`
→ evidence-grounded report · `POST /generate-report {target1,target2,prediction,prediction_information?,features,feature_importance,discretized_features,query?,cancer_type?,top_k?,is_test_fixture?}`
→ validated report JSON · `POST /retrieve {target1,target2?,query?,context,top_k}` → `{"results":[...]}` (or `[]`)
· `POST /ingest {documents:[{text,title,source,url,source_id,metadata}],chunk_size}` · `GET /documents`
· `DELETE /documents` · `GET /health`. Ingestion can require `Authorization: Bearer <RAG_INGEST_TOKEN>`.
`GET /health` → `{status, documents, fingerprints, store_error, embedding:{provider,dim,fingerprint_active,index_matches_config,error}, llm:{provider,model,configured,api_key_present,base_url,structured_output,errors}}`;
`status=degraded` on config error or a stale embedding index (retrieval then refuses with `vector_store_unavailable`).
Full contract and security notes: `docs/rag_llm.md`.

## ML integration (existing service, unchanged)

`GET /health → {status,model_loaded}` · `POST /predict {target1,target2,features(11 keys)}` →
`{target1,target2,prediction_score,rank:0,features:echo,feature_importance:{name:score},model}` ·
`POST /rank {candidates,top_k} → {results:[...+rank 1..N]}`. `model_loaded:false` until
`ml/training/train_pairwise.py` produces `models/xgb_pairwise_v1.pkl`. Backend sends the full
11-key dict always; `feature_importance` dict is sorted into a ranked list for the frontend.

## Environment variables

`DATABASE_URL` · `ML_SERVICE_URL` (default `http://ml:8001`) · `ML_SERVICE_TIMEOUT=30` ·
`RAG_SERVICE_URL` (`http://rag:8002`) · `RAG_SERVICE_TIMEOUT=60` · `RAG_RESEARCH_TIMEOUT=600` ·
`FEATURE_STORE_PATH` · `ENABLE_MOCK_ML/RAG/LLM` (dev/test only) ·
`LLM_PROVIDER=mock|openai|openrouter|ollama` · `LLM_MODEL` · `LLM_TIMEOUT` ·
`OPENAI_API_KEY` / `OPENROUTER_API_KEY` (never committed, never sent to frontend) ·
`EMBEDDING_PROVIDER=hashing|sentence-transformers` · `EMBEDDING_DIM` ·
`VECTOR_STORE_PATH` · `RAG_ENV=development|production` · `PORT/HOST/SECRET_KEY`.
See `.env.example` and `docs/rag_llm.md`.
