from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

from .jwt_handler import decode_token

security = HTTPBearer()

def get_current_user(credentials=Depends(security)) -> dict:
    token = credentials.credentials
    payload = decode_token(token)
    if payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Invalid token type")
    return payload
