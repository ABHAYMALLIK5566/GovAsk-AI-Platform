from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Depends

from schemas.chat import ChatRequest, ChatResponse
from database.operations import (
    save_query,
    save_response,
    update_session_stats,
    get_session_metadata,
    update_session_metadata,
    get_session_owner,
)
from rag.pipeline import answer_query
from .deps import get_current_user

router = APIRouter(prefix="/chat", tags=["Chat"])

def _assert_session_owner(session_id: str, uid: str):
    owner = get_session_owner(session_id)
    if owner is None:
        raise HTTPException(status_code=404, detail="Session not found")
    if str(owner) != uid:
        raise HTTPException(status_code=403, detail="Forbidden")

@router.post("/{session_id}", response_model=ChatResponse)
async def chat(session_id: str, payload: ChatRequest, current_user=Depends(get_current_user)):
    uid = current_user["uid"]
    _assert_session_owner(session_id, uid)

    start = datetime.now(timezone.utc)
    try:
        result = await answer_query(payload.query, department_code=payload.department_code)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    end = datetime.now(timezone.utc)
    latency_ms = int((end - start).total_seconds() * 1000)

    qid = save_query(
        uid=uid,
        session_id=session_id,
        content=payload.query,
        token_count=None,
        model_name=None,
        created_at=start,
    )
    save_response(
        qid=qid,
        uid=uid,
        session_id=session_id,
        content=result.summary,
        cached_tokens=0,
        tokens_generated=None,
        latency_ms=latency_ms,
        provider="openai",
        response_code=200,
        created_at=end,
        confidence_score=result.confidence,
        source_document_ids=[s.document_id for s in result.sources] or None,
    )

    update_session_stats(session_id)

    metadata = get_session_metadata(session_id)
    if not metadata or not metadata.get("title"):
        update_session_metadata(session_id, {**(metadata or {}), "title": payload.query[:50]})

    return result
