"""RAG HTTP service (FastAPI) on :8002.

Endpoints:
  GET  /health            service + provider + index status
  POST /retrieve          ranked evidence for a target pair or free-text query
  POST /ingest            add documents (optional ingest token)
  GET  /documents         list indexed document metadata (no vectors)
  DELETE /documents       clear the index (optional ingest token)
  POST /research          ML-independent research report (retrieval + LLM)
  POST /generate-report   ML-driven report (legacy-compatible payload)
"""

from __future__ import annotations

import logging
import os
import sys
import uuid
from contextlib import asynccontextmanager

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from starlette.middleware.base import BaseHTTPMiddleware

from rag.config import get_config
from rag.llm.llm_client import LLMError
from rag.retrieval.vector_store import VectorStoreError
from rag.validation.citations import validate_claims
from rag.schemas import (
    DocumentIn,
    GenerateReportRequest,
    IngestRequest,
    ResearchRequest,
    RetrieveRequest,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("rag.api")

# Backward-compatible aliases (previous import paths).
GenerateRequest = GenerateReportRequest

_STATE: dict[str, object] = {"config_errors": [], "store_error": None}


@asynccontextmanager
async def lifespan(app: FastAPI):
    config = get_config()
    errors = config.validate()
    _STATE["config_errors"] = errors
    if errors:
        logger.error("RAG configuration invalid: %s", "; ".join(errors))
    else:
        logger.info(
            "RAG configured: provider=%s model=%s embeddings=%s",
            config.provider,
            config.effective_model,
            config.embedding_provider,
        )
    try:
        from rag.retrieval.retriever import get_store

        store = get_store()
        _STATE["store_error"] = None
        logger.info("Vector store ready: %d chunks, fingerprints=%s", store.count(), store.fingerprints())
    except VectorStoreError as exc:
        _STATE["store_error"] = str(exc)
        logger.error("Vector store unavailable: %s", exc)
    yield


app = FastAPI(title="BSPAI RAG service", version="2.0.0", lifespan=lifespan)


class BodySizeLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        limit = get_config().max_body_bytes
        raw = request.headers.get("content-length")
        if raw:
            try:
                if int(raw) > limit:
                    return JSONResponse(
                        status_code=413,
                        content={
                            "error": {
                                "code": "payload_too_large",
                                "message": f"request body exceeds {limit} bytes",
                            }
                        },
                    )
            except ValueError:
                pass
        return await call_next(request)


app.add_middleware(BodySizeLimitMiddleware)


def _require_ingest_token(authorization: str | None = Header(default=None)) -> None:
    expected = get_config().ingest_token
    if not expected:
        return
    provided = ""
    if authorization and authorization.lower().startswith("bearer "):
        provided = authorization[7:].strip()
    if provided != expected:
        raise HTTPException(
            status_code=401,
            detail={"code": "unauthorized", "message": "valid ingest token required"},
        )


def _error(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": {"code": code, "message": message}})


_LLM_STATUS = {
    "config_error": 503,
    "auth_error": 503,
    "model_unavailable": 503,
    "provider_unavailable": 502,
    "provider_error": 502,
    "rate_limit": 429,
    "timeout": 504,
    "malformed_response": 502,
    "empty_response": 502,
    "invalid_response": 502,
    "truncated_response": 502,
}


@app.exception_handler(LLMError)
async def llm_error_handler(request: Request, exc: LLMError):
    return _error(_LLM_STATUS.get(exc.code, 502), exc.code, str(exc))


@app.exception_handler(VectorStoreError)
async def store_error_handler(request: Request, exc: VectorStoreError):
    return _error(503, "vector_store_unavailable", str(exc))


@app.exception_handler(HTTPException)
async def http_error_handler(request: Request, exc: HTTPException):
    detail = exc.detail
    if isinstance(detail, dict) and "code" in detail:
        return _error(exc.status_code, str(detail.get("code")), str(detail.get("message", "")))
    return _error(exc.status_code, "http_error", str(detail))


@app.exception_handler(Exception)
async def unhandled_error_handler(request: Request, exc: Exception):
    logger.exception("Unhandled RAG error")
    return _error(500, "internal_error", "internal RAG service error")


def _llm_summary() -> dict:
    config = get_config()
    summary = config.safe_summary()
    summary["errors"] = get_config().validate()
    return summary


@app.get("/health")
def health() -> dict:
    from rag.retrieval.retriever import get_store

    config = get_config()
    documents, fingerprints = 0, []
    embedding_error = None
    try:
        store = get_store()
        documents, fingerprints = store.count(), store.fingerprints()
        store_error = None
    except VectorStoreError as exc:
        store_error = str(exc)

    active_fingerprint = None
    index_matches = None
    try:
        from rag.embeddings.embedder import expected_fingerprint

        active_fingerprint = expected_fingerprint()
        index_matches = not fingerprints or fingerprints == [active_fingerprint]
    except Exception as exc:  # unknown provider etc.
        embedding_error = f"{type(exc).__name__}: {exc}"

    mismatch = index_matches is False
    return {
        "status": "ok" if not config.validate() and not store_error and not mismatch and not embedding_error else "degraded",
        "documents": documents,
        "fingerprints": fingerprints,
        "store_error": store_error,
        "embedding": {
            "provider": config.embedding_provider,
            "dim": config.embedding_dim,
            "fingerprints": fingerprints,
            "fingerprint_active": active_fingerprint,
            "index_matches_config": index_matches,
            "error": embedding_error,
        },
        "llm": _llm_summary(),
    }


_DEMO_PASSAGE = "The sample dashboard showed twelve completed tasks on Monday."


class CitationChallengeRequest(BaseModel):
    quote: str = Field(max_length=300)


@app.post("/citation-challenge")
def citation_challenge(req: CitationChallengeRequest) -> dict:
    """Run the real quote check on a fixed, non-scientific example."""
    source_id = "fixture:dashboard"
    result = validate_claims(
        [{"claim": _DEMO_PASSAGE, "source_ids": [source_id],
          "quotes": [{"source_id": source_id, "quote": req.quote}]}],
        [{"source_id": source_id, "text": _DEMO_PASSAGE}],
    )
    claim = result["claims"][0]
    return {
        "is_test_fixture": True,
        "passage": _DEMO_PASSAGE,
        "status": claim["support_status"],
        "detail": claim["support_detail"],
        "method": result["claim_support"]["method"],
    }


@app.post("/retrieve")
def retrieve(req: RetrieveRequest) -> dict:
    from rag.retrieval.retriever import build_query, retrieve_query

    config = get_config()
    top_k = max(1, min(req.top_k, config.max_top_k))
    query = build_query(
        req.target1 or "", req.target2 or "", req.context,
        cancer_type=req.cancer_type or "", query=req.query or ""
    )
    return {
        "results": retrieve_query(
            query,
            top_k=top_k,
            cancer_type=req.cancer_type,
            target1=req.target1,
            target2=req.target2,
        ),
        "query": query,
        "top_k": top_k,
    }


@app.post("/ingest")
def ingest(payload: IngestRequest, _: None = Depends(_require_ingest_token)) -> dict:
    from rag.embeddings.embedder import get_embedder
    from rag.ingestion.chunking import chunk_documents
    from rag.retrieval.retriever import get_store

    config = get_config()
    if len(payload.documents) > config.max_documents:
        raise HTTPException(
            413,
            {
                "code": "too_many_documents",
                "message": f"at most {config.max_documents} documents per request",
            },
        )
    for doc in payload.documents:
        if len(doc.text) > config.max_document_chars:
            raise HTTPException(
                413,
                {
                    "code": "document_too_large",
                    "message": f"document exceeds {config.max_document_chars} characters",
                },
            )

    docs = [doc.model_dump() for doc in payload.documents]
    chunks = chunk_documents(docs, chunk_size=payload.chunk_size, overlap=payload.overlap)
    embedder = get_embedder()
    fingerprint = embedder.config_fingerprint()
    store = get_store()
    if not store.fingerprint_ok(fingerprint):
        raise HTTPException(
            409,
            {
                "code": "embedding_config_changed",
                "message": (
                    f"embedding config changed (active={fingerprint}, stored={store.fingerprints()}); "
                    "clear and re-ingest (vectors across configs are not comparable)"
                ),
            },
        )
    for chunk in chunks:
        chunk["vector"] = embedder.embed(chunk.get("text", ""))
        chunk["embedding_config"] = fingerprint
        chunk["embedding_provenance"] = embedder.provenance()
    ids = store.add_documents(chunks)
    return {
        "chunks": len(ids),
        "documents": len(docs),
        "embedding_config": fingerprint,
        "embedding_provenance": embedder.provenance(),
    }


@app.get("/documents")
def list_documents(limit: int = 200) -> dict:
    from rag.retrieval.retriever import get_store

    config = get_config()
    limit = max(1, min(limit, 1000))
    docs = get_store().all_documents()
    return {
        "total": len(docs),
        "limit": limit,
        "items": docs[:limit],
        "embedding_provider": config.embedding_provider,
    }


@app.delete("/documents")
def clear_documents(_: None = Depends(_require_ingest_token)) -> dict:
    from rag.retrieval.retriever import get_store

    store = get_store()
    before = store.count()
    store.clear()
    return {"deleted": before, "documents": store.count()}


@app.post("/research")
def research(req: ResearchRequest) -> dict:
    from rag.pipeline import research as run_research

    config = get_config()
    body_size = len(req.query) + sum(
        len(str(v)) for v in (req.prediction_information.model_dump() if req.prediction_information else {}).values()
    )
    if body_size > config.max_body_bytes:
        raise HTTPException(413, {"code": "payload_too_large", "message": "request too large"})
    report = run_research(req, config=config)
    return report


@app.post("/generate-report")
def generate_report(req: GenerateReportRequest) -> dict:
    from rag.pipeline import generate_report as run_generate

    return run_generate(req, config=get_config())


def _count() -> int:
    try:
        from rag.retrieval.retriever import get_store

        return get_store().count()
    except Exception:
        return 0
