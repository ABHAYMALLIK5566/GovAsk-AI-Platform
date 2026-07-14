from __future__ import annotations

from dataclasses import dataclass

from database.operations import get_department_by_code
from models.departments import DEPARTMENT_PROFILES
from providers import get_llm_provider, ProviderConfigError
from providers.llm import LLMMessage, LLMProviderError
from core.logging_config import get_logger

logger = get_logger(__name__)

_MIN_KEYWORD_SCORE = 1

@dataclass
class ClassificationResult:
    department_code: str | None
    department_id: int | None
    department_name: str | None
    method: str
    confidence: float

def _keyword_score(query: str) -> tuple[str | None, dict[str, int]]:
    q = query.lower()
    scores: dict[str, int] = {}
    for code, profile in DEPARTMENT_PROFILES.items():
        hits = sum(1 for kw in profile.keywords if kw in q)
        if hits:
            scores[code] = hits

    if not scores:
        return None, scores

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    top_code, top_score = ranked[0]
    if len(ranked) > 1 and ranked[1][1] == top_score:
        return None, scores
    if top_score < _MIN_KEYWORD_SCORE:
        return None, scores
    return top_code, scores

async def _llm_classify(query: str) -> str | None:
    codes = list(DEPARTMENT_PROFILES.keys())
    descriptions = "\n".join(
        f"- {p.code}: {p.name} (handles: {', '.join(p.services)})"
        for p in DEPARTMENT_PROFILES.values()
    )
    prompt = (
        "You are a routing classifier for a government services chatbot. "
        "Given a citizen's question, reply with ONLY the department code "
        "(nothing else) that best matches it, or the single word 'none' if "
        "no department clearly applies.\n\n"
        f"Departments:\n{descriptions}\n\n"
        f"Question: {query}\n\nDepartment code:"
    )
    try:
        provider = get_llm_provider()
        response = await provider.chat([LLMMessage(role="user", content=prompt)], temperature=0.0, max_tokens=20)
    except (ProviderConfigError, LLMProviderError) as exc:
        logger.warning("llm_classification_failed", extra={"error": str(exc)})
        return None

    answer = response.content.strip().lower()
    for code in codes:
        if code in answer:
            return code
    return None

async def classify_department(query: str, explicit_code: str | None = None) -> ClassificationResult:
    if explicit_code:
        if explicit_code not in DEPARTMENT_PROFILES:
            raise ValueError(f"Unknown department_code: {explicit_code}")
        dept_row = get_department_by_code(explicit_code)
        return ClassificationResult(
            department_code=explicit_code,
            department_id=dept_row["department_id"] if dept_row else None,
            department_name=dept_row["name"] if dept_row else DEPARTMENT_PROFILES[explicit_code].name,
            method="explicit",
            confidence=1.0,
        )

    code, scores = _keyword_score(query)
    method = "keyword"
    confidence = 0.9

    if code is None:
        code = await _llm_classify(query)
        method = "llm"
        confidence = 0.7

    if code is None:
        logger.info("query_unclassified", extra={"query_preview": query[:80]})
        return ClassificationResult(None, None, None, "unclassified", 0.0)

    dept_row = get_department_by_code(code)
    return ClassificationResult(
        department_code=code,
        department_id=dept_row["department_id"] if dept_row else None,
        department_name=dept_row["name"] if dept_row else DEPARTMENT_PROFILES[code].name,
        method=method,
        confidence=confidence,
    )
