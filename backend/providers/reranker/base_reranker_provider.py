from __future__ import annotations
from abc import ABC, abstractmethod

class BaseRerankerProvider(ABC):
    name: str = "base"

    @abstractmethod
    async def rerank(self, query: str, documents: list[str], top_n: int) -> list[tuple[int, float]]:
        raise NotImplementedError
