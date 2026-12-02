"""Ingestion and persistence hardening (metadata loss / corruption regressions)."""

from __future__ import annotations

import json

import pytest

from rag.ingestion.chunking import chunk_document, chunk_documents, chunk_text
from rag.retrieval.vector_store import VectorStore, VectorStoreError


def test_chunking_preserves_source_id_at_top_level_and_in_metadata():
    doc = {
        "text": "word " * 900,
        "title": "A paper",
        "source": "paper",
        "url": "https://pubmed.ncbi.nlm.nih.gov/123",
        "source_id": "PMID:123",
        "publication_date": "2024-01-01",
        "metadata": {"journal": "J Test"},
    }
    chunks = chunk_document(doc, chunk_size=200, overlap=20)
    assert len(chunks) > 1
    for chunk in chunks:
        assert chunk["source_id"] == "PMID:123"
        assert chunk["metadata"]["source_id"] == "PMID:123"
        assert chunk["metadata"]["journal"] == "J Test"
        assert chunk["chunk_id"] == chunk["id"]
        assert chunk["metadata"]["chunk_id"] == chunk["chunk_id"]


def test_chunk_ids_are_deterministic_and_unique():
    doc = {"text": "x " * 600, "source_id": "S1"}
    a = chunk_document(doc, chunk_size=100, overlap=10)
    b = chunk_document(doc, chunk_size=100, overlap=10)
    assert [c["chunk_id"] for c in a] == [c["chunk_id"] for c in b]
    assert len({c["chunk_id"] for c in a}) == len(a)


def test_chunk_text_handles_empty_and_short_documents():
    assert chunk_text("") == []
    assert chunk_text("only a few words") == ["only a few words"]
    assert len(chunk_documents([{"text": "hello world"}])) == 1


def test_vector_store_roundtrip_and_delete(tmp_path):
    path = tmp_path / "store.json"
    store = VectorStore(str(path))
    ids = store.add_documents(
        [
            {"id": "a", "text": "alpha", "vector": [1.0, 0.0], "source_id": "PMID:1"},
            {"id": "b", "text": "beta", "vector": [0.0, 1.0], "source_id": "PMID:2"},
        ]
    )
    assert ids == ["a", "b"]
    assert store.count() == 2
    reloaded = VectorStore(str(path))
    assert reloaded.count() == 2
    assert reloaded.search([1.0, 0.0], top_k=1)[0]["id"] == "a"
    assert reloaded.delete("a") is True
    assert reloaded.delete("missing") is False
    assert VectorStore(str(path)).count() == 1


def test_search_rejects_dimension_mismatch(tmp_path):
    store = VectorStore(str(tmp_path / "dims.json"))
    store.add_documents([{"id": "a", "vector": [1.0, 0.0], "embedding_config": "fp"}])
    with pytest.raises(VectorStoreError):
        store.search([1.0, 0.0, 0.0])


def test_retrieve_rejects_fingerprint_mismatch(tmp_path):
    from rag.retrieval.retriever import retrieve_query

    store = VectorStore(str(tmp_path / "fp.json"))
    store.add_documents(
        [{"id": "a", "text": "x", "vector": [1.0, 0.0], "embedding_config": "old-fp"}]
    )

    class OtherEmbedder:
        provider = "other"
        dim = 2

        def embed(self, text):
            return [1.0, 0.0]

        def config_fingerprint(self):
            return "new-fp"

    with pytest.raises(VectorStoreError):
        retrieve_query("query", embedder=OtherEmbedder(), store=store)


def test_corrupt_vector_store_fails_loudly(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("{not a list}", encoding="utf-8")
    with pytest.raises(VectorStoreError):
        VectorStore(str(path))


def test_vector_store_rejects_rows_without_id(tmp_path):
    path = tmp_path / "bad_rows.json"
    path.write_text(json.dumps([{"text": "no id"}]), encoding="utf-8")
    with pytest.raises(VectorStoreError):
        VectorStore(str(path))


def test_fingerprint_guard_detects_embedding_config_change(tmp_path):
    store = VectorStore(str(tmp_path / "s.json"))
    store.add_documents([{"id": "a", "vector": [1.0], "embedding_config": "fp1"}])
    assert store.fingerprint_ok("fp1") is True
    assert store.fingerprint_ok("fp2") is False
