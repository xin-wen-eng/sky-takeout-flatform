from typing import List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.dish import Dish
from app.schemas.category import CategoryCreate, CategoryUpdate


def create(db: Session, payload: CategoryCreate, current_employee_id: int) -> Category:
    category = Category(
        type=payload.type,
        name=payload.name,
        sort=payload.sort,
        status=1,
        create_user=current_employee_id,
        update_user=current_employee_id,
    )
    db.add(category)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ValueError("Category name already exists")
    db.refresh(category)
    return category


def get(db: Session, category_id: int) -> Optional[Category]:
    return db.get(Category, category_id)


def page_query(
    db: Session,
    page: int,
    page_size: int,
    type: Optional[int] = None,
    name: Optional[str] = None,
) -> Tuple[int, List[Category]]:
    stmt = select(Category)
    count_stmt = select(func.count(Category.id))
    if type is not None:
        stmt = stmt.where(Category.type == type)
        count_stmt = count_stmt.where(Category.type == type)
    if name:
        like = f"%{name}%"
        stmt = stmt.where(Category.name.ilike(like))
        count_stmt = count_stmt.where(Category.name.ilike(like))

    total = db.execute(count_stmt).scalar_one()
    records = db.execute(
        stmt.order_by(Category.sort.asc(), Category.create_time.desc()).offset((page - 1) * page_size).limit(page_size)
    ).scalars().all()
    return total, records


def list_by_type(db: Session, type: Optional[int] = None, only_enabled: bool = False) -> List[Category]:
    stmt = select(Category)
    if type is not None:
        stmt = stmt.where(Category.type == type)
    if only_enabled:
        stmt = stmt.where(Category.status == 1)
    return db.execute(stmt.order_by(Category.sort.asc(), Category.create_time.desc())).scalars().all()


def update(db: Session, payload: CategoryUpdate, current_employee_id: int) -> Optional[Category]:
    category = get(db, payload.id)
    if not category:
        return None
    data = payload.model_dump(exclude_unset=True, exclude={"id"})
    for field, value in data.items():
        setattr(category, field, value)
    category.update_user = current_employee_id
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ValueError("Category name already exists")
    db.refresh(category)
    return category


def set_status(db: Session, category_id: int, status: int, current_employee_id: int) -> Optional[Category]:
    category = get(db, category_id)
    if not category:
        return None
    category.status = status
    category.update_user = current_employee_id
    db.commit()
    db.refresh(category)
    return category


def delete(db: Session, category_id: int) -> bool:
    category = get(db, category_id)
    if not category:
        return False
    dish_count = db.execute(select(func.count(Dish.id)).where(Dish.category_id == category_id)).scalar_one()
    if dish_count:
        raise ValueError("Category is linked to dishes")
    db.delete(category)
    db.commit()
    return True
