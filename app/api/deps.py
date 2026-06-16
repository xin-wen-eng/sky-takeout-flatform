from typing import Generator

from fastapi import Depends, Header, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.crud.crud_employee import get as get_employee
from app.models.employee import Employee


oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/admin/employee/login")


def db_session() -> Generator[Session, None, None]:
    yield from get_db()


def get_current_employee(
    db: Session = Depends(db_session),
    token: str = Depends(oauth2_scheme),
) -> Employee:
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        subject = payload.get("sub")
        if subject is None:
            raise credentials_error
        employee_id = int(subject)
    except (JWTError, ValueError):
        raise credentials_error

    employee = get_employee(db, employee_id)
    if employee is None or employee.status == 0:
        raise credentials_error
    return employee


def get_current_user_id(x_user_id: int = Header(default=1, alias="X-User-Id")) -> int:
    return x_user_id
