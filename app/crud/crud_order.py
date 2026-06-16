from datetime import datetime
from decimal import Decimal
from typing import List, Optional, Tuple
from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.crud.crud_shopping_cart import clean, list_user_cart
from app.models.order import Order, OrderDetail
from app.schemas.order import OrderSubmit


def submit_order(db: Session, user_id: int, payload: OrderSubmit) -> Order:
    cart_items = list_user_cart(db, user_id)
    if not cart_items:
        raise ValueError("Shopping cart is empty")

    amount = sum((Decimal(item.amount) * item.number for item in cart_items), Decimal("0.00"))
    order = Order(
        number=datetime.utcnow().strftime("%Y%m%d%H%M%S") + uuid4().hex[:8],
        status=Order.PENDING_PAYMENT,
        user_id=user_id,
        address_book_id=payload.address_book_id,
        order_time=datetime.utcnow(),
        pay_method=payload.pay_method,
        pay_status=0,
        amount=amount,
        remark=payload.remark,
        phone=payload.phone,
        address=payload.address,
        user_name=payload.user_name,
        consignee=payload.consignee,
    )
    db.add(order)
    db.flush()

    for item in cart_items:
        db.add(
            OrderDetail(
                name=item.name,
                order_id=order.id,
                dish_id=item.dish_id,
                setmeal_id=item.setmeal_id,
                dish_flavor=item.dish_flavor,
                number=item.number,
                amount=item.amount,
                image=item.image,
            )
        )

    clean(db, user_id)
    db.commit()
    return get(db, order.id)


def get(db: Session, order_id: int) -> Optional[Order]:
    return db.execute(
        select(Order).options(selectinload(Order.details)).where(Order.id == order_id)
    ).scalar_one_or_none()


def page_query(
    db: Session,
    user_id: Optional[int],
    page: int,
    page_size: int,
    status: Optional[int] = None,
) -> Tuple[int, List[Order]]:
    stmt = select(Order).options(selectinload(Order.details))
    count_stmt = select(func.count(Order.id))
    if user_id is not None:
        stmt = stmt.where(Order.user_id == user_id)
        count_stmt = count_stmt.where(Order.user_id == user_id)
    if status is not None:
        stmt = stmt.where(Order.status == status)
        count_stmt = count_stmt.where(Order.status == status)

    total = db.execute(count_stmt).scalar_one()
    records = db.execute(
        stmt.order_by(Order.order_time.desc()).offset((page - 1) * page_size).limit(page_size)
    ).scalars().all()
    return total, records


def mark_paid(db: Session, order_number: str, user_id: int) -> Optional[Order]:
    order = db.execute(
        select(Order).where(Order.number == order_number, Order.user_id == user_id)
    ).scalar_one_or_none()
    if not order:
        return None
    order.status = Order.TO_BE_CONFIRMED
    order.pay_status = 1
    order.checkout_time = datetime.utcnow()
    db.commit()
    return get(db, order.id)
