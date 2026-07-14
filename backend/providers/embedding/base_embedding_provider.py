from __future__ import annotations

from abc import ABC, abstractmethod

class EmbeddingProviderError(Exception):
    pass

class BaseEmbeddingProvider(ABC):
    name: str = "base"
    dimension: int = 1536

    @abstractmethod
    async def embed(self, text: str) -> list[float]:
        raise NotImplementedError

    @abstractmethod
    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError

    @abstractmethod
    def as_llama_index_embed_model(self):
        raise NotImplementedError
