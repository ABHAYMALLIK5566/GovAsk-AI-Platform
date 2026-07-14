import bcrypt
from fastapi import APIRouter, Depends, HTTPException

from schemas.auth import SignupRequest, LoginRequest, SetRoleRequest
from schemas.session import RefreshSchema

from database.operations import (
    create_user,
    verify_user,
    delete_user as db_delete_user,
    get_user_role_and_department,
    set_user_role,
    set_user_department,
    store_refresh_token,
    rotate_refresh_token,
    revoke_refresh_token,
    log_audit,
)
from routes.rbac import require_super_admin

from .jwt_handler import create_access_token, create_refresh_token, decode_token
from .deps import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.get("/me")
def me(user=Depends(get_current_user)):
    return user

@router.post("/signup")
def signup(payload: SignupRequest):
    password_hash = bcrypt.hashpw(payload.password.encode(), bcrypt.gensalt(12)).decode()
    uid = create_user(payload.name, payload.email, password_hash)
    if uid is None:
        raise HTTPException(status_code=409, detail="Email already registered.")
    log_audit(str(uid), "signup", resource="users")
    return {"uid": str(uid)}

@router.post("/login")
def login(payload: LoginRequest):
    result = verify_user(payload.email, payload.password)
    if not result:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    uid, role, department_id = result
    uid_str = str(uid)
    details = {"uid": uid_str, "email": payload.email, "role": role, "department_id": department_id}

    access_token = create_access_token(details)
    refresh_token = create_refresh_token(details)

    store_refresh_token(uid_str, refresh_token)
    log_audit(uid_str, "login", resource="auth")
    return {
        "uid": uid_str,
        "email": payload.email,
        "role": role,
        "department_id": department_id,
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }

@router.post("/refresh")
def refresh_token_endpoint(data: RefreshSchema):
    payload = decode_token(data.refresh_token)
    if payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    current_role, current_department_id = get_user_role_and_department(payload["uid"])
    current_role = current_role or "citizen"

    new_access, new_refresh = rotate_refresh_token(
        uid=payload["uid"],
        old_token=data.refresh_token,
        details={
            "uid": payload["uid"],
            "email": payload["email"],
            "role": current_role,
            "department_id": current_department_id,
        },
    )

    return {"access_token": new_access, "refresh_token": new_refresh}

@router.post("/logout")
def logout(data: RefreshSchema, current_user=Depends(get_current_user)):
    revoke_refresh_token(current_user["uid"], data.refresh_token)
    log_audit(current_user["uid"], "logout", resource="auth")
    return {"status": "logged out"}

@router.delete("/delete/{uid}")
def delete_account(uid: str, current_user=Depends(get_current_user)):
    if current_user["uid"] != uid:
        raise HTTPException(status_code=403, detail="Forbidden")

    log_audit(uid, "delete_account", resource="users")

    result = db_delete_user(uid)
    if result is None:
        raise HTTPException(status_code=404, detail="User not found")

    return {"status": "deleted", "uid": uid, "email": result["email"]}

@router.put("/admin/users/{uid}/role")
def set_role(uid: str, body: SetRoleRequest, current_user=Depends(require_super_admin)):
    try:
        result = set_user_role(uid, body.role)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    if result is None:
        raise HTTPException(status_code=404, detail="User not found")

    log_audit(current_user["uid"], "set_role", resource=f"users/{uid}", detail={"new_role": body.role})
    return {"uid": result["uid"], "email": result["email"], "role": result["role"]}

@router.put("/admin/users/{uid}/department")
def set_department(uid: str, department_id: int | None = None, current_user=Depends(require_super_admin)):

    result = set_user_department(uid, department_id)
    if result is None:
        raise HTTPException(status_code=404, detail="User not found")

    log_audit(current_user["uid"], "set_department", resource=f"users/{uid}", detail={"department_id": department_id})
    return result
