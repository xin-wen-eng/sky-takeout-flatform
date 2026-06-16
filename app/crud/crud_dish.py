from typing import List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.models.category import Category
from app.models.dish import Dish, DishFlavor
from app.schemas.dish import DishCreate, DishUpdate


def _replace_flavors(db: Session, dish: Dish, flavors) -> None:
    dish.flavors.clear()
    db.flush()
    for flavor in flavors or []:
        dish.flavors.append(DishFlavor(name=flavor.name, value=flavor.value))


def create(db: Session, payload: DishCreate, current_employee_id: int) -> Dish:
    category = db.get(Category, payload.category_id)
    if not category:
        raise ValueError("Category not found")
    dish = Dish(
        name=payload.name,
        category_id=payload.category_id,
        price=payload.price,
        image=payload.image,
        description=payload.description,
        status=0,
        create_user=current_employee_id,
        update_user=current_employee_id,
    )
    db.add(dish)
    _replace_flavors(db, dish, payload.flavors)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ValueError("Dish name already exists")
    db.refresh(dish)
    return get(db, dish.id)


def get(db: Session, dish_id: int) -> Optional[Dish]:
    return db.execute(
        select(Dish).options(selectinload(Dish.flavors), selectinload(Dish.category)).where(Dish.id == dish_id)
    ).scalar_one_or_none()


def page_query(
    db: Session,
    page: int,
    page_size: int,
    name: Optional[str] = None,
    category_id: Optional[int] = None,
    status: Optional[int] = None,
) -> Tuple[int, List[Dish]]:
    stmt = select(Dish).options(selectinload(Dish.flavors), selectinload(Dish.category))
    count_stmt = select(func.count(Dish.id))
    if name:
        like = f"%{name}%"
        stmt = stmt.where(Dish.name.ilike(like))
        count_stmt = count_stmt.where(Dish.name.ilike(like))
    if category_id is not None:
        stmt = stmt.where(Dish.category_id == category_id)
        count_stmt = count_stmt.where(Dish.category_id == category_id)
    if status is not None:
        stmt = stmt.where(Dish.status == status)
        count_stmt = count_stmt.where(Dish.status == status)

    total = db.execute(count_stmt).scalar_one()
    records = db.execute(
        stmt.order_by(Dish.create_time.desc()).offset((page - 1) * page_size).limit(page_size)
    ).scalars().all()
    return total, records


def list_by_category(db: Session, category_id: int, only_enabled: bool = True) -> List[Dish]:
    stmt = select(Dish).options(selectinload(Dish.flavors), selectinload(Dish.category)).where(Dish.category_id == category_id)
    if only_enabled:
        stmt = stmt.where(Dish.status == 1)
    return db.execute(stmt.order_by(Dish.create_time.desc())).scalars().all()


def update(db: Session, payload: DishUpdate, current_employee_id: int) -> Optional[Dish]:
    dish = get(db, payload.id)
    if not dish:
        return None
    data = payload.model_dump(exclude_unset=True, exclude={"id", "flavors"})
    if "category_id" in data and not db.get(Category, data["category_id"]):
        raise ValueError("Category not found")
    for field, value in data.items():
        setattr(dish, field, value)
    if payload.flavors is not None:
        _replace_flavors(db, dish, payload.flavors)
    dish.update_user = current_employee_id
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ValueError("Dish name already exists")
    return get(db, dish.id)


def set_status(db: Session, dish_id: int, status: int, current_employee_id: int) -> Optional[Dish]:
    dish = get(db, dish_id)
    if not dish:
        return None
    dish.status = status
    dish.update_user = current_employee_id
    db.commit()
    return get(db, dish_id)


def delete_many(db: Session, ids: List[int]) -> int:
    dishes = db.execute(select(Dish).where(Dish.id.in_(ids))).scalars().all()
    if any(dish.status == 1 for dish in dishes):
        raise ValueError("Selling dishes cannot be deleted")
    for dish in dishes:
        db.delete(dish)
    db.commit()
    return len(dishes)
