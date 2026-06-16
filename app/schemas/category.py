from datetime import datetime
from typing import Optional

from app.schemas.common import CamelModel


class CategoryCreate(CamelModel):
    type: int
    name: str
    sort: int = 0


class CategoryUpdate(CamelModel):
    id: int
    type: Optional[int] = None
    name: Optional[str] = None
    sort: Optional[int] = None


class CategoryOut(CamelModel):
    id: int
    type: int
    name: str
    sort: int
    status: int
    create_time: datetime
    update_time: datetime
