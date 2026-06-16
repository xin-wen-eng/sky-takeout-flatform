from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import SessionLocal, engine
from app.core.security import get_password_hash
from app.models import Category, Dish, DishFlavor, Employee, Order, OrderDetail, ShoppingCart
from app.models.base import Base
from app.api.v1 import category, dish, employee, order, shop, shopping_cart, upload


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
        admin = db.query(Employee).filter(Employee.username == "admin").first()
        if not admin:
            admin = Employee(
                name="Admin",
                username="admin",
                password=get_password_hash("123456"),
                phone="0000000000",
                sex="1",
                id_number="000000000000000000",
                status=1,
                create_user=1,
                update_user=1,
            )
            db.add(admin)
            db.commit()
    finally:
        db.close()


try:
    init_db()
except OperationalError as exc:
    print(f"Database initialization skipped: {exc}")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
)

if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(employee.router, prefix=f"{settings.API_V1_STR}/admin/employee", tags=["Employee"])
app.include_router(category.router, prefix=f"{settings.API_V1_STR}/admin/category", tags=["Category"])
app.include_router(dish.router, prefix=f"{settings.API_V1_STR}/admin/dish", tags=["Dish"])
app.include_router(upload.router, prefix=f"{settings.API_V1_STR}/admin/upload", tags=["Upload"])
app.include_router(shop.admin_router, prefix=f"{settings.API_V1_STR}/admin/shop", tags=["Shop"])
app.include_router(order.admin_router, prefix=f"{settings.API_V1_STR}/admin/order", tags=["Order"])

app.include_router(category.user_router, prefix=f"{settings.API_V1_STR}/user/category", tags=["User - Category"])
app.include_router(dish.user_router, prefix=f"{settings.API_V1_STR}/user/dish", tags=["User - Dish"])
app.include_router(shopping_cart.router, prefix=f"{settings.API_V1_STR}/user/shoppingCart", tags=["User - Cart"])
app.include_router(order.router, prefix=f"{settings.API_V1_STR}/user/order", tags=["User - Order"])
app.include_router(shop.user_router, prefix=f"{settings.API_V1_STR}/user/shop", tags=["User - Shop"])


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "version": settings.VERSION}
