"""Provider-independent LLM clients (OpenAI, OpenRouter, Ollama, explicit mock).

Design rules enforced here:
- selection is environment-driven (``LLM_PROVIDER``); unset is a config error,
  never a silent mock;
- retries only for transient failures (timeout/connect/429/5xx), with
  exponential backoff and ``Retry-After`` support;
- no provider switching after a failure;
- API keys stay in memory and are never logged or returned.
"""

from __future__ import annotations

import json
import logging
import os
import random
import re
import time
from typing import Any

from rag.config import RAGConfig, get_config

logger = logging.getLogger(__name__)


class LLMError(Exception):
    """Controlled provider error with a stable machine-readable code."""

    def __init__(self, message: str, code: str = "llm_error", status_code: int | None = None):
        super().__init__(message)
        self.code = code
        self.status_code = status_code


def _normalize_messages(prompt: str | list[dict[str, Any]]) -> list[dict[str, str]]:
    if isinstance(prompt, str):
        return [{"role": "user", "content": prompt}]
    messages = []
    for item in prompt:
        role = str(item.get("role", "user"))
        if role not in ("system", "user", "assistant"):
            role = "user"
        messages.append({"role": role, "content": str(item.get("content", ""))})
    return messages


def _strip_code_fence(text: str) -> str:
    text = text.strip()
    match = re.match(r"^```(?:json)?\s*(.*?)\s*```$", text, re.S | re.I)
    return match.group(1).strip() if match else text


def parse_json_payload(text: str) -> dict[str, Any]:
    """Parse an LLM JSON response, tolerating a surrounding markdown fence."""
    candidate = _strip_code_fence(text)
    try:
        data = json.loads(candidate)
    except json.JSONDecodeError as exc:
        raise LLMError(
            f"LLM response was not valid JSON ({exc.msg} at char {exc.pos})",
            "invalid_response",
        ) from exc
    if not isinstance(data, dict):
        raise LLMError("LLM JSON response must be an object", "invalid_response")
    return data


def _retry_after_seconds(response: Any) -> float | None:
    raw = response.headers.get("Retry-After") if getattr(response, "headers", None) else None
    try:
        return max(0.0, float(raw)) if raw is not None else None
    except (TypeError, ValueError):
        return None


class LLMClient:
    provider: str = "base"
    model: str = "base"

    def generate(
        self,
        prompt: str | list[dict[str, Any]],
        *,
        json_schema: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        raise NotImplementedError

    def describe(self) -> dict[str, Any]:
        return {"provider": self.provider, "model": self.model}


class MockLLMClient(LLMClient):
    """Deterministic, clearly-labelled output. Dev/tests only."""

    provider = "mock"
    model = "mock-llm"

    def generate(
        self,
        prompt: str | list[dict[str, Any]],
        *,
        json_schema: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        started = time.perf_counter()
        messages = _normalize_messages(prompt)
        first = next(
            (ln for ln in messages[-1]["content"].splitlines() if ln.startswith("TARGETS:")),
            "TARGETS: ?",
        )
        if json_schema is not None:
            payload = {
                "target_pair_explanation": f"MOCK output for {first}. Not real biology.",
                "cancer_relevance": "MOCK: no evidence was retrieved; not a clinical claim.",
                "mechanistic_rationale": "MOCK: mechanism placeholder; verification unavailable.",
                "supporting_evidence": "MOCK: no retrieved sources are cited.",
                "ml_prediction_interpretation": "",
                "limitations": [
                    "Mock LLM output; not real biomedical interpretation.",
                    "No retrieved evidence was used.",
                ],
                "final_summary": "MOCK summary. Configure a real LLM provider for production.",
                "claims": [],
                "confidence": "low",
            }
            text = json.dumps(payload)
        else:
            text = (
                f"## summary\nMock research summary for {first}. No clinical claims made.\n"
                "## biological_interpretation\nMock: interpretation placeholder derived from discretized features.\n"
                "## mechanistic_rationale\nMock: pathway/embedding rationale placeholder.\n"
                "## safety_considerations\nMock: safety requires real tumor/normal data; none claimed.\n"
                "## clinical_evidence\nMock: no retrieved trials; no efficacy claimed.\n"
                "## limitations\n- Mock LLM output; not real biology.\n- ML score is not a clinical probability.\n"
                "## confidence\nlow"
            )
        return {
            "text": text,
            "model": self.model,
            "provider": self.provider,
            "prompt_tokens": len(" ".join(m["content"] for m in messages)) // 4,
            "completion_tokens": 120,
            "json": json.loads(text) if json_schema is not None else None,
            "latency_ms": int((time.perf_counter() - started) * 1000),
            "retries": 0,
        }


class OpenAICompatibleClient(LLMClient):
    """OpenAI and OpenRouter (both expose the /chat/completions contract)."""

    def __init__(
        self,
        provider: str,
        model: str,
        api_key: str,
        base_url: str,
        timeout: float = 60.0,
        *,
        max_retries: int = 2,
        backoff: float = 0.5,
        max_tokens: int = 3072,
        temperature: float = 0.2,
        structured: str = "auto",
        extra_headers: dict[str, str] | None = None,
    ):
        self.provider = provider
        self.model = model
        self._key = api_key
        self._url = base_url.rstrip("/") + "/chat/completions"
        self._timeout = timeout
        self._max_retries = max_retries
        self._backoff = backoff
        self._max_tokens = max_tokens
        self._temperature = temperature
        self._structured = structured
        self._extra_headers = dict(extra_headers or {})

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._key}",
            "Content-Type": "application/json",
            **self._extra_headers,
        }

    def _response_format(self, json_schema: dict[str, Any] | None) -> dict[str, Any] | None:
        if json_schema is None or self._structured == "text":
            return None
        mode = self._structured
        if mode == "auto":
            mode = "json_schema" if self.provider == "openai" else "json_object"
        if mode == "json_schema":
            return {
                "type": "json_schema",
                "json_schema": {"name": "bspai_report", "strict": True, "schema": json_schema},
            }
        if mode == "json_object":
            return {"type": "json_object"}
        return None

    def generate(
        self,
        prompt: str | list[dict[str, Any]],
        *,
        json_schema: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        import httpx

        messages = _normalize_messages(prompt)
        if not any(m["content"].strip() for m in messages):
            raise LLMError("empty prompt: nothing to interpret", "empty_response")
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": self._temperature,
            "max_tokens": self._max_tokens,
        }
        response_format = self._response_format(json_schema)
        if response_format is not None:
            payload["response_format"] = response_format

        started = time.perf_counter()
        last_error: LLMError | None = None
        attempts = 0
        for attempt in range(self._max_retries + 1):
            attempts = attempt + 1
            response = None
            try:
                response = httpx.post(
                    self._url,
                    headers=self._headers(),
                    json=payload,
                    timeout=self._timeout,
                )
            except httpx.TimeoutException as exc:
                last_error = LLMError(
                    f"LLM request timed out after {self._timeout}s ({self.provider})",
                    "timeout",
                )
                last_error.__cause__ = exc
            except Exception as exc:  # connect/network/DNS
                last_error = LLMError(
                    f"LLM provider unreachable ({self.provider}): {type(exc).__name__}",
                    "provider_unavailable",
                )
                last_error.__cause__ = exc
            else:
                if response.status_code in (429,) or response.status_code >= 500:
                    last_error = LLMError(
                        f"LLM provider transient error HTTP {response.status_code} ({self.provider})",
                        "rate_limit" if response.status_code == 429 else "provider_error",
                        response.status_code,
                    )
                elif response.status_code == 401:
                    raise LLMError("LLM authentication failed (check API key)", "auth_error", 401)
                elif response.status_code >= 400:
                    raise LLMError(
                        f"LLM provider rejected the request HTTP {response.status_code} ({self.provider})",
                        "provider_error",
                        response.status_code,
                    )
                else:
                    return self._parse(response, json_schema, started, attempt)

            if attempt < self._max_retries:
                delay = _retry_after_seconds(response) if response is not None else None
                if delay is None:
                    delay = self._backoff * (2 ** attempt)
                delay += random.uniform(0, self._backoff / 2)
                logger.warning(
                    "LLM retry %d/%d in %.2fs (%s, code=%s)",
                    attempts, self._max_retries, delay, self.provider, last_error.code,
                )
                time.sleep(delay)

        if last_error is not None:
            last_error.args = (f"{last_error} after {attempts} attempt(s)",)
            raise last_error
        raise LLMError("LLM request failed", "provider_error")

    def _parse(
        self,
        response: Any,
        json_schema: dict[str, Any] | None,
        started: float,
        attempt: int,
    ) -> dict[str, Any]:
        try:
            data = response.json()
            text = data["choices"][0]["message"]["content"]
            finish_reason = data["choices"][0].get("finish_reason")
        except Exception as exc:
            raise LLMError("LLM returned a malformed response", "malformed_response") from exc
        if not (text or "").strip():
            raise LLMError("LLM returned an empty response", "empty_response")
        if finish_reason == "length":
            raise LLMError(
                "LLM response was truncated at max_tokens; increase LLM_MAX_TOKENS",
                "truncated_response",
            )
        usage = data.get("usage", {}) or {}
        parsed = parse_json_payload(text) if json_schema is not None else None
        return {
            "text": text,
            "json": parsed,
            "model": data.get("model") or self.model,
            "provider": self.provider,
            "prompt_tokens": usage.get("prompt_tokens"),
            "completion_tokens": usage.get("completion_tokens"),
            "total_tokens": usage.get("total_tokens"),
            "latency_ms": int((time.perf_counter() - started) * 1000),
            "retries": attempt,
        }


class OllamaLLMClient(LLMClient):
    """Local Ollama via the native /api/chat endpoint (no API key)."""

    provider = "ollama"

    def __init__(
        self,
        model: str,
        base_url: str,
        timeout: float = 60.0,
        *,
        max_retries: int = 2,
        backoff: float = 0.5,
        max_tokens: int = 3072,
        temperature: float = 0.2,
        structured: str = "auto",
    ):
        self.model = model
        self._url = base_url.rstrip("/") + "/api/chat"
        self._timeout = timeout
        self._max_retries = max_retries
        self._backoff = backoff
        self._max_tokens = max_tokens
        self._temperature = temperature
        self._structured = structured

    def _payload(self, messages: list[dict[str, str]], json_schema: dict[str, Any] | None) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": self._temperature, "num_predict": self._max_tokens},
        }
        if json_schema is not None and self._structured != "text":
            payload["format"] = json_schema
        if self.model.lower().startswith("qwen3"):
            # qwen3 emits a separate thinking stream; we only want the answer.
            payload["think"] = False
        return payload

    def generate(
        self,
        prompt: str | list[dict[str, Any]],
        *,
        json_schema: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        import httpx

        messages = _normalize_messages(prompt)
        if not any(m["content"].strip() for m in messages):
            raise LLMError("empty prompt: nothing to interpret", "empty_response")
        payload = self._payload(messages, json_schema)
        started = time.perf_counter()
        last_error: LLMError | None = None
        attempts = 0

        for attempt in range(self._max_retries + 1):
            attempts = attempt + 1
            try:
                response = httpx.post(self._url, json=payload, timeout=self._timeout)
            except httpx.TimeoutException as exc:
                last_error = LLMError(
                    f"Ollama request timed out after {self._timeout}s", "timeout"
                )
                last_error.__cause__ = exc
            except Exception as exc:
                last_error = LLMError(
                    f"Ollama unreachable at {self._url}: {type(exc).__name__}",
                    "provider_unavailable",
                )
                last_error.__cause__ = exc
            else:
                if response.status_code == 404:
                    raise LLMError(
                        f"Ollama model not found: {self.model} (run `ollama pull {self.model}`)",
                        "model_unavailable",
                        404,
                    )
                if response.status_code == 400:
                    raise LLMError(
                        "Ollama rejected the request (check model structured-output support)",
                        "provider_error",
                        400,
                    )
                if response.status_code == 429 or response.status_code >= 500:
                    last_error = LLMError(
                        f"Ollama transient error HTTP {response.status_code}", "provider_error"
                    )
                elif response.status_code >= 400:
                    raise LLMError(
                        f"Ollama error HTTP {response.status_code}", "provider_error", response.status_code
                    )
                else:
                    return self._parse(response, json_schema, started, attempt)

            if attempt < self._max_retries:
                delay = self._backoff * (2 ** attempt) + random.uniform(0, self._backoff / 2)
                logger.warning(
                    "Ollama retry %d/%d in %.2fs (code=%s)",
                    attempts, self._max_retries, delay, last_error.code,
                )
                time.sleep(delay)

        if last_error is not None:
            last_error.args = (f"{last_error} after {attempts} attempt(s)",)
            raise last_error
        raise LLMError("Ollama request failed", "provider_error")

    def _parse(self, response: Any, json_schema: dict[str, Any] | None, started: float, attempt: int) -> dict[str, Any]:
        try:
            data = response.json()
            text = data["message"]["content"]
            done_reason = data.get("done_reason")
        except Exception as exc:
            raise LLMError("Ollama returned a malformed response", "malformed_response") from exc
        if not (text or "").strip():
            raise LLMError("Ollama returned an empty response", "empty_response")
        if done_reason == "length":
            raise LLMError(
                "Ollama response was truncated at num_predict; increase LLM_MAX_TOKENS",
                "truncated_response",
            )
        parsed = parse_json_payload(text) if json_schema is not None else None
        return {
            "text": text,
            "json": parsed,
            "model": data.get("model") or self.model,
            "provider": self.provider,
            "prompt_tokens": data.get("prompt_eval_count"),
            "completion_tokens": data.get("eval_count"),
            "total_tokens": (data.get("prompt_eval_count") or 0) + (data.get("eval_count") or 0),
            "latency_ms": int((time.perf_counter() - started) * 1000),
            "retries": attempt,
        }


def build_client(config: RAGConfig) -> LLMClient:
    provider = config.provider
    if provider == "mock":
        return MockLLMClient()
    if provider == "openai":
        return OpenAICompatibleClient(
            "openai",
            config.effective_model,
            config.effective_api_key,
            config.effective_base_url,
            config.llm_timeout,
            max_retries=config.llm_max_retries,
            backoff=config.llm_retry_backoff,
            max_tokens=config.llm_max_tokens,
            temperature=config.llm_temperature,
            structured=config.llm_structured_output,
        )
    if provider == "openrouter":
        headers = {}
        if config.openrouter_site_url:
            headers["HTTP-Referer"] = config.openrouter_site_url
        if config.openrouter_app_name:
            headers["X-Title"] = config.openrouter_app_name
        return OpenAICompatibleClient(
            "openrouter",
            config.effective_model,
            config.effective_api_key,
            config.effective_base_url,
            config.llm_timeout,
            max_retries=config.llm_max_retries,
            backoff=config.llm_retry_backoff,
            max_tokens=config.llm_max_tokens,
            temperature=config.llm_temperature,
            structured=config.llm_structured_output,
            extra_headers=headers,
        )
    if provider == "ollama":
        return OllamaLLMClient(
            config.effective_model,
            config.effective_base_url,
            config.llm_timeout,
            max_retries=config.llm_max_retries,
            backoff=config.llm_retry_backoff,
            max_tokens=config.llm_max_tokens,
            temperature=config.llm_temperature,
            structured=config.llm_structured_output,
        )
    raise LLMError(
        f"Unknown LLM_PROVIDER={config.llm_provider!r} "
        "(valid: openai, openrouter, ollama, mock)",
        "config_error",
    )


def validate_llm_config(config: RAGConfig | None = None) -> list[str]:
    config = config or get_config()
    return config.validate()


def get_llm_client() -> LLMClient:
    """Build the provider selected by the environment. No silent fallback."""
    config = get_config()
    errors = config.validate()
    if errors:
        raise LLMError("; ".join(errors), "config_error")
    if config.log_prompts:  # pragma: no cover - operator opt-in
        logger.warning("RAG_LOG_PROMPTS is enabled: prompts will be logged")
    return build_client(config)
