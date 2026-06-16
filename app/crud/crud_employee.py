from typing import List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import get_password_hash, verify_password
from app.models.employee import Employee
from app.schemas.employee import EmployeeCreate, EmployeeUpdate


DEFAULT_EMPLOYEE_PASSWORD = "123456"


def get_by_username(db: Session, username: str) -> Optional[Employee]:
    return db.execute(select(Employee).where(Employee.username == username)).scalar_one_or_none()


def get(db: Session, employee_id: int) -> Optional[Employee]:
    return db.get(Employee, employee_id)


def authenticate(db: Session, username: str, password: str) -> Optional[Employee]:
    employee = get_by_username(db, username)
    if not employee or employee.status == 0:
        return None
    if not verify_password(password, employee.password):
        return None
    return employee


def create(db: Session, payload: EmployeeCreate, current_employee_id: int = 1) -> Employee:
    employee = Employee(
        name=payload.name,
        username=payload.username,
        phone=payload.phone,
        sex=payload.sex,
        id_number=payload.id_number,
        status=1,
        password=get_password_hash(DEFAULT_EMPLOYEE_PASSWORD),
        create_user=current_employee_id,
        update_user=current_employee_id,
    )
    db.add(employee)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ValueError("Username already exists")
    db.refresh(employee)
    return employee


def page_query(db: Session, page: int, page_size: int, name: Optional[str] = None) -> Tuple[int, List[Employee]]:
    stmt = select(Employee)
    count_stmt = select(func.count(Employee.id))
    if name:
        like = f"%{name}%"
        stmt = stmt.where(Employee.name.ilike(like))
        count_stmt = count_stmt.where(Employee.name.ilike(like))

    total = db.execute(count_stmt).scalar_one()
    records = db.execute(
        stmt.order_by(Employee.create_time.desc()).offset((page - 1) * page_size).limit(page_size)
    ).scalars().all()
    return total, records


def set_status(db: Session, employee_id: int, status: int, current_employee_id: int) -> Optional[Employee]:
    employee = get(db, employee_id)
    if not employee:
        return None
    employee.status = status
    employee.update_user = current_employee_id
    db.commit()
    db.refresh(employee)
    return employee


def update(db: Session, payload: EmployeeUpdate, current_employee_id: int) -> Optional[Employee]:
    employee = get(db, payload.id)
    if not employee:
        return None
    data = payload.model_dump(exclude_unset=True, exclude={"id"})
    for field, value in data.items():
        setattr(employee, field, value)
    employee.update_user = current_employee_id
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ValueError("Username already exists")
    db.refresh(employee)
    return employee
