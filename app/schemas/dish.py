from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from app.schemas.common import CamelModel


class DishFlavorIn(CamelModel):
    name: str
    value: str


class DishFlavorOut(DishFlavorIn):
    id: int
    dish_id: int


class DishCreate(CamelModel):
    name: str
    category_id: int
    price: Decimal
    image: str
    description: Optional[str] = None
    flavors: List[DishFlavorIn] = []


class DishUpdate(CamelModel):
    id: int
    name: Optional[str] = None
    category_id: Optional[int] = None
    price: Optional[Decimal] = None
    image: Optional[str] = None
    description: Optional[str] = None
    flavors: Optional[List[DishFlavorIn]] = None


class DishOut(CamelModel):
    id: int
    name: str
    category_id: int
    category_name: Optional[str] = None
    price: Decimal
    image: str
    description: Optional[str] = None
    status: int
    create_time: datetime
    update_time: datetime
    flavors: List[DishFlavorOut] = []
