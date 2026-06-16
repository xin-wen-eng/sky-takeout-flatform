from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status as http_status
from sqlalchemy.orm import Session

from app.api.deps import db_session, get_current_employee
from app.core.security import create_access_token
from app.crud import crud_employee
from app.models.employee import Employee
from app.schemas.common import PageResult, Result, success
from app.schemas.employee import EmployeeCreate, EmployeeLoginDTO, EmployeeLoginVO, EmployeeOut, EmployeeUpdate

router = APIRouter()


@router.post("/login", response_model=Result[EmployeeLoginVO])
def login(payload: EmployeeLoginDTO, db: Session = Depends(db_session)):
    employee = crud_employee.authenticate(db, payload.username, payload.password)
    if not employee:
        raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail="Invalid username or password")
    token = create_access_token(employee.id)
    return success(EmployeeLoginVO(id=employee.id, user_name=employee.username, name=employee.name, token=token))


@router.post("", response_model=Result[EmployeeOut])
def create_employee(
    payload: EmployeeCreate,
    db: Session = Depends(db_session),
    current_employee: Employee = Depends(get_current_employee),
):
    try:
        employee = crud_employee.create(db, payload, current_employee.id)
    except ValueError as exc:
        raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return success(employee)


@router.get("/page", response_model=Result[PageResult[EmployeeOut]])
def page_employee(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, alias="pageSize", ge=1, le=100),
    name: Optional[str] = None,
    db: Session = Depends(db_session),
    _: Employee = Depends(get_current_employee),
):
    total, records = crud_employee.page_query(db, page=page, page_size=page_size, name=name)
    return success(PageResult[EmployeeOut](total=total, records=records))


@router.post("/status/{status}", response_model=Result[EmployeeOut])
def set_employee_status(
    status: int,
    id: int = Query(...),
    db: Session = Depends(db_session),
    current_employee: Employee = Depends(get_current_employee),
):
    employee = crud_employee.set_status(db, id, status, current_employee.id)
    if not employee:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Employee not found")
    return success(employee)


@router.get("/{id}", response_model=Result[EmployeeOut])
def get_employee(
    id: int,
    db: Session = Depends(db_session),
    _: Employee = Depends(get_current_employee),
):
    employee = crud_employee.get(db, id)
    if not employee:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Employee not found")
    return success(employee)


@router.put("", response_model=Result[EmployeeOut])
def update_employee(
    payload: EmployeeUpdate,
    db: Session = Depends(db_session),
    current_employee: Employee = Depends(get_current_employee),
):
    try:
        employee = crud_employee.update(db, payload, current_employee.id)
    except ValueError as exc:
        raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=str(exc))
    if not employee:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Employee not found")
    return success(employee)
