"""Biomedical-aware chunking: every chunk preserves source metadata.

A chunk carries the same provenance identifiers as its source document
(``source_id``, ``url``, ``publication_date``) at BOTH the top level and in
``metadata``. Losing ``source_id`` here would make citation validation
impossible, so it is covered by a regression test.
"""

from __future__ import annotations

import hashlib
from typing import Any


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 100) -> list[str]:
    words = text.split()
    if not words:
        return []
    chunks, i = [], 0
    step = max(1, chunk_size - overlap)
    while i < len(words):
        chunks.append(" ".join(words[i : i + chunk_size]))
        if i + chunk_size >= len(words):
            break
        i += step
    return chunks


def _chunk_id(doc: dict[str, Any], index: int) -> str:
    base = str(doc.get("source_id") or doc.get("title") or "doc")
    digest = hashlib.sha1(f"{base}|{index}".encode("utf-8")).hexdigest()[:12]
    return f"chunk_{digest}"


def chunk_document(doc: dict[str, Any], chunk_size: int = 800, overlap: int = 100) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    source_id = doc.get("source_id")
    url = doc.get("url")
    publication_date = doc.get("publication_date")
    title = doc.get("title", "untitled")
    source = doc.get("source", "unknown")
    base_metadata = dict(doc.get("metadata", {}) or {})
    if source_id and "source_id" not in base_metadata:
        base_metadata["source_id"] = source_id
    if url and "url" not in base_metadata:
        base_metadata["url"] = url

    for idx, text in enumerate(chunk_text(doc.get("text", ""), chunk_size, overlap)):
        chunk_id = _chunk_id(doc, idx)
        out.append(
            {
                "id": chunk_id,
                "chunk_id": chunk_id,
                "text": text,
                "title": title,
                "source": source,
                "url": url,
                "source_id": source_id,
                "publication_date": publication_date,
                "metadata": {**base_metadata, "chunk_index": idx, "chunk_id": chunk_id},
            }
        )
    return out


def chunk_documents(docs: list[dict[str, Any]], chunk_size: int = 800, overlap: int = 100) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for d in docs:
        out.extend(chunk_document(d, chunk_size, overlap))
    return out
