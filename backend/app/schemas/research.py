"""Schemas for the first-class, ML-independent research endpoint.

`POST /api/research` is a thin proxy over the RAG service's `/research` route.
The backend validates the query, normalises the optional target pair, and
forwards an ML prediction snapshot **unchanged** (the LLM is only allowed to
interpret it). Nothing here fabricates evidence or scores.
"""

from __future__ import annotations

import re
from typing import Any, Dict, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

_INDICATION_MENTIONS = {
    "HCC": re.compile(r"\b(?:HCC|hepatocellular carcinoma)\b", re.IGNORECASE),
    "HNSCC": re.compile(r"\b(?:HNSCC|head[- ]and[- ]neck squamous cell carcinoma)\b", re.IGNORECASE),
    "NSCLC": re.compile(r"\b(?:NSCLC|non[- ]small[- ]cell(?: lung)?(?: cancer)?)\b", re.IGNORECASE),
    "PDAC": re.compile(r"\b(?:PDAC|pancreatic ductal adenocarcinoma)\b", re.IGNORECASE),
}


class ResearchRequest(BaseModel):
    """Free-text biomedical research query (no ML model required)."""

    query: str = Field(
        ...,
        min_length=3,
        max_length=2000,
        description="Biomedical question, e.g. 'CD274 + CTLA4 bispecific evidence in HCC'",
    )
    cancer_type: Optional[str] = Field(
        default=None, max_length=100, description="Optional indication (e.g. NSCLC, PDAC)"
    )
    target1: Optional[str] = Field(default=None, max_length=50)
    target2: Optional[str] = Field(default=None, max_length=50)
    top_k: int = Field(default=5, ge=1, le=20)
    prediction_information: Optional[Dict[str, Any]] = Field(
        default=None,
        description=(
            "Optional ML prediction snapshot. Forwarded verbatim to the report; "
            "the LLM is instructed not to change scores/ranks."
        ),
    )
    is_test_fixture: bool = Field(
        default=False,
        description="Mark the supplied prediction as a test fixture (never a real model result)",
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "query": "CD274 + CTLA4 bispecific antibody evidence in hepatocellular carcinoma",
                "cancer_type": "HCC",
                "target1": "CD274",
                "target2": "CTLA4",
                "top_k": 5,
            }
        }
    )

    @model_validator(mode="after")
    def _validate_pair(self) -> "ResearchRequest":
        self.query = self.query.strip()
        if not self.query:
            raise ValueError("query must be non-empty")
        if self.cancer_type is not None:
            self.cancer_type = self.cancer_type.strip().upper()
            if self.cancer_type not in _INDICATION_MENTIONS:
                raise ValueError("cancer_type must be HCC, HNSCC, NSCLC, or PDAC")
            mentioned = {name for name, pattern in _INDICATION_MENTIONS.items() if pattern.search(self.query)}
            if mentioned and mentioned != {self.cancer_type}:
                raise ValueError(
                    f"query indication(s) {', '.join(sorted(mentioned))} conflict with selected indication {self.cancer_type}"
                )
        if bool(self.target1) != bool(self.target2):
            raise ValueError("provide both target1 and target2, or neither")
        if self.target1 and self.target2:
            self.target1 = self.target1.strip().upper()
            self.target2 = self.target2.strip().upper()
            if not self.target1 or not self.target2:
                raise ValueError("target symbols must be non-empty")
            if self.target1 == self.target2:
                raise ValueError("target1 and target2 must differ")
        if self.prediction_information is not None:
            model = str(self.prediction_information.get("model") or "")
            if model.startswith("mock"):
                self.is_test_fixture = True
        return self
