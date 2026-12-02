"""RAG service configuration (environment-driven, validated at startup).

Secrets are read from the environment only. Nothing here is ever serialized
into an API response or log line; `safe_summary()` exposes provider/model
names and booleans, never key material.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

DEFAULT_OPENAI_BASE = "https://api.openai.com/v1"
DEFAULT_OPENROUTER_BASE = "https://openrouter.ai/api/v1"
DEFAULT_OLLAMA_BASE = "http://localhost:11434"
PROMPT_TEMPLATE_VERSION = "scientific-v2"
VALID_PROVIDERS = ("mock", "openai", "openrouter", "ollama")
VALID_STRUCTURED = ("auto", "json_schema", "json_object", "text")


def _env(name: str, default: str = "") -> str:
    return (os.getenv(name) or default).strip()


def _env_int(name: str, default: int, low: int, high: int) -> int:
    raw = _env(name)
    try:
        value = int(raw) if raw else default
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer, got {raw!r}") from exc
    return max(low, min(high, value))


def _env_float(name: str, default: float, low: float, high: float) -> float:
    raw = _env(name)
    try:
        value = float(raw) if raw else default
    except ValueError as exc:
        raise ValueError(f"{name} must be a number, got {raw!r}") from exc
    return max(low, min(high, value))


def _env_bool(name: str, default: bool = False) -> bool:
    raw = _env(name).lower()
    if not raw:
        return default
    return raw in ("1", "true", "yes", "on")


@dataclass(frozen=True)
class RAGConfig:
    environment: str = "development"

    # LLM
    llm_provider: str = ""
    llm_model: str = ""
    llm_api_key: str = ""
    llm_base_url: str = ""
    llm_timeout: float = 60.0
    llm_max_retries: int = 2
    llm_retry_backoff: float = 0.5
    llm_max_tokens: int = 1200
    llm_temperature: float = 0.2
    llm_structured_output: str = "auto"

    openai_api_key: str = ""
    openrouter_api_key: str = ""
    openrouter_site_url: str = ""
    openrouter_app_name: str = "BSPAI"
    ollama_base_url: str = ""

    # Embeddings / retrieval
    embedding_provider: str = "hashing"
    embedding_dim: int = 128
    allow_dev_embeddings: bool = False
    vector_store_path: str = ""
    max_top_k: int = 20
    max_context_chars: int = 24000
    citation_support_threshold: float = 0.35
    min_quote_chars: int = 25

    # API limits
    max_body_bytes: int = 2_000_000
    max_query_chars: int = 2000
    max_documents: int = 50
    max_document_chars: int = 200_000
    ingest_token: str = ""

    # Logging
    log_prompts: bool = False

    warnings: list[str] = field(default_factory=list)

    # --- derived -----------------------------------------------------------
    @property
    def provider(self) -> str:
        return self.llm_provider.lower()

    @property
    def effective_api_key(self) -> str:
        if self.provider == "openai":
            return self.openai_api_key or self.llm_api_key
        if self.provider == "openrouter":
            return self.openrouter_api_key or self.llm_api_key
        return ""

    @property
    def effective_base_url(self) -> str:
        if self.llm_base_url:
            return self.llm_base_url
        if self.provider == "openai":
            return DEFAULT_OPENAI_BASE
        if self.provider == "openrouter":
            return DEFAULT_OPENROUTER_BASE
        if self.provider == "ollama":
            return self.ollama_base_url or DEFAULT_OLLAMA_BASE
        return ""

    @property
    def effective_model(self) -> str:
        if self.llm_model:
            return self.llm_model
        return {
            "openai": "gpt-4o-mini",
            "openrouter": "openai/gpt-4o-mini",
            "ollama": "qwen3:8b",
        }.get(self.provider, "mock-llm")

    def safe_summary(self) -> dict:
        return {
            "provider": self.provider or None,
            "model": self.effective_model if self.provider else None,
            "configured": not self.validate(),
            "api_key_present": bool(self.effective_api_key),
            "base_url": self.effective_base_url or None,
            "structured_output": self.llm_structured_output,
            "prompt_template_version": PROMPT_TEMPLATE_VERSION,
            "embedding_provider": self.embedding_provider,
        }

    # --- validation --------------------------------------------------------
    def validate(self) -> list[str]:
        """Return configuration errors (empty list == usable)."""
        errors: list[str] = []
        provider = self.provider
        if not provider:
            errors.append(
                "LLM_PROVIDER is not set (valid: openai, openrouter, ollama, mock)"
            )
        elif provider not in VALID_PROVIDERS:
            errors.append(
                f"unknown LLM_PROVIDER={self.llm_provider!r} "
                f"(valid: {', '.join(VALID_PROVIDERS)})"
            )
        if provider in ("openai", "openrouter") and not self.effective_api_key:
            key_name = "OPENAI_API_KEY" if provider == "openai" else "OPENROUTER_API_KEY"
            errors.append(f"{key_name} (or LLM_API_KEY) is required for {provider}")
        if provider in ("openai", "openrouter", "ollama") and not self.effective_model:
            errors.append("LLM_MODEL is required for a real provider")
        if self.llm_structured_output not in VALID_STRUCTURED:
            errors.append(
                f"LLM_STRUCTURED_OUTPUT must be one of {VALID_STRUCTURED}"
            )
        if provider == "mock" and self.environment.lower() == "production":
            errors.append("LLM_PROVIDER=mock is forbidden in production")
        if (
            self.embedding_provider.lower() in ("hashing", "local", "mock")
            and not self.allow_dev_embeddings
            and self.environment.lower() == "production"
        ):
            errors.append(
                "hashing embeddings are dev-only; set EMBEDDING_PROVIDER="
                "sentence-transformers or ALLOW_DEV_EMBEDDINGS=true"
            )
        return errors

    def require_valid(self) -> None:
        errors = self.validate()
        if errors:
            raise ValueError("; ".join(errors))


def get_config() -> RAGConfig:
    """Read configuration fresh from the environment (cheap, no cache)."""
    environment = _env("RAG_ENV", _env("ENVIRONMENT", "development")).lower()
    config = RAGConfig(
        environment=environment,
        llm_provider=_env("LLM_PROVIDER").lower(),
        llm_model=_env("LLM_MODEL", _env("OLLAMA_MODEL")),
        llm_api_key=_env("LLM_API_KEY"),
        llm_base_url=_env("LLM_BASE_URL"),
        llm_timeout=_env_float("LLM_TIMEOUT", 60.0, 1.0, 600.0),
        llm_max_retries=_env_int("LLM_MAX_RETRIES", 2, 0, 5),
        llm_retry_backoff=_env_float("LLM_RETRY_BACKOFF", 0.5, 0.0, 30.0),
        llm_max_tokens=_env_int("LLM_MAX_TOKENS", 1200, 64, 16000),
        llm_temperature=_env_float("LLM_TEMPERATURE", 0.2, 0.0, 2.0),
        llm_structured_output=_env("LLM_STRUCTURED_OUTPUT", "auto").lower(),
        openai_api_key=_env("OPENAI_API_KEY"),
        openrouter_api_key=_env("OPENROUTER_API_KEY"),
        openrouter_site_url=_env("OPENROUTER_SITE_URL"),
        openrouter_app_name=_env("OPENROUTER_APP_NAME", "BSPAI"),
        ollama_base_url=_env("OLLAMA_BASE_URL"),
        embedding_provider=_env("EMBEDDING_PROVIDER", "hashing").lower(),
        embedding_dim=_env_int("EMBEDDING_DIM", 128, 1, 8192),
        allow_dev_embeddings=_env_bool("ALLOW_DEV_EMBEDDINGS", False),
        vector_store_path=_env("VECTOR_STORE_PATH"),
        max_top_k=_env_int("RAG_MAX_TOP_K", 20, 1, 200),
        max_context_chars=_env_int("RAG_MAX_CONTEXT_CHARS", 24000, 1000, 200000),
        citation_support_threshold=_env_float("CITATION_SUPPORT_THRESHOLD", 0.35, 0.0, 1.0),
        min_quote_chars=_env_int("CITATION_MIN_QUOTE_CHARS", 25, 1, 500),
        max_body_bytes=_env_int("RAG_MAX_BODY_BYTES", 2_000_000, 1000, 50_000_000),
        max_query_chars=_env_int("RAG_MAX_QUERY_CHARS", 2000, 10, 20000),
        max_documents=_env_int("RAG_MAX_DOCUMENTS", 50, 1, 1000),
        max_document_chars=_env_int("RAG_MAX_DOCUMENT_CHARS", 200_000, 100, 5_000_000),
        ingest_token=_env("RAG_INGEST_TOKEN"),
        log_prompts=_env_bool("RAG_LOG_PROMPTS", False),
    )
    return config
