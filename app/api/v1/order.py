from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status as http_status
from sqlalchemy.orm import Session

from app.api.deps import db_session, get_current_employee, get_current_user_id
from app.crud import crud_order
from app.models.employee import Employee
from app.schemas.common import PageResult, Result, success
from app.schemas.order import OrderOut, OrderSubmit, OrderSubmitVO

router = APIRouter()


@router.post("/submit", response_model=Result[OrderSubmitVO])
def submit_order(
    payload: OrderSubmit,
    db: Session = Depends(db_session),
    user_id: int = Depends(get_current_user_id),
):
    try:
        order = crud_order.submit_order(db, user_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return success(
        OrderSubmitVO(
            id=order.id,
            order_number=order.number,
            order_amount=order.amount,
            order_time=order.order_time,
        )
    )


@router.get("/historyOrders", response_model=Result[PageResult[OrderOut]])
def history_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, alias="pageSize", ge=1, le=100),
    status: Optional[int] = None,
    db: Session = Depends(db_session),
    user_id: int = Depends(get_current_user_id),
):
    total, records = crud_order.page_query(db, user_id=user_id, page=page, page_size=page_size, status=status)
    return success(PageResult[OrderOut](total=total, records=records))


@router.get("/orderDetail/{id}", response_model=Result[OrderOut])
def order_detail(
    id: int,
    db: Session = Depends(db_session),
    user_id: int = Depends(get_current_user_id),
):
    order = crud_order.get(db, id)
    if not order or order.user_id != user_id:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Order not found")
    return success(order)


@router.put("/payment", response_model=Result[OrderOut])
def payment(
    order_number: str = Query(..., alias="orderNumber"),
    db: Session = Depends(db_session),
    user_id: int = Depends(get_current_user_id),
):
    order = crud_order.mark_paid(db, order_number, user_id)
    if not order:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Order not found")
    return success(order)


admin_router = APIRouter()


@admin_router.get("/conditionSearch", response_model=Result[PageResult[OrderOut]])
def admin_order_search(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, alias="pageSize", ge=1, le=100),
    status: Optional[int] = None,
    db: Session = Depends(db_session),
    _: Employee = Depends(get_current_employee),
):
    total, records = crud_order.page_query(db, user_id=None, page=page, page_size=page_size, status=status)
    return success(PageResult[OrderOut](total=total, records=records))
