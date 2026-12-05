"""Ingest fetched evidence documents into the RAG vector store.

Two modes:
  local (default)  chunk -> embed -> local JSON store
  --rag-url URL    POST /ingest to a running RAG service

The script never invents documents: it reads `*.json` files produced by
`scripts/fetch_corpus.py` and reports exactly how many chunks were indexed.

Usage:
    python scripts/ingest_corpus.py --reset
    python scripts/ingest_corpus.py --rag-url http://localhost:8002 --reset
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

import httpx

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SKIP_FILES = {"fetch_report.json", "manifest_status.json", "ingest_report.json"}


def load_documents(corpus_dir: Path) -> list[dict[str, Any]]:
    """Load unique evidence sources, preferring curated derived versions."""
    documents: dict[str, dict[str, Any]] = {}

    for directory in (corpus_dir, corpus_dir / "derived"):
        seen_in_directory: set[str] = set()
        for path in sorted(directory.glob("*.json")):
            if path.name in SKIP_FILES:
                continue

            try:
                doc = json.loads(
                    path.read_text(encoding="utf-8-sig")
                )
            except json.JSONDecodeError as exc:
                print(f"[skip] {path.name}: invalid JSON ({exc})")
                continue

            if not isinstance(doc, dict) or not doc.get("text"):
                continue

            sid = doc.get("source_id")

            if not sid:
                print(f"[skip] {path.name}: missing source_id")
                continue

            if not isinstance(sid, str) or not sid.strip():
                raise ValueError(f"Invalid source_id in {path}")
            if sid in seen_in_directory:
                raise ValueError(f"Duplicate source_id {sid} in {directory}")
            seen_in_directory.add(sid)

            if sid in documents:
                print(f"[curated replacement] {sid}")

            documents[sid] = doc

    return list(documents.values())


def ingest_local(
    documents: list[dict[str, Any]],
    store_path: Path,
    chunk_size: int,
    overlap: int,
    reset: bool,
) -> dict[str, Any]:
    from rag.embeddings.embedder import get_embedder
    from rag.ingestion.chunking import chunk_documents
    from rag.retrieval.vector_store import VectorStore

    embedder = get_embedder()
    fingerprint = embedder.config_fingerprint()
    store = VectorStore(str(store_path))
    if reset and store.count():
        store.clear()
    if not store.fingerprint_ok(fingerprint):
        raise SystemExit(
            "Embedding configuration changed "
            f"(active={fingerprint}, stored={store.fingerprints()}). "
            "Re-run with --reset to rebuild the index."
        )
    chunks = chunk_documents(documents, chunk_size=chunk_size, overlap=overlap)
    for chunk in chunks:
        chunk["vector"] = embedder.embed(chunk["text"])
        chunk["embedding_config"] = fingerprint
        chunk["embedding_provenance"] = embedder.provenance()
    ids = store.add_documents(chunks)
    return {
        "mode": "local",
        "store_path": str(store_path),
        "documents": len(documents),
        "chunks": len(ids),
        "embedding_config": fingerprint,
        "embedding_provenance": embedder.provenance(),
    }


def ingest_http(
    documents: list[dict[str, Any]],
    rag_url: str,
    chunk_size: int,
    overlap: int,
    reset: bool,
    token: str | None,
) -> dict[str, Any]:
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    base = rag_url.rstrip("/")
    with httpx.Client(timeout=120.0, headers=headers) as client:
        if reset:
            response = client.delete(f"{base}/documents")
            if response.status_code >= 400:
                raise SystemExit(
                    f"reset failed HTTP {response.status_code}: {response.text[:300]}"
                )
        response = client.post(
            f"{base}/ingest",
            json={
                "documents": documents,
                "chunk_size": chunk_size,
                "overlap": overlap,
            },
        )
        if response.status_code >= 400:
            raise SystemExit(f"ingest failed HTTP {response.status_code}: {response.text[:500]}")
        body = response.json()
        return {"mode": "http", "rag_url": base, **body}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus-dir", type=Path, default=ROOT / "data" / "rag_corpus")
    parser.add_argument(
        "--store-path",
        type=Path,
        default=Path(os.getenv("VECTOR_STORE_PATH") or ROOT / "data" / "vector_store" / "rag_store.json"),
    )
    parser.add_argument("--rag-url", default=None)
    parser.add_argument("--ingest-token", default=os.getenv("RAG_INGEST_TOKEN"))
    parser.add_argument("--chunk-size", type=int, default=800)
    parser.add_argument("--overlap", type=int, default=100)
    parser.add_argument("--reset", action="store_true")
    args = parser.parse_args()

    if not args.corpus_dir.is_dir():
        raise SystemExit(f"corpus directory not found: {args.corpus_dir} (run fetch_corpus.py)")

    documents = load_documents(args.corpus_dir)
    if not documents:
        raise SystemExit(f"no documents found in {args.corpus_dir} (run fetch_corpus.py)")

    if args.rag_url:
        summary = ingest_http(
            documents,
            args.rag_url,
            args.chunk_size,
            args.overlap,
            args.reset,
            args.ingest_token,
        )
    else:
        summary = ingest_local(
            documents, args.store_path, args.chunk_size, args.overlap, args.reset
        )

    print(json.dumps(summary, indent=2))
    try:
        report_path = args.corpus_dir / "ingest_report.json"
        report_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
