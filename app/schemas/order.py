from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from app.schemas.common import CamelModel


class OrderSubmit(CamelModel):
    address_book_id: Optional[int] = None
    pay_method: int = 1
    remark: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    user_name: Optional[str] = None
    consignee: Optional[str] = None


class OrderSubmitVO(CamelModel):
    id: int
    order_number: str
    order_amount: Decimal
    order_time: datetime


class OrderDetailOut(CamelModel):
    id: int
    name: str
    dish_id: Optional[int] = None
    setmeal_id: Optional[int] = None
    dish_flavor: Optional[str] = None
    number: int
    amount: Decimal
    image: Optional[str] = None


class OrderOut(CamelModel):
    id: int
    number: str
    status: int
    user_id: int
    amount: Decimal
    order_time: datetime
    checkout_time: Optional[datetime] = None
    remark: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    consignee: Optional[str] = None
    details: List[OrderDetailOut] = []
