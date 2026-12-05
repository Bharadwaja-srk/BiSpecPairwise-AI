"""Provider selection, retries, and error mapping (mocked transport only)."""

from __future__ import annotations

import json

import httpx
import pytest
import respx

from rag.config import RAGConfig, get_config
from rag.llm.llm_client import (
    LLMError,
    MockLLMClient,
    OllamaLLMClient,
    OpenAICompatibleClient,
    build_client,
    get_llm_client,
    parse_json_payload,
)

SCHEMA = {"type": "object", "properties": {"ok": {"type": "string"}}}
OPENAI_REPLY = {
    "model": "gpt-4o-mini",
    "choices": [{"message": {"content": json.dumps({"ok": "yes"})}}],
    "usage": {"prompt_tokens": 11, "completion_tokens": 5, "total_tokens": 16},
}


def _openai_client(**kwargs) -> OpenAICompatibleClient:
    return OpenAICompatibleClient(
        "openai",
        "gpt-4o-mini",
        "sk-test-secret",
        "https://api.openai.test/v1",
        5.0,
        max_retries=kwargs.pop("max_retries", 2),
        backoff=0.0,
        **kwargs,
    )


def test_unset_provider_is_config_error(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    with pytest.raises(LLMError) as exc:
        get_llm_client()
    assert exc.value.code == "config_error"
    assert "LLM_PROVIDER" in str(exc.value)


def test_openai_requires_api_key(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    with pytest.raises(LLMError) as exc:
        get_llm_client()
    assert exc.value.code == "config_error"
    assert "OPENAI_API_KEY" in str(exc.value)


def test_mock_requires_explicit_provider(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "mock")
    assert isinstance(get_llm_client(), MockLLMClient)


def test_unknown_provider_is_rejected(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "magic")
    with pytest.raises(LLMError) as exc:
        get_llm_client()
    assert exc.value.code == "config_error"


def test_mock_provider_forbidden_in_production():
    config = RAGConfig(environment="production", llm_provider="mock")
    errors = config.validate()
    assert any("forbidden in production" in e for e in errors)


def test_build_client_openrouter_headers():
    config = RAGConfig(
        llm_provider="openrouter",
        llm_model="openai/gpt-4o-mini",
        openrouter_api_key="or-secret",
        openrouter_site_url="https://bspai.example",
        openrouter_app_name="BSPAI",
    )
    client = build_client(config)
    headers = client._headers()  # noqa: SLF001 - transport contract test
    assert headers["Authorization"] == "Bearer or-secret"
    assert headers["HTTP-Referer"] == "https://bspai.example"
    assert headers["X-Title"] == "BSPAI"


@respx.mock
def test_openai_request_and_structured_response():
    route = respx.post("https://api.openai.test/v1/chat/completions").mock(
        return_value=httpx.Response(200, json=OPENAI_REPLY)
    )
    out = _openai_client().generate(
        [{"role": "system", "content": "sys"}, {"role": "user", "content": "hi"}],
        json_schema=SCHEMA,
    )
    assert out["json"] == {"ok": "yes"}
    assert out["model"] == "gpt-4o-mini"
    assert out["prompt_tokens"] == 11
    body = json.loads(route.calls[0].request.content)
    assert body["response_format"]["type"] == "json_schema"
    assert body["response_format"]["json_schema"]["strict"] is True
    assert "sk-test-secret" not in json.dumps(out)


@respx.mock
def test_500_is_retried_then_succeeds():
    route = respx.post("https://api.openai.test/v1/chat/completions").mock(
        side_effect=[httpx.Response(500), httpx.Response(200, json=OPENAI_REPLY)]
    )
    out = _openai_client().generate("hello", json_schema=SCHEMA)
    assert out["retries"] == 1
    assert route.call_count == 2


@respx.mock
def test_429_is_retried_and_exhaustion_raises():
    route = respx.post("https://api.openai.test/v1/chat/completions").mock(
        return_value=httpx.Response(429, headers={"Retry-After": "0"})
    )
    with pytest.raises(LLMError) as exc:
        _openai_client(max_retries=1).generate("hello")
    assert exc.value.code == "rate_limit"
    assert route.call_count == 2


@respx.mock
def test_auth_error_is_not_retried():
    route = respx.post("https://api.openai.test/v1/chat/completions").mock(
        return_value=httpx.Response(401)
    )
    with pytest.raises(LLMError) as exc:
        _openai_client(max_retries=3).generate("hello")
    assert exc.value.code == "auth_error"
    assert route.call_count == 1


@respx.mock
def test_timeout_maps_to_controlled_error():
    route = respx.post("https://api.openai.test/v1/chat/completions").mock(
        side_effect=httpx.ReadTimeout("slow")
    )
    with pytest.raises(LLMError) as exc:
        _openai_client(max_retries=0).generate("hello")
    assert exc.value.code == "timeout"
    assert route.call_count == 1


@respx.mock
def test_truncated_openai_response_is_not_parsed_as_json():
    reply = {
        "model": "m",
        "choices": [
            {"message": {"content": '{"ok": "unterminated'}, "finish_reason": "length"}
        ],
    }
    respx.post("https://api.openai.test/v1/chat/completions").mock(
        return_value=httpx.Response(200, json=reply)
    )
    with pytest.raises(LLMError) as exc:
        _openai_client().generate("hello", json_schema=SCHEMA)
    assert exc.value.code == "truncated_response"


@respx.mock
def test_non_json_model_output_is_rejected():
    reply = {
        "model": "m",
        "choices": [{"message": {"content": "not json"}}],
    }
    respx.post("https://api.openai.test/v1/chat/completions").mock(
        return_value=httpx.Response(200, json=reply)
    )
    with pytest.raises(LLMError) as exc:
        _openai_client().generate("hello", json_schema=SCHEMA)
    assert exc.value.code == "invalid_response"


def test_code_fenced_json_is_accepted():
    assert parse_json_payload("```json\n{\"a\": 1}\n```") == {"a": 1}


@respx.mock
def test_ollama_payload_disables_qwen_thinking_and_uses_schema():
    route = respx.post("http://localhost:11434/api/chat").mock(
        return_value=httpx.Response(
            200,
            json={
                "model": "qwen3:8b",
                "message": {"content": json.dumps({"ok": "yes"})},
                "prompt_eval_count": 7,
                "eval_count": 3,
            },
        )
    )
    client = OllamaLLMClient("qwen3:8b", "http://localhost:11434", 5.0, max_retries=0)
    out = client.generate("TARGETS: A + B", json_schema=SCHEMA)
    assert out["json"] == {"ok": "yes"}
    payload = json.loads(route.calls[0].request.content)
    assert payload["think"] is False
    assert payload["format"] == SCHEMA
    assert payload["stream"] is False


def test_llm_max_tokens_config_reaches_ollama_num_predict(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setenv("LLM_MODEL", "qwen3:8b")
    monkeypatch.setenv("LLM_MAX_TOKENS", "3072")

    config = get_config()
    client = build_client(config)
    payload = client._payload([{"role": "user", "content": "test"}], None)

    assert config.llm_max_tokens == 3072
    assert payload["options"]["num_predict"] == 3072


@respx.mock
def test_ollama_truncated_response_is_explicit():
    respx.post("http://localhost:11434/api/chat").mock(
        return_value=httpx.Response(
            200,
            json={
                "model": "qwen3:8b",
                "message": {"content": '{"ok": "unterminated'},
                "done_reason": "length",
            },
        )
    )
    client = OllamaLLMClient("qwen3:8b", "http://localhost:11434", 5.0, max_retries=0)
    with pytest.raises(LLMError) as exc:
        client.generate("hello", json_schema=SCHEMA)
    assert exc.value.code == "truncated_response"
    assert "increase LLM_MAX_TOKENS" in str(exc.value)


@respx.mock
def test_ollama_missing_model_is_not_retried():
    route = respx.post("http://localhost:11434/api/chat").mock(
        return_value=httpx.Response(404)
    )
    client = OllamaLLMClient("missing", "http://localhost:11434", 5.0, max_retries=2)
    with pytest.raises(LLMError) as exc:
        client.generate("hello")
    assert exc.value.code == "model_unavailable"
    assert route.call_count == 1


def test_config_safe_summary_never_exposes_keys():
    config = RAGConfig(
        llm_provider="openai",
        openai_api_key="sk-super-secret",
        llm_model="gpt-4o-mini",
    )
    summary = config.safe_summary()
    assert summary["api_key_present"] is True
    assert "sk-super-secret" not in json.dumps(summary)
