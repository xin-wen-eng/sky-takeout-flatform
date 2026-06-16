from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status as http_status
from sqlalchemy.orm import Session

from app.api.deps import db_session, get_current_employee
from app.crud import crud_category
from app.models.employee import Employee
from app.schemas.category import CategoryCreate, CategoryOut, CategoryUpdate
from app.schemas.common import PageResult, Result, success

router = APIRouter()
user_router = APIRouter()


@router.post("", response_model=Result[CategoryOut])
def create_category(
    payload: CategoryCreate,
    db: Session = Depends(db_session),
    current_employee: Employee = Depends(get_current_employee),
):
    try:
        category = crud_category.create(db, payload, current_employee.id)
    except ValueError as exc:
        raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return success(category)


@router.get("/page", response_model=Result[PageResult[CategoryOut]])
def page_category(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, alias="pageSize", ge=1, le=100),
    type: Optional[int] = None,
    name: Optional[str] = None,
    db: Session = Depends(db_session),
    _: Employee = Depends(get_current_employee),
):
    total, records = crud_category.page_query(db, page, page_size, type=type, name=name)
    return success(PageResult[CategoryOut](total=total, records=records))


@router.get("/list", response_model=Result[List[CategoryOut]])
def list_category(
    type: Optional[int] = None,
    db: Session = Depends(db_session),
    _: Employee = Depends(get_current_employee),
):
    return success(crud_category.list_by_type(db, type=type))


@user_router.get("/list", response_model=Result[List[CategoryOut]])
def user_list_category(
    type: Optional[int] = None,
    db: Session = Depends(db_session),
):
    return success(crud_category.list_by_type(db, type=type, only_enabled=True))


@router.delete("", response_model=Result[None])
def delete_category(
    id: int = Query(...),
    db: Session = Depends(db_session),
    _: Employee = Depends(get_current_employee),
):
    try:
        deleted = crud_category.delete(db, id)
    except ValueError as exc:
        raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=str(exc))
    if not deleted:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Category not found")
    return success()


@router.put("", response_model=Result[CategoryOut])
def update_category(
    payload: CategoryUpdate,
    db: Session = Depends(db_session),
    current_employee: Employee = Depends(get_current_employee),
):
    try:
        category = crud_category.update(db, payload, current_employee.id)
    except ValueError as exc:
        raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=str(exc))
    if not category:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Category not found")
    return success(category)


@router.post("/status/{status}", response_model=Result[CategoryOut])
def set_category_status(
    status: int,
    id: int = Query(...),
    db: Session = Depends(db_session),
    current_employee: Employee = Depends(get_current_employee),
):
    category = crud_category.set_status(db, id, status, current_employee.id)
    if not category:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Category not found")
    return success(category)
