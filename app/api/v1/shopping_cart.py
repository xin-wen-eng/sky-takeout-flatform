from typing import List

from fastapi import APIRouter, Depends, HTTPException, status as http_status
from sqlalchemy.orm import Session

from app.api.deps import db_session, get_current_user_id
from app.crud import crud_shopping_cart
from app.schemas.common import Result, success
from app.schemas.shopping_cart import ShoppingCartAdd, ShoppingCartOut, ShoppingCartSub

router = APIRouter()


@router.get("/list", response_model=Result[List[ShoppingCartOut]])
def list_cart(
    db: Session = Depends(db_session),
    user_id: int = Depends(get_current_user_id),
):
    return success(crud_shopping_cart.list_user_cart(db, user_id))


@router.post("/add", response_model=Result[ShoppingCartOut])
def add_cart(
    payload: ShoppingCartAdd,
    db: Session = Depends(db_session),
    user_id: int = Depends(get_current_user_id),
):
    try:
        item = crud_shopping_cart.add_item(db, user_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return success(item)


@router.post("/sub", response_model=Result[ShoppingCartOut])
def sub_cart(
    payload: ShoppingCartSub,
    db: Session = Depends(db_session),
    user_id: int = Depends(get_current_user_id),
):
    item = crud_shopping_cart.sub_item(db, user_id, payload)
    return success(item)


@router.delete("/clean", response_model=Result[None])
def clean_cart(
    db: Session = Depends(db_session),
    user_id: int = Depends(get_current_user_id),
):
    crud_shopping_cart.clean(db, user_id)
    return success()
