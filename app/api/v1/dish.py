from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status as http_status
from sqlalchemy.orm import Session

from app.api.deps import db_session, get_current_employee
from app.crud import crud_dish
from app.models.dish import Dish
from app.models.employee import Employee
from app.schemas.common import PageResult, Result, success
from app.schemas.dish import DishCreate, DishOut, DishUpdate

router = APIRouter()


def _dish_out(dish: Dish) -> DishOut:
    data = DishOut.model_validate(dish)
    data.category_name = dish.category.name if dish.category else None
    return data


@router.post("", response_model=Result[DishOut])
def create_dish(
    payload: DishCreate,
    db: Session = Depends(db_session),
    current_employee: Employee = Depends(get_current_employee),
):
    try:
        dish = crud_dish.create(db, payload, current_employee.id)
    except ValueError as exc:
        raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return success(_dish_out(dish))


@router.get("/page", response_model=Result[PageResult[DishOut]])
def page_dish(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, alias="pageSize", ge=1, le=100),
    name: Optional[str] = None,
    category_id: Optional[int] = Query(None, alias="categoryId"),
    status: Optional[int] = None,
    db: Session = Depends(db_session),
    _: Employee = Depends(get_current_employee),
):
    total, records = crud_dish.page_query(db, page, page_size, name=name, category_id=category_id, status=status)
    return success(PageResult[DishOut](total=total, records=[_dish_out(d) for d in records]))


@router.get("/{id}", response_model=Result[DishOut])
def get_dish(
    id: int,
    db: Session = Depends(db_session),
    _: Employee = Depends(get_current_employee),
):
    dish = crud_dish.get(db, id)
    if not dish:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Dish not found")
    return success(_dish_out(dish))


@router.put("", response_model=Result[DishOut])
def update_dish(
    payload: DishUpdate,
    db: Session = Depends(db_session),
    current_employee: Employee = Depends(get_current_employee),
):
    try:
        dish = crud_dish.update(db, payload, current_employee.id)
    except ValueError as exc:
        raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=str(exc))
    if not dish:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Dish not found")
    return success(_dish_out(dish))


@router.post("/status/{status}", response_model=Result[DishOut])
def set_dish_status(
    status: int,
    id: int = Query(...),
    db: Session = Depends(db_session),
    current_employee: Employee = Depends(get_current_employee),
):
    dish = crud_dish.set_status(db, id, status, current_employee.id)
    if not dish:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Dish not found")
    return success(_dish_out(dish))


@router.delete("", response_model=Result[None])
def delete_dishes(
    ids: str = Query(...),
    db: Session = Depends(db_session),
    _: Employee = Depends(get_current_employee),
):
    try:
        dish_ids: List[int] = [int(item) for item in ids.split(",") if item.strip()]
        crud_dish.delete_many(db, dish_ids)
    except ValueError as exc:
        raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return success()


user_router = APIRouter()


@user_router.get("/list", response_model=Result[List[DishOut]])
def user_list_dish(
    category_id: int = Query(..., alias="categoryId"),
    db: Session = Depends(db_session),
):
    dishes = crud_dish.list_by_category(db, category_id=category_id, only_enabled=True)
    return success([_dish_out(d) for d in dishes])
