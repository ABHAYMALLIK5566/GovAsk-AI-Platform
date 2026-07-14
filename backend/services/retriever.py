from __future__ import annotations

from typing import List, Optional

from llama_index.core import Settings
from llama_index.core.schema import NodeWithScore, TextNode
from llama_index.retrievers.bm25 import BM25Retriever

from config import settings as app_settings
from providers import get_reranker_provider
from prompts import HYDE_PROMPT
from database.operations import search_similar_chunks
from core.logging_config import get_logger

logger = get_logger(__name__)

def hyde_rewrite(question: str) -> str:
    if not app_settings.HYDE_ENABLED:
        return question
    resp = Settings.llm.complete(HYDE_PROMPT.format(question=question))
    hyp = resp.text.strip()
    logger.debug("hyde_rewrite", extra={"hypothetical_preview": hyp[:100]})
    return hyp

def reciprocal_rank_fusion(
    dense_nodes: List[NodeWithScore],
    sparse_nodes: List[NodeWithScore],
    k: int = 60,
) -> List[NodeWithScore]:
    dense_w = 1.0 - app_settings.BM25_WEIGHT
    sparse_w = app_settings.BM25_WEIGHT
    scores: dict[str, float] = {}
    node_map: dict[str, NodeWithScore] = {}

    for rank, n in enumerate(dense_nodes):
        nid = n.node.node_id
        scores[nid] = scores.get(nid, 0.0) + dense_w / (k + rank + 1)
        node_map[nid] = n

    for rank, n in enumerate(sparse_nodes):
        nid = n.node.node_id
        scores[nid] = scores.get(nid, 0.0) + sparse_w / (k + rank + 1)
        node_map[nid] = n

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [
        NodeWithScore(node=node_map[nid].node, score=score)
        for nid, score in ranked[: app_settings.TOP_K]
    ]

class CrossEncoderReranker:
    def __init__(self):
        self.provider = get_reranker_provider()
        logger.info("reranker_ready", extra={"provider": self.provider.name})

    def rerank(
        self,
        query: str,
        nodes: List[NodeWithScore],
        top_n: int = app_settings.RERANK_TOP_N,
    ) -> List[NodeWithScore]:
        if not nodes:
            return []
        documents = [n.node.get_content() for n in nodes]
        ranked = self.provider.rerank(query, documents, top_n)
        return [
            NodeWithScore(node=nodes[idx].node, score=score)
            for idx, score in ranked
        ]

def dense_retrieve(
    query_text: str,
    department_id: Optional[int] = None,
    service_id: Optional[int] = None,
) -> List[NodeWithScore]:
    embedding = Settings.embed_model.get_text_embedding(query_text)
    rows = search_similar_chunks(embedding, app_settings.TOP_K, department_id=department_id, service_id=service_id)
    return [
        NodeWithScore(
            node=TextNode(
                text=row["content"],
                metadata={
                    **(row["metadata"] or {}),
                    "document_id": row["document_id"],
                    "title": row.get("title"),
                    "law": row.get("law"),
                    "rule": row.get("rule"),
                    "procedure_summary": row.get("procedure_summary"),
                    "required_documents": row.get("required_documents"),
                    "government_fee": row.get("government_fee"),
                    "timeline": row.get("timeline"),
                    "office": row.get("office"),
                    "contact": row.get("contact"),
                    "source_url": row.get("source_url"),
                },
                id_=str(row["chunk_id"]),
            ),
            score=float(row["similarity"]),
        )
        for row in rows
    ]

class HybridRetriever:
    def __init__(self, bm25_retriever: BM25Retriever, reranker: CrossEncoderReranker):
        self.sparse = bm25_retriever
        self.reranker = reranker

    def retrieve(
        self,
        question: str,
        department_id: Optional[int] = None,
        service_id: Optional[int] = None,
    ) -> List[NodeWithScore]:
        text = hyde_rewrite(question)
        dense_nodes = dense_retrieve(text, department_id=department_id, service_id=service_id)
        sparse_nodes = self.sparse.retrieve(text) if self.sparse else []
        logger.debug("hybrid_retrieve", extra={"dense_count": len(dense_nodes), "sparse_count": len(sparse_nodes)})
        merged = reciprocal_rank_fusion(dense_nodes, sparse_nodes)
        final = self.reranker.rerank(question, merged)
        logger.debug("rerank_complete", extra={"kept": len(final)})
        return final
