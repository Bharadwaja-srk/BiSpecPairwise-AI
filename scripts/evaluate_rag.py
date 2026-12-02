"""Evaluate retrieval against docs/rag_retrieval_evalset.json (Recall@k, MRR).

IMPORTANT: the checked-in evalset labels are marked `pending-manual`. This
script computes metrics against those labels but records the caveat in every
output. It is a smoke/observability tool, not proof of retrieval quality.

Usage:
    python scripts/evaluate_rag.py --top-k 5
    python scripts/evaluate_rag.py --rag-url http://localhost:8002 --top-k 5
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def _ranked_ids(results: list[dict[str, Any]]) -> list[str]:
    seen: list[str] = []
    for item in results:
        source_id = item.get("source_id")
        if source_id and source_id not in seen:
            seen.append(source_id)
    return seen


def _retrieve_local(query: str, top_k: int, store_path: Path) -> list[dict[str, Any]]:
    from rag.embeddings.embedder import get_embedder
    from rag.retrieval.retriever import retrieve_query
    from rag.retrieval.vector_store import VectorStore

    store = VectorStore(str(store_path))
    return retrieve_query(query, top_k=top_k, embedder=get_embedder(), store=store)


def _retrieve_http(query: str, top_k: int, rag_url: str) -> list[dict[str, Any]]:
    import httpx

    response = httpx.post(
        f"{rag_url.rstrip('/')}/retrieve",
        json={"query": query, "top_k": top_k},
        timeout=60.0,
    )
    response.raise_for_status()
    return response.json().get("results", [])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--evalset", type=Path, default=ROOT / "docs" / "rag_retrieval_evalset.json"
    )
    parser.add_argument(
        "--store-path",
        type=Path,
        default=Path(os.getenv("VECTOR_STORE_PATH") or ROOT / "data" / "vector_store" / "rag_store.json"),
    )
    parser.add_argument("--rag-url", default=None)
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument(
        "--out", type=Path, default=ROOT / "data" / "rag_corpus" / "rag_eval_report.json"
    )
    args = parser.parse_args()

    evalset = json.loads(args.evalset.read_text(encoding="utf-8"))
    pending_manual = "pending-manual" in json.dumps(evalset)
    rows: list[dict[str, Any]] = []

    for entry in evalset.get("queries", []):
        query = entry["query"]
        expected = list(entry.get("expected_sources", []))
        results = (
            _retrieve_http(query, args.top_k, args.rag_url)
            if args.rag_url
            else _retrieve_local(query, args.top_k, args.store_path)
        )
        ranked = _ranked_ids(results)
        hits = [sid for sid in expected if sid in ranked]
        first_rank = next(
            (ranked.index(sid) + 1 for sid in expected if sid in ranked), None
        )
        rows.append(
            {
                "query": query,
                "expected_sources": expected,
                "retrieved": ranked,
                "retrieved_count": len(ranked),
                "hits": hits,
                "recall_at_k": round(len(hits) / len(expected), 4) if expected else None,
                "reciprocal_rank": round(1 / first_rank, 4) if first_rank else 0.0,
                "label_status": entry.get("relevance", "unknown"),
            }
        )

    with_expected = [r for r in rows if r["expected_sources"]]
    mean_recall = (
        round(sum(r["recall_at_k"] for r in with_expected) / len(with_expected), 4)
        if with_expected
        else 0.0
    )
    mrr = (
        round(sum(r["reciprocal_rank"] for r in with_expected) / len(with_expected), 4)
        if with_expected
        else 0.0
    )
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "evalset": str(args.evalset),
        "top_k": args.top_k,
        "mode": "http" if args.rag_url else "local",
        "labels_pending_manual": pending_manual,
        "caveat": (
            "Labels are pending manual verification. Metrics are a smoke signal only; "
            "they are NOT evidence of retrieval quality and must not be cited as such."
            if pending_manual
            else "Labels were manually curated (verify before publication)."
        ),
        "queries": len(rows),
        "mean_recall_at_k": mean_recall,
        "mrr": mrr,
        "rows": rows,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"queries: {len(rows)}  recall@{args.top_k}: {mean_recall}  MRR: {mrr}")
    print(report["caveat"])
    for row in rows:
        print(
            f"- recall={row['recall_at_k']} mrr={row['reciprocal_rank']} "
            f"retrieved={row['retrieved_count']} :: {row['query']}"
        )
    print(f"\nwrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
