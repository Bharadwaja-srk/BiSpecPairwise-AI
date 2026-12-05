"""Deterministic citation validation: existence AND claim support.

Two independent checks:
- existence: every cited source id must be in the retrieved set;
- correctness: the supplied verbatim quote must occur in that source, and the
  claim must be semantically close to the cited chunk (embedding cosine).

The LLM is never trusted to mark its own claims as verified.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any

from rag.embeddings.embedder import EmbeddingModel


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", str(text or ""))
    text = text.lower()
    return re.sub(r"\s+", " ", text).strip()


def _cosine(a: list[float], b: list[float]) -> float:
    import math

    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(y * y for y in b)) or 1.0
    return dot / (na * nb)


def source_id_of(item: dict[str, Any]) -> str:
    return str(item.get("source_id") or f"chunk:{item.get('chunk_id') or 'unknown'}")


def validate_claims(
    claims: list[dict[str, Any]],
    evidence: list[dict[str, Any]],
    *,
    embedder: EmbeddingModel | None = None,
    support_threshold: float = 0.35,
    min_quote_chars: int = 25,
) -> dict[str, Any]:
    by_id: dict[str, list[str]] = {}
    for item in evidence:
        source_id = source_id_of(item)
        chunk_id = item.get("chunk_id")
        text = str(item.get("text", ""))
        by_id.setdefault(source_id, []).append(text)
        if chunk_id and f"chunk:{chunk_id}" != source_id:
            by_id.setdefault(f"chunk:{chunk_id}", []).append(text)

    validated: list[dict[str, Any]] = []
    unknown: list[str] = []
    existed = 0
    verified = 0

    for claim in claims:
        row = dict(claim)
        source_ids = [str(s) for s in (row.get("source_ids") or [])]
        quotes = row.get("quotes") or []
        nature = row.get("nature", "evidence")
        status: str | None = None
        detail = ""
        score: float | None = None

        missing = [sid for sid in source_ids if sid not in by_id]
        if missing:
            unknown.extend(missing)
            status = "unknown_source"
            detail = f"unknown source id(s): {', '.join(sorted(set(missing)))}"

        if nature == "evidence" and not source_ids:
            status = status or "unsupported"
            detail = detail or "evidence claim has no cited source"

        if status is None and source_ids:
            quoted_ids = {
                str(q.get("source_id"))
                for q in quotes
                if str(q.get("quote", "")).strip()
            }
            unquoted = [sid for sid in source_ids if sid not in quoted_ids]
            if unquoted:
                status = "quote_missing"
                detail = f"no quote supplied for source(s): {', '.join(sorted(set(unquoted)))}"

        if status is None and source_ids:
            existed += len(source_ids)
            matching_texts: set[str] = set()
            quote_problem = None
            for q in quotes:
                qid = str(q.get("source_id", ""))
                quote = normalize_text(q.get("quote", ""))
                if qid not in by_id:
                    quote_problem = quote_problem or f"quote cites unknown source {qid}"
                    continue
                if len(quote) < min_quote_chars:
                    quote_problem = quote_problem or "quote too short to verify"
                    continue
                matches = [text for text in by_id[qid] if quote in normalize_text(text)]
                if not matches:
                    quote_problem = quote_problem or f"quote not found verbatim in {qid}"
                if qid in source_ids:
                    matching_texts.update(matches)
            if quote_problem:
                status = "quote_mismatch" if "not found" in quote_problem else "quote_missing"
                detail = quote_problem
            else:
                if embedder is not None and matching_texts:
                    claim_vec = embedder.embed(str(row.get("claim", "")))
                    score = max(_cosine(claim_vec, embedder.embed(t)) for t in matching_texts)
                    if score < support_threshold:
                        status = "unsupported"
                        detail = (
                            f"claim similarity {score:.3f} below threshold "
                            f"{support_threshold:.2f}"
                        )
                if status is None:
                    status = "verified"
                    verified += 1
        elif status is None:
            detail = "no citations required for inference/hypothesis without sources"

        row["support_status"] = status
        row["support_detail"] = detail or None
        row["support_score"] = round(score, 4) if score is not None else None
        validated.append(row)

    counts: dict[str, int] = {}
    for row in validated:
        key = row.get("support_status") or "not_applicable"
        counts[key] = counts.get(key, 0) + 1

    return {
        "claims": validated,
        "citation_existence": {
            "cited_source_ids": sorted({s for c in claims for s in (c.get("source_ids") or [])}),
            "valid_source_ids": sorted({s for c in claims for s in (c.get("source_ids") or []) if s in by_id}),
            "unknown_source_ids": sorted(set(unknown)),
            "existed_checks": existed,
        },
        "claim_support": {
            "counts": counts,
            "verified": verified,
            "total": len(validated),
            "threshold": support_threshold,
            "method": "verbatim_quote+embedding_cosine" if embedder is not None else "verbatim_quote_only",
        },
    }
