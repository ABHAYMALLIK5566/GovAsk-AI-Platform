from __future__ import annotations

from functools import lru_cache

from config import settings

from .llm.base_llm_provider import BaseLLMProvider
from .llm.openai_provider import OpenAIProvider

from .embedding.base_embedding_provider import BaseEmbeddingProvider
from .embedding.openai_compatible_embedding_provider import OpenAICompatibleEmbeddingProvider

from .reranker.base_reranker_provider import BaseRerankerProvider
from .reranker.cross_encoder_reranker_provider import CrossEncoderRerankerProvider

class ProviderConfigError(Exception):
    pass

def get_llm_provider(name: str | None = None) -> BaseLLMProvider:
    name = (name or settings.LLM_PROVIDER).lower()

    if name == "openai":
        if not settings.OPENAI_API_KEY:
            raise ProviderConfigError("OPENAI_API_KEY is not set")
        return OpenAIProvider(api_key=settings.OPENAI_API_KEY, model=settings.OPENAI_MODEL)

    raise ProviderConfigError(f"Unknown LLM_PROVIDER={name!r}. Supported: openai")

def get_embedding_provider(name: str | None = None) -> BaseEmbeddingProvider:
    name = (name or settings.EMBEDDING_PROVIDER).lower()

    if name == "openai":
        if not settings.OPENAI_API_KEY:
            raise ProviderConfigError("OPENAI_API_KEY is not set")
        return OpenAICompatibleEmbeddingProvider(
            api_key=settings.OPENAI_API_KEY,
            model=settings.OPENAI_EMBED_MODEL,
            base_url=settings.OPENAI_BASE_URL,
            provider_name="openai",
            dimensions=settings.EMBED_DIMENSIONS,
        )

    raise ProviderConfigError(f"Unknown EMBEDDING_PROVIDER={name!r}. Supported: openai.")

@lru_cache(maxsize=1)
def get_reranker_provider(name: str | None = None) -> BaseRerankerProvider:
    name = (name or settings.RERANKER_PROVIDER).lower()

    if name == "cross_encoder_local":
        return CrossEncoderRerankerProvider(model_name=settings.RERANK_MODEL)

    raise ProviderConfigError(f"Unknown RERANKER_PROVIDER={name!r}. Supported: cross_encoder_local.")
