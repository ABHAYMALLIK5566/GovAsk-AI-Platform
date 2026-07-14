from __future__ import annotations
from .base_reranker_provider import BaseRerankerProvider

class CrossEncoderRerankerProvider(BaseRerankerProvider):
    name = "cross_encoder_local"

    def __init__(self, model_name: str):
        from sentence_transformers import CrossEncoder
        self.model_name = model_name
        self.model = CrossEncoder(model_name)

    def rerank(self, query: str, documents: list[str], top_n: int) -> list[tuple[int, float]]:
        if not documents:
            return []
        pairs = [(query, doc) for doc in documents]
        scores = self.model.predict(pairs)
        ranked = sorted(enumerate(scores), key=lambda x: x[1], reverse = True)
        return [(idx, float(score)) for idx, score in ranked[:top_n]]
