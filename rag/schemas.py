"""Pydantic v2 contracts for the RAG + LLM subsystem.

The legacy report keys (`summary`, `biological_interpretation`, ...) are kept
alongside the new, richer fields so existing backend/frontend consumers keep
working while the structured contract is adopted incrementally.
"""

from __future__ import annotations

from datetime import datetime, timezone
import re
from typing import Any, Literal, Optional
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, model_validator

ClaimNature = Literal["evidence", "inference", "hypothesis"]
EvidenceScope = Literal["direct", "indirect", "unclear"]
EvidenceRelevance = Literal["direct", "indirect", "unclear"]
EvidenceType = Literal[
    "clinical_trial", "in_vitro", "animal", "ex_vivo", "review", "regulatory",
    "mixed", "other", "unclear",
]
SupportStatus = Literal[
    "verified", "unsupported", "unknown_source", "quote_missing", "quote_mismatch"
]


class TargetPair(BaseModel):
    target1: str = Field(..., min_length=1, max_length=50)
    target2: str = Field(..., min_length=1, max_length=50)

    @model_validator(mode="after")
    def _normalized(self) -> "TargetPair":
        self.target1 = self.target1.strip().upper()
        self.target2 = self.target2.strip().upper()
        if self.target1 == self.target2:
            raise ValueError("target1 and target2 must differ")
        return self


class PredictionInfo(BaseModel):
    """ML prediction snapshot. Values are copied verbatim into the report."""

    model_config = ConfigDict(extra="allow")

    available: bool = False
    is_test_fixture: bool = False
    prediction_score: Optional[float] = None
    rank: Optional[int] = None
    model: Optional[str] = None
    model_version: Optional[str] = None
    features: dict[str, Any] = Field(default_factory=dict)
    feature_importance: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="before")
    @classmethod
    def _from_legacy(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data
        out = dict(data)
        if "prediction_score" not in out and "score" in out:
            out["prediction_score"] = out.get("score")
        if "model" in out and "model_version" not in out:
            out["model_version"] = out.get("model")
        if "available" not in out:
            out["available"] = out.get("prediction_score") is not None
        return out


class ResearchRequest(BaseModel):
    """Standalone biomedical research query (no ML model required)."""

    query: str = Field(..., min_length=3, max_length=2000)
    cancer_type: Optional[str] = Field(default=None, max_length=100)
    target1: Optional[str] = Field(default=None, max_length=50)
    target2: Optional[str] = Field(default=None, max_length=50)
    top_k: int = Field(default=5, ge=1, le=20)
    prediction_information: Optional[PredictionInfo] = None
    is_test_fixture: bool = False

    @model_validator(mode="after")
    def _pair(self) -> "ResearchRequest":
        if self.cancer_type is not None:
            self.cancer_type = self.cancer_type.strip().upper()
            if self.cancer_type not in {"HCC", "HNSCC", "NSCLC", "PDAC"}:
                raise ValueError("cancer_type must be HCC, HNSCC, NSCLC, or PDAC")
            mention_patterns = {
                "HCC": r"\b(?:HCC|hepatocellular carcinoma)\b",
                "HNSCC": r"\b(?:HNSCC|head[- ]and[- ]neck squamous cell carcinoma)\b",
                "NSCLC": r"\b(?:NSCLC|non[- ]small[- ]cell(?: lung)?(?: cancer)?)\b",
                "PDAC": r"\b(?:PDAC|pancreatic ductal adenocarcinoma)\b",
            }
            mentioned = {name for name, pattern in mention_patterns.items() if re.search(pattern, self.query, re.IGNORECASE)}
            if mentioned and mentioned != {self.cancer_type}:
                raise ValueError(
                    f"query indication(s) {', '.join(sorted(mentioned))} conflict with selected indication {self.cancer_type}"
                )
        if bool(self.target1) != bool(self.target2):
            raise ValueError("provide both target1 and target2, or neither")
        if self.target1 and self.target2:
            self.target1 = self.target1.strip().upper()
            self.target2 = self.target2.strip().upper()
            if self.target1 == self.target2:
                raise ValueError("target1 and target2 must differ")
        return self


class GenerateReportRequest(BaseModel):
    """Extended legacy payload (old 6 fields still accepted unchanged)."""

    target1: str = Field(..., min_length=1, max_length=50)
    target2: str = Field(..., min_length=1, max_length=50)
    prediction: dict[str, Any] = Field(default_factory=dict)
    features: dict[str, Any] = Field(default_factory=dict)
    feature_importance: dict[str, Any] = Field(default_factory=dict)
    discretized_features: dict[str, Any] = Field(default_factory=dict)

    # New optional fields (backward compatible)
    query: Optional[str] = Field(default=None, max_length=2000)
    cancer_type: Optional[str] = Field(default=None, max_length=100)
    context: str = Field(default="", max_length=4000)
    top_k: int = Field(default=5, ge=1, le=20)
    prediction_information: Optional[PredictionInfo] = None
    is_test_fixture: bool = False


class RetrieveRequest(BaseModel):
    target1: Optional[str] = Field(default=None, max_length=50)
    target2: Optional[str] = Field(default=None, max_length=50)
    query: Optional[str] = Field(
        default=None,
        max_length=2000,
        description="Optional free-text query; when absent a target-pair query is built",
    )
    context: str = Field(default="", max_length=4000)
    cancer_type: Optional[str] = Field(default=None, max_length=100)
    top_k: int = Field(default=5, ge=1, le=20)

    @model_validator(mode="after")
    def _need_input(self) -> "RetrieveRequest":
        if self.cancer_type is not None:
            self.cancer_type = self.cancer_type.strip().upper()
            if self.cancer_type not in {"HCC", "HNSCC", "NSCLC", "PDAC"}:
                raise ValueError("cancer_type must be HCC, HNSCC, NSCLC, or PDAC")
        if self.target1 or self.target2:
            if not (self.target1 and self.target2):
                raise ValueError("provide both target1 and target2, or neither")
            self.target1 = self.target1.strip().upper()
            self.target2 = self.target2.strip().upper()
            if self.target1 == self.target2:
                raise ValueError("target1 and target2 must differ")
        if not self.query and not (self.target1 and self.target2):
            raise ValueError("provide a query or a target pair")
        if self.query is not None:
            self.query = self.query.strip() or None
        return self


class DocumentIn(BaseModel):
    model_config = ConfigDict(extra="allow")

    text: str = Field(..., min_length=1)
    title: str = Field(default="untitled", max_length=500)
    source: str = Field(default="unknown", max_length=100)
    url: Optional[str] = Field(default=None, max_length=1000)
    source_id: Optional[str] = Field(default=None, max_length=200)
    publication_date: Optional[str] = Field(default=None, max_length=40)
    metadata: dict[str, Any] = Field(default_factory=dict)


class IngestRequest(BaseModel):
    documents: list[DocumentIn] = Field(..., min_length=1)
    chunk_size: int = Field(default=800, ge=100, le=4000)
    overlap: int = Field(default=100, ge=0, le=1000)


class ClaimQuote(BaseModel):
    source_id: str
    quote: str = ""


class ClaimCitation(BaseModel):
    claim_id: str
    section: str = "supporting_evidence"
    claim: str
    nature: ClaimNature = "evidence"
    evidence_scope: EvidenceScope = "unclear"
    model_evidence_scope: Optional[EvidenceScope] = None
    indication_relevance: EvidenceRelevance = "unclear"
    target_pair_relevance: EvidenceRelevance = "unclear"
    evidence_directness: EvidenceRelevance = "unclear"
    evidence_type: EvidenceType = "unclear"
    evidence_types: list[str] = Field(default_factory=lambda: ["unclear"])
    source_ids: list[str] = Field(default_factory=list)
    quotes: list[ClaimQuote] = Field(default_factory=list)
    support_status: Optional[SupportStatus] = None
    support_detail: Optional[str] = None
    support_score: Optional[float] = None


class EvidenceItem(BaseModel):
    model_config = ConfigDict(extra="allow")

    source_id: Optional[str] = None
    chunk_id: Optional[str] = None
    source_title: str
    source_type: str = "unknown"
    source_url: Optional[str] = None
    publication_date: Optional[str] = None
    snippet: str
    relevance_score: float = 0.0
    indication_relevance: EvidenceRelevance = "unclear"
    target_pair_relevance: EvidenceRelevance = "unclear"
    evidence_directness: EvidenceRelevance = "unclear"
    evidence_scope: EvidenceScope = "unclear"
    evidence_type: EvidenceType = "unclear"
    evidence_types: list[str] = Field(default_factory=list)
    trial_status_as_of: Optional[str] = None
    trial_status_freshness: Optional[str] = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class LLMReportPayload(BaseModel):
    """The exact object the LLM must return (validated before assembly)."""

    model_config = ConfigDict(extra="forbid")

    target_pair_explanation: str = Field(..., min_length=1)
    cancer_relevance: str = Field(..., min_length=1)
    mechanistic_rationale: str = Field(..., min_length=1)
    supporting_evidence: str = Field(..., min_length=1)
    ml_prediction_interpretation: str = ""
    limitations: list[str] = Field(..., min_length=1)
    final_summary: str = Field(..., min_length=1)
    claims: list[ClaimCitation] = Field(default_factory=list)
    confidence: Literal["high", "medium", "low"]



class GenerationMetadata(BaseModel):
    model_config = ConfigDict(extra="allow")

    request_id: str = Field(default_factory=lambda: str(uuid4()))
    provider: str
    model: str
    prompt_template_version: str
    retrieval: dict[str, Any] = Field(default_factory=dict)
    retrieved_source_ids: list[str] = Field(default_factory=list)
    retrieved_count: int = 0
    context_chars: int = 0
    truncated: bool = False
    started_at: str
    completed_at: str
    latency_ms: int
    status: str = "success"
    validation: dict[str, Any] = Field(default_factory=dict)
    tokens: dict[str, Any] = Field(default_factory=dict)
    retries: int = 0
    injection_flags: list[str] = Field(default_factory=list)
    is_test_fixture: bool = False


class ResearchReport(BaseModel):
    model_config = ConfigDict(extra="allow")

    report_id: str = Field(default_factory=lambda: str(uuid4()))
    query: str
    cancer_type: Optional[str] = None
    target_pair: Optional[TargetPair] = None
    prediction_information: Optional[PredictionInfo] = None

    evidence_summary: str
    biological_rationale: str
    cancer_relevance: str
    mechanism: str
    ml_prediction_interpretation: Optional[str] = None
    supporting_sources: list[EvidenceItem] = Field(default_factory=list)
    claims_and_citations: list[ClaimCitation] = Field(default_factory=list)
    llm_interpretation: str
    limitations: list[str]
    final_summary: str

    provider: str
    model: str
    generation_metadata: GenerationMetadata
    is_test_fixture: bool = False

    # Legacy-compatible aliases (populated by the pipeline)
    summary: str = ""
    biological_interpretation: str = ""
    mechanistic_rationale: str = ""
    safety_considerations: str = ""
    clinical_evidence: str = ""
    retrieved_evidence: list[EvidenceItem] = Field(default_factory=list)
    limitations_text: str = ""
    confidence: Literal["high", "medium", "low"] = "low"
    model_name: str = ""


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
