from fastapi import APIRouter, Depends, HTTPException

from database.operations import (
    create_session,
    get_user_sessions,
    get_chat_history,
    update_session_metadata,
    delete_session as db_delete_session,
    get_session_owner,
)
from schemas.session import UpdateSessionRequest
from .deps import get_current_user

router = APIRouter(prefix="/session", tags=["Session"])

def _assert_session_owner(session_id: str, uid: str):
    owner = get_session_owner(session_id)
    if owner is None:
        raise HTTPException(status_code=404, detail="Session not found")
    if str(owner) != uid:
        raise HTTPException(status_code=403, detail="Forbidden")

@router.get("")
def get_sessions(current_user=Depends(get_current_user)):
    return get_user_sessions(current_user["uid"])

@router.post("")
def new_session(current_user=Depends(get_current_user)):
    session_id = create_session(current_user["uid"])
    return {"session_id": str(session_id)}

@router.patch("/{session_id}")
def rename_session(session_id: str, payload: UpdateSessionRequest, current_user=Depends(get_current_user)):
    _assert_session_owner(session_id, current_user["uid"])
    update_session_metadata(session_id, {"title": payload.title})
    return {"message": "Session renamed successfully"}

@router.get("/{session_id}/messages")
def load_chat(session_id: str, current_user=Depends(get_current_user)):
    _assert_session_owner(session_id, current_user["uid"])
    return get_chat_history(session_id)

@router.delete("/{session_id}")
def delete_session_route(session_id: str, current_user=Depends(get_current_user)):
    _assert_session_owner(session_id, current_user["uid"])
    db_delete_session(session_id)
    return {"message": "Session deleted successfully"}
