from __future__ import annotations

from fastapi import Depends, HTTPException

from routes.deps import get_current_user

ROLE_HIERARCHY = {
    "citizen": 0,
    "officer": 1,
    "department_admin": 2,
    "mayor": 3,
    "super_admin": 4,
}

def require_role(required_role: str):
    if required_role not in ROLE_HIERARCHY:
        raise ValueError(f"Invalid role: {required_role}")
    required_level = ROLE_HIERARCHY[required_role]

    def role_dependency(current_user=Depends(get_current_user)):
        role = current_user.get("role", "citizen")
        level = ROLE_HIERARCHY.get(role, 0)
        if level < required_level:
            raise HTTPException(status_code=403, detail="Insufficient role")
        return current_user

    return role_dependency

def require_department_match(current_user: dict, department_id: int) -> None:

    role = current_user.get("role", "citizen")
    if role in ("mayor", "super_admin"):
        return
    if current_user.get("department_id") != department_id:
        raise HTTPException(status_code=403, detail="Not authorized for this department")

require_citizen = require_role("citizen")
require_officer = require_role("officer")
require_department_admin = require_role("department_admin")
require_mayor = require_role("mayor")
require_super_admin = require_role("super_admin")

require_admin = require_department_admin
