"""Real-provider smoke test (never part of the default mocked suite).

Run explicitly:
    set RUN_REAL_LLM=1
    set LLM_MODEL=qwen3:8b
    set OLLAMA_BASE_URL=http://localhost:11434
    pytest rag/tests/real -m real_llm -q

This test proves transport + structured-output parsing against a live Ollama
server. It does not claim scientific quality and does not fabricate evidence.
"""

from __future__ import annotations

import os

import pytest

pytestmark = pytest.mark.real_llm

RUN = os.getenv("RUN_REAL_LLM") == "1"


@pytest.mark.skipif(not RUN, reason="set RUN_REAL_LLM=1 to run against a live provider")
def test_live_ollama_returns_schema_valid_json():
    from rag.llm.llm_client import OllamaLLMClient

    model = os.getenv("LLM_MODEL", "qwen3:8b")
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    client = OllamaLLMClient(
        model,
        base_url,
        timeout=float(os.getenv("LLM_TIMEOUT", "300")),
        max_retries=0,
        max_tokens=80,
        structured="auto",
    )
    result = client.generate(
        'Return exactly one JSON object: {"ok": true}. No other text.',
        json_schema={
            "type": "object",
            "additionalProperties": False,
            "required": ["ok"],
            "properties": {"ok": {"type": "boolean"}},
        },
    )
    assert result["provider"] == "ollama"
    assert result["model"]
    assert result["json"] == {"ok": True}
