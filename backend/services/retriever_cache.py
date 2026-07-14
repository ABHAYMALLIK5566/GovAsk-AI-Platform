from __future__ import annotations

import uuid
from typing import Optional

from . import indexer
from .memory import ConversationMemory
from .retriever import HybridRetriever, CrossEncoderReranker

_retrievers: dict[Optional[int], HybridRetriever] = {}
_rag_sessions: dict[tuple[str, str], ConversationMemory] = {}
_reranker: CrossEncoderReranker | None = None

def init_reranker() -> None:
    global _reranker
    _reranker = CrossEncoderReranker()

def get_rag_session(uid: str, sid: str | None) -> tuple[str, ConversationMemory]:
    sid = sid or str(uuid.uuid4())
    key = (uid, sid)
    if key not in _rag_sessions:
        _rag_sessions[key] = ConversationMemory()
    return sid, _rag_sessions[key]

def get_rag_session_by_key(uid: str, sid: str) -> ConversationMemory | None:
    return _rag_sessions.get((uid, sid))

def get_retriever_for_department(department_id: Optional[int]) -> HybridRetriever | None:
    if department_id not in _retrievers:
        _retrievers[department_id] = _build_retriever_for_department(department_id)
    return _retrievers[department_id]

def _build_retriever_for_department(department_id: Optional[int]) -> HybridRetriever | None:
    bm25 = indexer.bm25_for_department(department_id)
    if bm25 is None:
        return None
    return HybridRetriever(bm25, _reranker)

def invalidate_retriever(department_id: Optional[int]) -> None:
    _retrievers.pop(department_id, None)

def invalidate_all() -> None:
    _retrievers.clear()
