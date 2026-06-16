from datetime import datetime
from decimal import Decimal
from typing import Optional

from app.schemas.common import CamelModel


class ShoppingCartAdd(CamelModel):
    dish_id: Optional[int] = None
    setmeal_id: Optional[int] = None
    dish_flavor: Optional[str] = None


class ShoppingCartSub(ShoppingCartAdd):
    pass


class ShoppingCartOut(CamelModel):
    id: int
    name: str
    user_id: int
    dish_id: Optional[int] = None
    setmeal_id: Optional[int] = None
    dish_flavor: Optional[str] = None
    number: int
    amount: Decimal
    image: Optional[str] = None
    create_time: datetime
