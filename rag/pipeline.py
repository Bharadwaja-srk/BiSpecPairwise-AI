"""End-to-end RAG pipeline: retrieve -> context -> LLM -> citation validation.

Both the legacy ``/generate-report`` route and the new ``/research`` route use
this module, so the evidence, validation, and metadata logic cannot diverge.
"""

from __future__ import annotations

import logging
import time
from typing import Any
from uuid import uuid4

from pydantic import ValidationError

from rag.config import RAGConfig, get_config
from rag.embeddings.embedder import EmbeddingModel, EmbeddingConfigError, get_embedder
from rag.llm.llm_client import LLMClient, LLMError, get_llm_client, parse_json_payload
from rag.prompts.prompt_builder import REPORT_JSON_SCHEMA, build_messages, PROMPT_TEMPLATE_VERSION
from rag.retrieval import retriever
from rag.retrieval.relevance import aggregate_claim_relevance
from rag.schemas import (
    EvidenceItem,
    GenerateReportRequest,
    LLMReportPayload,
    PredictionInfo,
    ResearchRequest,
    utc_now_iso,
)
from rag.validation.citations import source_id_of, validate_claims
from rag.validation.safety import scan_evidence

logger = logging.getLogger(__name__)


def normalize_prediction(
    prediction_information: PredictionInfo | dict[str, Any] | None,
    legacy_prediction: dict[str, Any] | None = None,
    *,
    is_test_fixture: bool = False,
) -> dict[str, Any] | None:
    """Unify new and legacy prediction payloads; entitle fixtures explicitly."""
    if prediction_information is not None:
        data = (
            prediction_information.model_dump()
            if isinstance(prediction_information, PredictionInfo)
            else dict(prediction_information)
        )
    elif legacy_prediction:
        data = dict(legacy_prediction)
        if "prediction_score" not in data and "score" in data:
            data["prediction_score"] = data.get("score")
        if "model" in data and "model_version" not in data:
            data["model_version"] = data.get("model")
    else:
        return None

    model = str(data.get("model") or "")
    fixture = bool(
        is_test_fixture
        or data.get("is_test_fixture")
        or model.startswith("mock")
    )
    data["is_test_fixture"] = fixture
    data["available"] = data.get("prediction_score") is not None
    return data


def _evidence_items(evidence: list[dict[str, Any]]) -> list[dict[str, Any]]:
    items = []
    for item in evidence:
        items.append(
            EvidenceItem(
                source_id=item.get("source_id"),
                chunk_id=item.get("chunk_id"),
                source_title=str(item.get("title") or "untitled")[:500],
                source_type=str(item.get("source") or "unknown"),
                source_url=item.get("url"),
                publication_date=item.get("publication_date"),
                snippet=str(item.get("text", ""))[:1000],
                relevance_score=float(item.get("score", 0.0) or 0.0),
                indication_relevance=item.get("indication_relevance", "unclear"),
                target_pair_relevance=item.get("target_pair_relevance", "unclear"),
                evidence_directness=item.get("evidence_directness", "unclear"),
                evidence_scope=item.get("evidence_scope", "unclear"),
                evidence_type=item.get("evidence_type", "unclear"),
                evidence_types=item.get("evidence_types", []),
                trial_status_as_of=item.get("trial_status_as_of"),
                trial_status_freshness=item.get("trial_status_freshness"),
                metadata={
                    "source_id": item.get("source_id"),
                    "chunk_id": item.get("chunk_id"),
                    **(
                        {
                            "intervention_identity_evidence":
                                item["intervention_identity_evidence"]
                        }
                        if item.get("intervention_identity_evidence")
                        else {}
                    ),
                    **{k: v for k, v in (item.get("metadata") or {}).items() if k != "chunk_index"},
                },
            ).model_dump()
        )
    return items


def _has_insufficiency_limitation(limitations: list[str]) -> bool:
    for line in limitations:
        lowered = line.lower()
        if "evidence" in lowered and any(
            word in lowered for word in ("insufficient", "no retrieved", "limited", "conflict", "missing")
        ):
            return True
    return False


def _insufficiency_limitation() -> str:
    return "No retrieved evidence was available for this query; claims are not evidence-backed."



def _run(
    *,
    query: str,
    cancer_type: str | None,
    target_pair: dict[str, str] | None,
    prediction: dict[str, Any] | None,
    features: dict[str, Any],
    feature_importance: dict[str, Any],
    discretized: dict[str, str],
    top_k: int,
    config: RAGConfig,
    llm: LLMClient | None,
    embedder: EmbeddingModel | None,
    store: retriever.VectorStore | None,
) -> dict[str, Any]:
    started_at = utc_now_iso()
    started = time.perf_counter()
    top_k = max(1, min(int(top_k), config.max_top_k))

    target1 = (target_pair or {}).get("target1")
    target2 = (target_pair or {}).get("target2")
    retrieval_query = retriever.build_query(
        target1 or "",
        target2 or "",
        "",
        cancer_type=cancer_type or "",
        query=query,
    )

    evidence = retriever.retrieve_query(
        retrieval_query,
        top_k=top_k,
        embedder=embedder,
        store=store,
        cancer_type=cancer_type,
        target1=target1,
        target2=target2,
    )
    evidence_ids = [source_id_of(e) for e in evidence]
    injection_flags = scan_evidence(evidence)

    messages, prompt_meta = build_messages(
        query=query,
        evidence=evidence,
        cancer_type=cancer_type,
        target1=target1,
        target2=target2,
        prediction=prediction,
        features=features,
        feature_importance=feature_importance,
        discretized=discretized,
        max_context_chars=config.max_context_chars,
    )
    visible_evidence = prompt_meta["visible_evidence"]

    if config.log_prompts:  # operator opt-in; retrieved text may be sensitive
        logger.debug("LLM prompt payload (RAG_LOG_PROMPTS=true): %s", messages)

    client = llm or get_llm_client()
    llm_started = time.perf_counter()
    result = client.generate(messages, json_schema=REPORT_JSON_SCHEMA)
    llm_latency_ms = int((time.perf_counter() - llm_started) * 1000)

    payload = result.get("json")
    if payload is None:
        payload = parse_json_payload(str(result.get("text", "")))
    try:
        validated = LLMReportPayload.model_validate(payload)
    except ValidationError as exc:
        first = exc.errors()[0] if exc.errors() else {}
        where = ".".join(str(p) for p in first.get("loc", [])) or "payload"
        raise LLMError(
            f"LLM report failed schema validation at {where}: {first.get('msg', 'invalid')}",
            "invalid_response",
        ) from exc

    limitations = [str(x).strip() for x in validated.limitations if str(x).strip()]
    if not limitations:
        limitations = ["The model returned no explicit limitations; treat results as provisional."]
    if not visible_evidence:
        if not _has_insufficiency_limitation(limitations):
            limitations.append(_insufficiency_limitation())

    claims = [c.model_dump() for c in validated.claims]
    for claim in claims:
        llm_scope = claim.get("evidence_scope")
        relevance = aggregate_claim_relevance(claim, visible_evidence)
        if llm_scope and llm_scope != relevance["evidence_directness"]:
            claim["model_evidence_scope"] = llm_scope
        claim.update(relevance)

    if target_pair and cancer_type:
        relevant_preclinical = any(
            item.get("indication_relevance") == "direct"
            and item.get("target_pair_relevance") == "direct"
            and bool(set(item.get("evidence_types", [])) & {"in_vitro", "animal", "ex_vivo", "mixed"})
            for item in evidence
        )
        preclinical_note = (
            "No relevant in-vitro, animal, or ex-vivo source was identified among the retrieved documents for this indication and target pair. "
            "This describes the retrieved set, not the entirety of published research."
        )
        if not relevant_preclinical and not any("preclinical" in note.lower() for note in limitations):
            limitations.append(preclinical_note)
    citation_embedder: EmbeddingModel | None = embedder
    embedder_note = "provided"
    if claims and any(c.get("source_ids") for c in claims) and citation_embedder is None:
        try:
            citation_embedder = get_embedder()
            embedder_note = "loaded"
        except EmbeddingConfigError:
            citation_embedder = None
            embedder_note = "unavailable: quote-only support check"

    validation = validate_claims(
        claims,
        visible_evidence,
        embedder=citation_embedder,
        support_threshold=config.citation_support_threshold,
        min_quote_chars=config.min_quote_chars,
    )
    validation["embedder"] = embedder_note
    validation["injection_flag_count"] = len(injection_flags)
    validation["retrieval_empty"] = not evidence
    validation["prompt_evidence_empty"] = not visible_evidence
    validation["status"] = (
        "warnings"
        if (
            validation["citation_existence"]["unknown_source_ids"]
            or any(
                c.get("support_status") in ("unsupported", "quote_mismatch", "quote_missing")
                for c in validation["claims"]
            )
        )
        else "passed"
    )

    evidence_items = _evidence_items(evidence)
    provider = str(result.get("provider") or getattr(client, "provider", "unknown"))
    model = str(result.get("model") or getattr(client, "model", "unknown"))
    completed_at = utc_now_iso()
    latency_ms = int((time.perf_counter() - started) * 1000)

    report: dict[str, Any] = {
        "report_id": str(uuid4()),
        "query": query,
        "cancer_type": cancer_type,
        "requested_cancer_type": cancer_type,
        "target_pair": target_pair,
        "prediction_information": prediction,
        "evidence_summary": validated.supporting_evidence,
        "biological_rationale": validated.target_pair_explanation,
        "cancer_relevance": validated.cancer_relevance,
        "mechanism": validated.mechanistic_rationale,
        "ml_prediction_interpretation": validated.ml_prediction_interpretation or None,
        "supporting_sources": evidence_items,
        "claims_and_citations": validation["claims"],
        "llm_interpretation": validated.final_summary,
        "limitations": limitations,
        "final_summary": validated.final_summary,
        "provider": provider,
        "model": model,
        "generation_metadata": {
            "request_id": str(uuid4()),
            "provider": provider,
            "model": model,
            "prompt_template_version": PROMPT_TEMPLATE_VERSION,
            "retrieval": {
                "query": retrieval_query,
                "top_k": top_k,
                "embedding_provider": getattr(embedder, "provider", config.embedding_provider),
                "embedding_fingerprint": (
                    embedder.config_fingerprint() if embedder is not None else None
                ),
                "store_fingerprints": store.fingerprints() if store is not None else None,
                "retrieved_count": len(evidence),
                "scores": [round(float(e.get("score", 0.0)), 4) for e in evidence],
                "reranked_scores": [e.get("retrieval_rank_score") for e in evidence],
                "relevance_dimensions": [
                    {
                        "source_id": source_id_of(e),
                        "indication": e.get("indication_relevance"),
                        "target_pair": e.get("target_pair_relevance"),
                        "directness": e.get("evidence_directness"),
                        "evidence_type": e.get("evidence_type"),
                        "trial_status_as_of": e.get("trial_status_as_of"),
                        "trial_status_freshness": e.get("trial_status_freshness"),
                    }
                    for e in evidence
                ],
            },
            "retrieved_source_ids": evidence_ids,
            "prompt_source_ids": prompt_meta["evidence_ids"],
            "prompt_evidence_count": len(visible_evidence),
            "retrieved_count": len(evidence),
            "context_chars": prompt_meta["context_chars"],
            "truncated": prompt_meta["truncated"],
            "started_at": started_at,
            "completed_at": completed_at,
            "latency_ms": latency_ms,
            "llm_latency_ms": llm_latency_ms,
            "status": "success",
            "validation": validation,
            "tokens": {
                "prompt_tokens": result.get("prompt_tokens"),
                "completion_tokens": result.get("completion_tokens"),
                "total_tokens": result.get("total_tokens"),
            },
            "retries": int(result.get("retries", 0) or 0),
            "injection_flags": injection_flags,
            "is_test_fixture": bool((prediction or {}).get("is_test_fixture")),
        },
        "is_test_fixture": bool((prediction or {}).get("is_test_fixture")),
        # Legacy-compatible keys
        "summary": validated.final_summary,
        "biological_interpretation": validated.target_pair_explanation,
        "mechanistic_rationale": validated.mechanistic_rationale,
        "safety_considerations": (
            "No tumor-vs-normal safety assessment was performed as part of this report; "
            "absence of a safety signal here is not evidence of safety."
        ),
        "clinical_evidence": validated.supporting_evidence,
        "retrieved_evidence": evidence_items,
        "limitations_text": "\n".join(limitations),
        "confidence": validated.confidence,
        "model_name": model,
    }
    return report


def research(
    request: ResearchRequest,
    *,
    llm: LLMClient | None = None,
    embedder: EmbeddingModel | None = None,
    store: Any | None = None,
    config: RAGConfig | None = None,
) -> dict[str, Any]:
    """ML-independent research query."""
    config = config or get_config()
    target_pair = (
        {"target1": request.target1, "target2": request.target2}
        if request.target1 and request.target2
        else None
    )
    prediction = normalize_prediction(
        request.prediction_information, is_test_fixture=request.is_test_fixture
    )
    return _run(
        query=request.query,
        cancer_type=request.cancer_type,
        target_pair=target_pair,
        prediction=prediction,
        features=(prediction or {}).get("features", {}),
        feature_importance=(prediction or {}).get("feature_importance", {}),
        discretized={},
        top_k=request.top_k,
        config=config,
        llm=llm,
        embedder=embedder,
        store=store,
    )


def generate_report(
    request: GenerateReportRequest,
    *,
    llm: LLMClient | None = None,
    embedder: EmbeddingModel | None = None,
    store: Any | None = None,
    config: RAGConfig | None = None,
) -> dict[str, Any]:
    """Legacy ML-driven report (same pipeline, extra feature context)."""
    config = config or get_config()
    target1, target2 = request.target1.upper(), request.target2.upper()
    prediction = normalize_prediction(
        request.prediction_information,
        request.prediction,
        is_test_fixture=request.is_test_fixture,
    )
    query = request.query or (
        f"Assess bispecific antibody target pair {target1} + {target2}"
        + (f" in {request.cancer_type}" if request.cancer_type else "")
    )
    return _run(
        query=query,
        cancer_type=request.cancer_type,
        target_pair={"target1": target1, "target2": target2},
        prediction=prediction,
        features=request.features,
        feature_importance=request.feature_importance,
        discretized=request.discretized_features,
        top_k=request.top_k,
        config=config,
        llm=llm,
        embedder=embedder,
        store=store,
    )
