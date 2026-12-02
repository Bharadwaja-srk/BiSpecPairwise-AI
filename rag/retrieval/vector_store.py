"""Replaceable local vector store: add_documents / search / delete / count.

Persistence is a JSON file (the repo's chosen pilot backend). Failures are
reported, never swallowed: a corrupt index raises ``VectorStoreError`` so the
service can surface a 503 instead of pretending retrieval worked.
"""

from __future__ import annotations

import json
import logging
import math
import os
import threading
import uuid
from typing import Any

logger = logging.getLogger(__name__)


class VectorStoreError(Exception):
    """Vector index could not be read, written, or is otherwise unusable."""


def _cosine(a: list[float], b: list[float]) -> float:
    if len(a) != len(b):
        # Never compare truncated vectors: that silently returns a meaningless
        # score when the index was built with a different embedding model.
        raise VectorStoreError(
            f"embedding dimension mismatch (query={len(a)}, stored={len(b)}); "
            "the index must be re-ingested with the active embedder"
        )
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(y * y for y in b)) or 1.0
    return dot / (na * nb)


class VectorStore:
    """In-memory store with optional JSON persistence (pilot-scale)."""

    def __init__(self, persist_path: str | None = None):
        self.persist_path = persist_path or os.getenv("VECTOR_STORE_PATH", "")
        self._docs: dict[str, dict] = {}
        self._lock = threading.RLock()
        if self.persist_path and os.path.exists(self.persist_path):
            self._load()

    def _load(self) -> None:
        try:
            with open(self.persist_path, encoding="utf-8") as f:
                rows = json.load(f)
            if not isinstance(rows, list):
                raise ValueError("vector store root must be a JSON list")
            with self._lock:
                for row in rows:
                    if not isinstance(row, dict) or "id" not in row:
                        raise ValueError("vector store row missing 'id'")
                    self._docs[str(row["id"])] = row
        except Exception as exc:
            raise VectorStoreError(
                f"failed to load vector store {self.persist_path}: {type(exc).__name__}: {exc}"
            ) from exc

    def _save(self) -> None:
        if not self.persist_path:
            return
        tmp_path = f"{self.persist_path}.tmp"
        try:
            directory = os.path.dirname(self.persist_path) or "."
            os.makedirs(directory, exist_ok=True)
            with self._lock:
                rows = list(self._docs.values())
                with open(tmp_path, "w", encoding="utf-8") as f:
                    json.dump(rows, f)
                    f.flush()
                    os.fsync(f.fileno())
            os.replace(tmp_path, self.persist_path)
        except Exception as exc:
            logger.error("failed to persist vector store: %s", exc)
            try:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
            except OSError:
                pass
            raise VectorStoreError(f"failed to persist vector store: {type(exc).__name__}") from exc

    def add_documents(self, docs: list[dict]) -> list[str]:
        ids: list[str] = []
        with self._lock:
            for d in docs:
                doc_id = d.get("id") or str(uuid.uuid4())
                self._docs[doc_id] = {**d, "id": doc_id}
                ids.append(doc_id)
            self._save()
        return ids

    def search(self, query_vector: list[float], top_k: int = 5) -> list[dict]:
        with self._lock:
            scored = [
                {**d, "score": _cosine(query_vector, d.get("vector", []))}
                for d in self._docs.values()
                if d.get("vector")
            ]
        scored.sort(key=lambda d: d["score"], reverse=True)
        return scored[: max(0, top_k)]

    def all_documents(self) -> list[dict]:
        with self._lock:
            return [{k: v for k, v in d.items() if k != "vector"} for d in self._docs.values()]

    def delete(self, doc_id: str) -> bool:
        with self._lock:
            removed = self._docs.pop(doc_id, None) is not None
            if removed:
                self._save()
        return removed

    def count(self) -> int:
        with self._lock:
            return len(self._docs)

    def fingerprints(self) -> list[str]:
        """Distinct embedding-config fingerprints present in the store."""
        with self._lock:
            return sorted(
                {str(d.get("embedding_config", "unknown")) for d in self._docs.values()}
            )

    def fingerprint_ok(self, fingerprint: str) -> bool:
        present = self.fingerprints()
        return not present or present == [fingerprint]

    def clear(self) -> None:
        with self._lock:
            self._docs.clear()
            self._save()
