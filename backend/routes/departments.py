from fastapi import APIRouter

from database.operations import get_departments, get_services

router = APIRouter(prefix="/departments", tags=["Departments"])

@router.get("")
def list_departments():
    return get_departments()

@router.get("/{department_id}/services")
def list_services(department_id: int):
    return get_services(department_id)
