# RAG + real-LLM subsystem

Status: implemented and testable. The only provider exercised end-to-end in
this workspace is **Ollama (`qwen3:8b`)**. OpenAI and OpenRouter are implemented
but were **not** verified because no API keys were available. No part of this
subsystem fabricates evidence, citations, or ML scores.

## 1. Scope and guarantees

The subsystem answers biomedical research questions and explains an existing
ML pair score. It does **not** train models, change features, re-rank pairs, or
produce clinical advice.

Hard guarantees:

- Retrieved papers are **untrusted data**. They are fenced in
  `<UNTRUSTED_EVIDENCE>` blocks; instruction-like text is detected and flagged,
  never executed.
- The LLM may only cite `source_id` values present in the retrieved set.
  Invented PMIDs/DOIs/NCTs are reported as `unknown_source`.
- Every cited evidence claim must include a **verbatim quote**; quotes are
  checked mechanically against the retrieved chunk. A paraphrase fails.
- Claim support is checked independently of the LLM with an embedding cosine
  against the cited chunk, with a configurable threshold.
- ML scores/ranks are copied through the report unchanged. The LLM only writes
  `ml_prediction_interpretation`.
- Mock output is always labelled (`provider=mock`, `is_test_fixture=true`);
  mock is rejected when `RAG_ENV=production`.
- Hashing embeddings are dev-only; `RAG_ENV=production` rejects them unless
  `ALLOW_DEV_EMBEDDINGS=true` is set explicitly.

## 2. Request flow

```text
backend POST /api/analyze
  -> ML /predict (existing service, unchanged)
  -> snapshot prediction_information (score/rank/features; NaN -> null)
  -> RAG POST /generate-report
       -> query construction
       -> vector retrieval (JSON store)
       -> prompt v2 (system rules + JSON schema + fenced evidence)
       -> provider (OpenAI | OpenRouter | Ollama | explicit mock)
       -> schema validation
       -> deterministic citation validation
       -> structured report + generation metadata
  -> backend returns prediction + report (or report:null + rag_error)

backend POST /api/research   (no trained ML model required)
  -> RAG POST /research      (same pipeline, free-text query)
```

## 3. Endpoints

RAG service (`:8002`):

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | provider/model/embedding/index status; `degraded` on config or store errors |
| POST | `/retrieve` | `{target1,target2?,query?,context?,top_k}` → ranked evidence |
| POST | `/ingest` | add documents (optional bearer token) |
| GET | `/documents` | document metadata (vectors excluded) |
| DELETE | `/documents` | clear index (optional bearer token) |
| POST | `/research` | evidence-grounded research report, no ML required |
| POST | `/generate-report` | ML-driven report (legacy-compatible payload) |

Backend (`:8000`): `POST /api/research` is the frontend-facing research route;
`POST /api/analyze` returns the same report contract plus the ML prediction.
See `docs/api/api.md`.

## 4. Configuration

Secrets are environment-only. Never commit `.env`, and never log prompts or
keys in production.

| Variable | Default | Notes |
|---|---|---|
| `LLM_PROVIDER` | *(none)* | `openai`, `openrouter`, `ollama`, `mock`. Unset is a config error — there is no silent fallback. |
| `LLM_MODEL` | provider default | e.g. `qwen3:8b`, `gpt-4o-mini`, `openai/gpt-4o-mini` |
| `LLM_TIMEOUT` | `60` | seconds per request |
| `LLM_MAX_RETRIES` | `2` | retries only on timeout/connect/429/5xx |
| `LLM_RETRY_BACKOFF` | `0.5` | exponential backoff base (honours `Retry-After`) |
| `LLM_MAX_TOKENS` | `3072` | output-token ceiling; fit within the active Ollama context budget |
| `LLM_STRUCTURED_OUTPUT` | `auto` | `auto`, `json_schema`, `json_object`, `text` |
| `OPENAI_API_KEY` | — | required for `openai` (or `LLM_API_KEY`) |
| `OPENROUTER_API_KEY` | — | required for `openrouter` |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | compose uses `http://host.docker.internal:11434` |
| `EMBEDDING_PROVIDER` | `hashing` | production: `sentence-transformers` (PubMedBERT) |
| `EMBEDDING_MODEL` | `NeuML/pubmedbert-base-embeddings` | pinned revision via `EMBEDDING_REVISION` |
| `EMBEDDING_DIM` | `768` for PubMedBERT | validated against the loaded model |
| `ALLOW_DEV_EMBEDDINGS` | `false` | required to use hashing in production (not recommended) |
| `VECTOR_STORE_PATH` | empty | JSON store path; compose uses `/app/data/vector_store/vector_store.json` |
| `CITATION_SUPPORT_THRESHOLD` | `0.35` | cosine below this → `unsupported` |
| `CITATION_MIN_QUOTE_CHARS` | `25` | shorter quotes → `quote_missing` |
| `RAG_MAX_CONTEXT_CHARS` | `24000` | hard context budget |
| `RAG_INGEST_TOKEN` | empty | if set, `POST/DELETE` require `Authorization: Bearer …` |
| `RAG_ENV` | `development` | `production` enables mock/hashing rejection |
| `RAG_LOG_PROMPTS` | `false` | leave false: prompts contain retrieved text |

Timeouts: the backend uses `RAG_SERVICE_TIMEOUT` for legacy report calls and
`RAG_RESEARCH_TIMEOUT` (default `600`) for `/research`; local models are slow.

## 5. Providers

### Ollama (verified)

```bash
ollama pull qwen3:8b
export LLM_PROVIDER=ollama
export LLM_MODEL=qwen3:8b
export OLLAMA_BASE_URL=http://localhost:11434
```

The client uses `/api/chat` with `stream=false`, `format=<JSON schema>`, and
`think=false` for `qwen3*` models so the answer stream is not mixed with the
thinking stream. Missing models return `model_unavailable`; they are never
swapped for another model.

Measured in this workspace (CPU, `qwen3:8b`, `top_k=2`): a full
`/research` run took **304 s** and returned 2 claims, both `verified`
(verbatim quote + cosine 0.599 / 0.491) against `PMID:39920148`. The first
attempt with `LLM_MAX_TOKENS=700` was correctly rejected as
`truncated_response`; raising the limit fixed it.

Container path (`POST /research` over HTTP, PubMedBERT embeddings, `top_k=3`):
**389.8 s**, retrieved the correct KN046 trial `NCT05149326` and returned
1 `verified` claim (cosine 0.71) plus 1 claim correctly rejected as
`quote_mismatch` — i.e. the deterministic validator caught a paraphrase rather
than accepting it.

### OpenAI

```bash
export LLM_PROVIDER=openai
export LLM_MODEL=gpt-4o-mini
export OPENAI_API_KEY=...
```

Uses `/chat/completions` with `response_format=json_schema` (strict). `401`
maps to `auth_error` and is not retried.

### OpenRouter

```bash
export LLM_PROVIDER=openrouter
export LLM_MODEL=openai/gpt-4o-mini
export OPENROUTER_API_KEY=...
```

Uses the OpenAI-compatible endpoint with optional `HTTP-Referer` / `X-Title`
headers and JSON-object mode by default.

**Verification status:** OpenAI/OpenRouter transport and error mapping are
unit-tested with mocked HTTP only. No real key was present, so no live call is
claimed.

### Mock

```bash
export LLM_PROVIDER=mock   # explicit; never implicit
```

Deterministic text that says it is mock output. It creates no citations and
all reports are flagged `is_test_fixture=true`.

## 6. Citation validation

For each claim the validator reports:

- `unknown_source` — cited ID is not in the retrieved set.
- `quote_missing` — no quote, quote too short, or quote cites an unknown source.
- `quote_mismatch` — quote is not a verbatim span of the cited chunk
  (whitespace/case-normalised).
- `unsupported` — quote exists but claim/chunk cosine is below the threshold,
  or an `evidence` claim has no sources.
- `verified` — source exists and the quote matches. When embeddings are available,
  cosine must also pass against quote-matching chunks. Check the reported support
  method and score to distinguish quote-only verification from semantic support.

Output keeps three things separate: `citation_existence`, `claim_support`, and
per-claim status. Inference/hypothesis claims may omit sources, but source-backed
inference still gets quote/cosine checks. The pipeline never upgrades a claim
because the LLM said it was true.

## 7. Corpus, ingestion, and retrieval evaluation

Scripts:

```bash
python scripts/fetch_corpus.py        # public APIs -> data/rag_corpus/
python scripts/ingest_corpus.py --reset
python scripts/ingest_corpus.py --rag-url http://localhost:8002 --reset
python scripts/evaluate_rag.py --top-k 5
```

Measured in this workspace:

- Fetch: **6/9** manifest sources fetched. Failures were recorded, not faked:
  FDA spotlight URL now returns `404`; AstraZeneca and Merck pages return `403`
  to non-browser clients. See `data/rag_corpus/fetch_report.json`.
- Ingest (dev): **6 documents → 7 chunks**, hashing embedder, fingerprint
  `fe0ea959026066fe` (dev only).
- Ingest (container, production path): **6 documents → 7 chunks** with
  PubMedBERT (`sentence-transformers`, dim 768), fingerprint
  `2b4d832b80c991fa`.
- Retrieval evaluation (hashing, local store): 5 queries,
  **Recall@5 = 0.70, MRR = 0.5333**.
- Retrieval evaluation (PubMedBERT, RAG container over HTTP): 5 queries,
  **Recall@5 = 0.70, MRR = 0.70**.

Both evaluations use the checked-in `pending-manual` labels. **These numbers
are a smoke signal, not evidence of retrieval quality.** Replace the labels
with manually verified judgments before citing any metric.

Stale-index protection: `/health` reports `embedding.fingerprint_active` and
`embedding.index_matches_config`, and retrieval refuses to run when the store
was built with a different embedder (dimension mismatch is never silently
truncated). Re-ingest with `--reset` after changing model/revision/dim.

## 8. Docker

`docker compose build rag` installs the base requirements plus CPU PyTorch and
`sentence-transformers` (`INSTALL_EMBEDDINGS=true`, the default). Verified in
this workspace: image built (`torch 2.15.0+cpu`, `sentence-transformers 5.7.0`),
and `get_embedder()` loaded `NeuML/pubmedbert-base-embeddings@b79526d6` with
**dim 768** inside the container (181.9 s including the first weight download).
The RAG container:

- reads `LLM_PROVIDER`/`LLM_MODEL`/keys from the environment;
- reaches a host Ollama via `host.docker.internal:11434`;
- persists the JSON index in `./data/rag_store/vector_store.json`;
- caches Hugging Face weights in `./data/hf_cache`;
- has a `/health` healthcheck; the backend waits for it.

Small dev image without torch:

```bash
INSTALL_EMBEDDINGS=false EMBEDDING_PROVIDER=hashing ALLOW_DEV_EMBEDDINGS=true \
  docker compose up -d rag
```

Production checklist:

1. `RAG_ENV=production`.
2. Real `LLM_PROVIDER` + key (or a reachable Ollama).
3. `EMBEDDING_PROVIDER=sentence-transformers`, `ALLOW_DEV_EMBEDDINGS=false`.
4. `RAG_INGEST_TOKEN` set; expose `/ingest` only on an internal network.
5. `RAG_LOG_PROMPTS=false`.
6. Re-ingest after any embedding model/revision/dim change (409 guard).

Docker verification performed in this workspace:

- `docker compose config` passes; `rag` and `backend` images build.
- RAG container: `/health` reports `status=ok`, 7 chunks, PubMedBERT
  fingerprint `2b4d832b80c991fa`, `index_matches_config=true`.
- Full `POST /research` over HTTP with real Ollama returned `200` and a
  validated report (see §5).
- Backend container: `/api/health` reports `database=connected` against the
  migrated Postgres schema (001 + 002), with mock ML enabled for the
  ML+RAG persistence test.

Deployment fixes found by that run (now in the code):

- `backend/requirements.txt` uses `sqlalchemy[asyncio]` so `greenlet` is
  installed (the image previously crashed on import).
- Health check executes `text("SELECT 1")` (raw string SQL is invalid in
  SQLAlchemy 2.x).
- ORM `Analysis.status` uses a non-native `Enum` mapped to `VARCHAR(20)` with
  enum *values*, matching `001_init.sql` (a native PG enum type was missing).
- Both LLM-backed calls (`/research` and `/generate-report`) use
  `RAG_RESEARCH_TIMEOUT`; the old 60 s timeout cut local models off.
- JSONB writes sanitize `NaN`/`Inf` to `null`.

## 9. Tests

Default suite (mocked transports, no network, no real LLM):

```bash
python -m pytest -q
# 119 passed, 2 skipped
```

Coverage includes provider selection/retries/error codes, truncation, chunk
metadata (`source_id` regression), vector-store corruption/atomic writes,
citation existence/quote/cosine checks, injection screening, pipeline schema
rejection, no-evidence insufficiency, `/research`, `/ingest`, and backend
prediction pass-through.

Real-provider test (explicit opt-in):

```bash
set RUN_REAL_LLM=1
python -m pytest rag/tests/real -m real_llm -q
# 1 passed (live Ollama, qwen3:8b)
```

There is no mock fallback in production paths; mock mode must be requested.

## 10. Error codes

`config_error`, `auth_error`, `model_unavailable`, `provider_unavailable`,
`provider_error`, `rate_limit`, `timeout`, `truncated_response`,
`malformed_response`, `empty_response`, `invalid_response`,
`vector_store_unavailable`, `embedding_config_changed`, `payload_too_large`,
`too_many_documents`, `document_too_large`, `unauthorized`, `rag_unavailable`,
`rag_timeout`, `rag_invalid_response`.

Backend bodies: `{"error": {"code": "...", "message": "..."}, "status_code": N}`.
RAG bodies: `{"error": {"code": "...", "message": "..."}}`.

## 11. Known limitations

- JSON vector store is pilot-scale; no ANN index or metadata filtering yet.
- No streaming responses.
- No automated corpus refresh; rerun the fetch/ingest scripts.
- 3 manifest sources are fetch-blocked (404/403) and therefore absent.
- PubMedBERT is **not installed in the host venv**; it is verified only inside
  the RAG Docker image (dim 768). Host-side scripts therefore use the hashing
  dev embedder unless run against the container (`--rag-url`).
- OpenAI/OpenRouter live verification is credential-blocked.
