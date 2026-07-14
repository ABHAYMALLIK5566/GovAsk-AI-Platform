from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from database.operations import (
    list_users,
    set_user_active,
    get_audit_logs,
    get_analytics_overview,
    get_department_by_code,
)
from routes.rbac import require_department_admin, require_super_admin, require_department_match

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/users")
def get_users(role: str | None = None, department_code: str | None = None, current_user=Depends(require_super_admin)):
    department_id = None
    if department_code:
        dept = get_department_by_code(department_code)
        if not dept:
            raise HTTPException(status_code=404, detail="Unknown department_code")
        department_id = dept["department_id"]
    return list_users(role=role, department_id=department_id)

@router.put("/users/{uid}/active")
def toggle_user_active(uid: str, is_active: bool, current_user=Depends(require_super_admin)):
    result = set_user_active(uid, is_active)
    if result is None:
        raise HTTPException(status_code=404, detail="User not found")
    return result

@router.get("/audit-logs")
def audit_logs(limit: int = 100, uid: str | None = None, current_user=Depends(require_super_admin)):
    if limit > 500:
        limit = 500
    return get_audit_logs(limit=limit, uid=uid)

@router.get("/analytics")
def analytics(department_code: str | None = None, current_user=Depends(require_department_admin)):
    department_id = None
    if department_code:
        dept = get_department_by_code(department_code)
        if not dept:
            raise HTTPException(status_code=404, detail="Unknown department_code")
        department_id = dept["department_id"]
        require_department_match(current_user, department_id)
    return get_analytics_overview(department_id=department_id)
