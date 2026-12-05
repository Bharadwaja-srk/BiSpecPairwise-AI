"""Biomedical retriever: query -> ranked evidence (never fabricated)."""

from __future__ import annotations

from typing import Any

from rag.embeddings.embedder import EmbeddingModel, get_embedder
from rag.retrieval.relevance import assess_source_relevance, rank_evidence
from rag.retrieval.vector_store import VectorStore, VectorStoreError

_store: VectorStore | None = None


def get_store() -> VectorStore:
    global _store
    if _store is None:
        _store = VectorStore()
    return _store


def build_query(
    target1: str = "",
    target2: str = "",
    context: str = "",
    *,
    cancer_type: str = "",
    query: str = "",
) -> str:
    """Compose a retrieval query from a free-text question and/or target pair."""
    if query.strip():
        parts = ["bispecific antibody", query.strip()]
    elif target1 and target2:
        parts = [
            f"bispecific antibody {target1} {target2}",
            f"target biology {target1} {target2} mechanism",
            f"clinical evidence {target1} {target2} cancer indication safety expression",
        ]
    else:
        parts = ["bispecific antibody target pair cancer"]
    if cancer_type:
        parts.append(f"cancer type {cancer_type}")
    if target1 and target2 and query.strip():
        parts.append(f"targets {target1} {target2}")
    if context:
        parts.append(context)
    return " ".join(p for p in parts if p)


def retrieve_query(
    query: str,
    top_k: int = 5,
    embedder: EmbeddingModel | None = None,
    store: VectorStore | None = None,
    *,
    cancer_type: str | None = None,
    target1: str | None = None,
    target2: str | None = None,
) -> list[dict[str, Any]]:
    """Return ranked evidence for a free-text query, or [] when the store is empty."""
    store = store or get_store()
    if store.count() == 0 or not query.strip():
        return []
    embedder = embedder or get_embedder()
    active = embedder.config_fingerprint()
    stored = store.fingerprints()
    if stored and stored != [active]:
        raise VectorStoreError(
            "vector store embeddings do not match the active embedder "
            f"(stored={stored}, active={active}); re-ingest the corpus with --reset"
        )
    query_vector = embedder.embed(query)
    # Fetch a bounded semantic candidate pool for reranking, then return the
    # requested top_k. This does not change the output count or add a cutoff.
    candidate_k = min(store.count(), max(top_k, top_k * 3))
    hits = store.search(query_vector, top_k=candidate_k)
    candidates = [_hit_to_evidence(hit) for hit in hits]
    ranked = rank_evidence(
        candidates, cancer_type=cancer_type, target1=target1, target2=target2
    )
    return ranked[:top_k]


def retrieve(
    target1: str,
    target2: str,
    context: str = "",
    top_k: int = 5,
    embedder: EmbeddingModel | None = None,
    store: VectorStore | None = None,
) -> list[dict[str, Any]]:
    """Legacy target-pair retrieval (kept for backward compatibility)."""
    return retrieve_query(
        build_query(target1, target2, context),
        top_k=top_k,
        embedder=embedder,
        store=store,
    )


def _hit_to_evidence(hit: dict[str, Any]) -> dict[str, Any]:
    metadata = hit.get("metadata", {}) or {}
    source_id = hit.get("source_id") or metadata.get("source_id")
    chunk_id = hit.get("chunk_id") or metadata.get("chunk_id") or hit.get("id")
    evidence = {
        "text": hit.get("text", ""),
        "title": hit.get("title", metadata.get("title", "untitled")),
        "source": hit.get("source", metadata.get("source", "unknown")),
        "url": hit.get("url", metadata.get("url")),
        "source_id": source_id,
        "chunk_id": chunk_id,
        "publication_date": hit.get("publication_date") or metadata.get("publication_date"),
        "metadata": metadata,
        "score": round(float(hit.get("score", 0.0)), 4),
    }
    return {**evidence, **assess_source_relevance(
        evidence,
        cancer_type=None,
        target1=None,
        target2=None,
    )}
