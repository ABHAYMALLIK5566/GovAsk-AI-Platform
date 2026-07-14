from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field

@dataclass
class LLMMessage:
    role: str
    content: str

@dataclass
class LLMResponse:
    content: str
    model: str
    provider: str
    usage: dict = field(default_factory=dict)
    raw: dict | None = None

class LLMProviderError(Exception):
    pass

class BaseLLMProvider(ABC):
    name: str = "base"

    @abstractmethod
    async def chat(self, messages: list[LLMMessage], *, temperature: float = 0.7, max_tokens: int | None = None) -> LLMResponse:
        raise NotImplementedError

    @abstractmethod
    async def stream_chat(self, messages: list[LLMMessage], *, temperature: float = 0.7, max_tokens: int | None = None):
        raise NotImplementedError

    def as_llama_index_llm(self):
        raise NotImplementedError
