from datetime import datetime
from typing import Optional

from pydantic import Field

from app.schemas.common import CamelModel


class EmployeeLoginDTO(CamelModel):
    username: str = Field(..., examples=["admin"])
    password: str = Field(..., examples=["123456"])


class EmployeeLoginVO(CamelModel):
    id: int
    user_name: str
    name: str
    token: str


class EmployeeCreate(CamelModel):
    name: str
    username: str
    phone: Optional[str] = None
    sex: Optional[str] = None
    id_number: Optional[str] = None


class EmployeeUpdate(CamelModel):
    id: int
    name: Optional[str] = None
    username: Optional[str] = None
    phone: Optional[str] = None
    sex: Optional[str] = None
    id_number: Optional[str] = None


class EmployeeOut(CamelModel):
    id: int
    name: str
    username: str
    phone: Optional[str] = None
    sex: Optional[str] = None
    id_number: Optional[str] = None
    status: int
    create_time: datetime
    update_time: datetime
