from __future__ import annotations

import httpx

from .base_embedding_provider import BaseEmbeddingProvider, EmbeddingProviderError

_TIMEOUT = httpx.Timeout(30.0, connect=10.0)

class OpenAICompatibleEmbeddingProvider(BaseEmbeddingProvider):
    def __init__(self, api_key: str, model: str, base_url: str, provider_name: str = "openai", dimensions: int = 1536):
        if not api_key:
            raise ValueError("API key must be provided")
        if not base_url:
            raise ValueError("Base URL must be provided")
        self.name = provider_name
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.dimension = dimensions
        self._headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    async def embed(self, text: str) -> list[float]:
        results = await self.embed_batch([text])
        return results[0]

    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
                resp = await client.post(
                    f"{self.base_url}/embeddings",
                    headers=self._headers,
                    json={"model": self.model, "input": texts},
                )
                resp.raise_for_status()
                data = resp.json()
        except httpx.HTTPStatusError as exc:
            raise EmbeddingProviderError(f"API returned an error: {exc.response.text}") from exc
        except httpx.HTTPError as exc:
            raise EmbeddingProviderError(f"Failed to reach the API: {str(exc)}") from exc

        items = data.get("data")
        if not items:
            raise EmbeddingProviderError(f"{self.name} embeddings returned no data")
        items_sorted = sorted(items, key=lambda x: x.get("index", 0))
        return [item["embedding"] for item in items_sorted]

    def as_llama_index_embed_model(self):
        from llama_index.embeddings.openai import OpenAIEmbedding
        return OpenAIEmbedding(model=self.model, api_key=self.api_key, api_base=self.base_url)
