from decimal import Decimal
from typing import List, Optional

from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.models.dish import Dish
from app.models.shopping_cart import ShoppingCart
from app.schemas.shopping_cart import ShoppingCartAdd


def list_user_cart(db: Session, user_id: int) -> List[ShoppingCart]:
    return db.execute(
        select(ShoppingCart).where(ShoppingCart.user_id == user_id).order_by(ShoppingCart.create_time.asc())
    ).scalars().all()


def _find_existing(
    db: Session,
    user_id: int,
    dish_id: Optional[int],
    setmeal_id: Optional[int],
    dish_flavor: Optional[str],
) -> Optional[ShoppingCart]:
    return db.execute(
        select(ShoppingCart).where(
            and_(
                ShoppingCart.user_id == user_id,
                ShoppingCart.dish_id == dish_id,
                ShoppingCart.setmeal_id == setmeal_id,
                ShoppingCart.dish_flavor == dish_flavor,
            )
        )
    ).scalar_one_or_none()


def add_item(db: Session, user_id: int, payload: ShoppingCartAdd) -> ShoppingCart:
    if not payload.dish_id and not payload.setmeal_id:
        raise ValueError("dishId or setmealId is required")
    existing = _find_existing(db, user_id, payload.dish_id, payload.setmeal_id, payload.dish_flavor)
    if existing:
        existing.number += 1
        db.commit()
        db.refresh(existing)
        return existing

    if payload.setmeal_id:
        raise ValueError("Setmeal support is not implemented in this Python MVP")

    dish = db.get(Dish, payload.dish_id)
    if not dish or dish.status != 1:
        raise ValueError("Dish is not available")

    cart = ShoppingCart(
        name=dish.name,
        user_id=user_id,
        dish_id=dish.id,
        dish_flavor=payload.dish_flavor,
        number=1,
        amount=Decimal(dish.price),
        image=dish.image,
    )
    db.add(cart)
    db.commit()
    db.refresh(cart)
    return cart


def sub_item(db: Session, user_id: int, payload: ShoppingCartAdd) -> Optional[ShoppingCart]:
    item = _find_existing(db, user_id, payload.dish_id, payload.setmeal_id, payload.dish_flavor)
    if not item:
        return None
    if item.number <= 1:
        db.delete(item)
        db.commit()
        return None
    item.number -= 1
    db.commit()
    db.refresh(item)
    return item


def clean(db: Session, user_id: int) -> None:
    for item in list_user_cart(db, user_id):
        db.delete(item)
    db.commit()
