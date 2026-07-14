from __future__ import annotations

import json
from typing import AsyncGenerator
import httpx
from .base_llm_provider import BaseLLMProvider, LLMMessage, LLMResponse, LLMProviderError

_BASE_URL = "https://api.openai.com/v1"
_TIMEOUT = httpx.Timeout(60.0, connect=10.0)

class OpenAIProvider(BaseLLMProvider):
    name = "openai"

    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        if not api_key:
            raise ValueError("OpenAI API key must be provided")
        self.api_key = api_key
        self.model = model
        self._headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    async def chat(self, messages: list[LLMMessage], *, temperature: float = 0.7, max_tokens: int | None = None) -> LLMResponse:
        payload = {
            "model": self.model,
            "messages": [{"role": m.role, "content":m.content} for m in messages],
            "temperature": temperature,
            "stream": False,
        }
        if max_tokens:
            payload["max_tokens"] = max_tokens

        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
                response = await client.post(f"{_BASE_URL}/chat/completions", headers=self._headers, json=payload)
                response.raise_for_status()
                data = response.json()
        except httpx.HTTPStatusError as exc:
            raise LLMProviderError(f"OpenAI API returned an error: {exc.response.text}") from exc
        except httpx.HTTPError as exc:
            raise LLMProviderError(f"Failed to reach OpenAI API: {str(exc)}") from exc

        choices = data.get("choices")
        if not choices:
            raise LLMProviderError("OpenAI API returned no choices in the response")

        return LLMResponse(
            content=choices[0]["message"]["content"],
            model = data.get("model", self.model),
            provider = self.name,
            usage = data.get("usage", {}),
            raw = data,
        )

    async def stream_chat(self, messages: list[LLMMessage], *, temperature: float = 0.7, max_tokens: int | None = None) -> AsyncGenerator[str, None]:
        payload = {
            "model": self.model,
            "messages": [{"role": m.role, "content":m.content} for m in messages],
            "temperature": temperature,
            "stream": True,
        }
        if max_tokens:
            payload["max_tokens"] = max_tokens

        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
                async with client.stream("POST", f"{_BASE_URL}/chat/completions", headers=self._headers, json=payload) as response:
                    response.raise_for_status()
                    async for line in response.aiter_lines():
                        if  not line or not line.startswith("data: "):
                            continue
                        chunk = line[len("data: "):].strip()
                        if chunk == "[DONE]":
                            break
                        try:
                            data = json.loads(chunk)
                        except json.JSONDecodeError:
                            continue
                        delta = data.get("choices", [{}])[0].get("delta", {}).get("content")
                        if delta:
                            yield delta
        except httpx.HTTPStatusError as exc:
                raise LLMProviderError(f"OpenAI API returned an error: {exc.response.text}") from exc
        except httpx.HTTPError as exc:
            raise LLMProviderError(f"Failed to reach OpenAI API: {str(exc)}") from exc

    def as_llama_index_llm(self):
        from llama_index.llms.openai import OpenAI as LlamaIndexOpenAI
        return LlamaIndexOpenAI(model=self.model, api_key=self.api_key, request_timeout=120.0)
