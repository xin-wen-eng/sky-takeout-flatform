from fastapi import APIRouter, Depends

from app.api.deps import get_current_employee
from app.models.employee import Employee
from app.schemas.common import Result, success

SHOP_STATUS = {"value": 1}

admin_router = APIRouter()
user_router = APIRouter()


@admin_router.put("/{status}", response_model=Result[int])
def set_status(status: int, _: Employee = Depends(get_current_employee)):
    SHOP_STATUS["value"] = status
    return success(SHOP_STATUS["value"])


@admin_router.get("/status", response_model=Result[int])
def admin_get_status(_: Employee = Depends(get_current_employee)):
    return success(SHOP_STATUS["value"])


@user_router.get("/status", response_model=Result[int])
def user_get_status():
    return success(SHOP_STATUS["value"])
