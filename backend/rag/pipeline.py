from __future__ import annotations

import json
from dataclasses import dataclass

from config import settings
from prompts import SYSTEM_PROMPT
from providers import get_llm_provider, ProviderConfigError
from providers.llm import LLMMessage, LLMProviderError
from rag.classification import classify_department, ClassificationResult
from schemas.chat import ChatResponse, SourceDocument
from services import retriever_cache
from services.retriever import dense_retrieve, CrossEncoderReranker
from core.logging_config import get_logger

logger = get_logger(__name__)

_UNVERIFIED_MESSAGE = (
    "This could not be verified from the available official government documents. "
    "Please contact the relevant office directly, or try rephrasing your question."
)

_JSON_INSTRUCTIONS = """
Respond with ONLY a single JSON object (no markdown fences, no commentary) with
these keys: summary, office, law, rule, procedure (array of strings),
required_documents (array of strings), government_fee, timeline, contact,
forms (array of strings), notes. Use null for any field the context does not
support. Do not add extra keys.
"""

@dataclass
class RetrievedContext:
    text: str
    document_id: int
    title: str | None
    office: str | None
    source_url: str | None
    similarity: float

def _assemble_context(nodes) -> tuple[str, list[RetrievedContext]]:
    blocks = []
    contexts: list[RetrievedContext] = []
    for i, n in enumerate(nodes, start=1):
        meta = n.node.metadata or {}
        blocks.append(
            f"[Source {i}] (Document ID: {meta.get('document_id')}, Title: {meta.get('title')}, "
            f"Law: {meta.get('law')}, Rule: {meta.get('rule')}, Office: {meta.get('office')}, "
            f"Fee: {meta.get('government_fee')}, Timeline: {meta.get('timeline')}, "
            f"Contact: {meta.get('contact')})\n{n.node.get_content()}"
        )
        contexts.append(
            RetrievedContext(
                text=n.node.get_content(),
                document_id=meta.get("document_id"),
                title=meta.get("title"),
                office=meta.get("office"),
                source_url=meta.get("source_url"),
                similarity=float(n.score or 0.0),
            )
        )
    return "\n\n".join(blocks), contexts

def _compute_confidence(contexts: list[RetrievedContext], classification: ClassificationResult) -> float:
    if not contexts:
        return 0.0
    avg_similarity = sum(c.similarity for c in contexts) / len(contexts)

    return round(min(1.0, avg_similarity * 0.7 + classification.confidence * 0.3), 3)

def _parse_llm_json(raw: str) -> dict:
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        cleaned = cleaned.split("\n", 1)[-1] if cleaned.lower().startswith("json") else cleaned
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        logger.warning("llm_json_parse_failed", extra={"raw_preview": raw[:200]})
        return {}

async def answer_query(query: str, department_code: str | None = None) -> ChatResponse:

    classification = await classify_department(query, explicit_code=department_code)

    retriever = retriever_cache.get_retriever_for_department(classification.department_id)
    if retriever is not None:
        nodes = retriever.retrieve(query, department_id=classification.department_id)
    else:

        dense_nodes = dense_retrieve(query, department_id=classification.department_id)
        reranker = CrossEncoderReranker()
        nodes = reranker.rerank(query, dense_nodes, top_n=settings.RERANK_TOP_N) if dense_nodes else []

    if not nodes:
        return ChatResponse(
            summary=_UNVERIFIED_MESSAGE,
            department=classification.department_name,
            confidence=0.0,
            verified=False,
            sources=[],
        )

    context_text, contexts = _assemble_context(nodes)
    confidence = _compute_confidence(contexts, classification)

    prompt = (
        f"{SYSTEM_PROMPT}\n\nCONTEXT:\n{context_text}\n\nCITIZEN QUESTION: {query}\n\n{_JSON_INSTRUCTIONS}"
    )
    try:
        provider = get_llm_provider()
        response = await provider.chat([LLMMessage(role="user", content=prompt)], temperature=0.1)
    except ProviderConfigError as exc:
        raise RuntimeError("LLM provider is not configured correctly") from exc
    except LLMProviderError as exc:
        raise RuntimeError("Failed to reach the language model provider") from exc

    parsed = _parse_llm_json(response.content)

    sources = [
        SourceDocument(
            document_id=c.document_id,
            title=c.title,
            office=c.office,
            source_url=c.source_url,
            similarity=round(c.similarity, 3),
        )
        for c in contexts
        if c.document_id is not None
    ]

    verified = confidence >= settings.MIN_CONFIDENCE_SCORE and bool(sources)
    summary = parsed.get("summary") or _UNVERIFIED_MESSAGE if not verified else parsed.get("summary", "")

    return ChatResponse(
        summary=summary or _UNVERIFIED_MESSAGE,
        department=classification.department_name,
        office=parsed.get("office"),
        law=parsed.get("law"),
        rule=parsed.get("rule"),
        procedure=parsed.get("procedure"),
        required_documents=parsed.get("required_documents"),
        government_fee=parsed.get("government_fee"),
        timeline=parsed.get("timeline"),
        contact=parsed.get("contact"),
        forms=parsed.get("forms"),
        notes=parsed.get("notes"),
        sources=sources,
        confidence=confidence,
        verified=verified,
    )
