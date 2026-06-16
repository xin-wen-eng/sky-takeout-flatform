from sqlalchemy import Column, DateTime, Integer, Numeric, String
from datetime import datetime

from app.models.base import Base


class ShoppingCart(Base):
    __tablename__ = "shopping_cart"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(64), nullable=False)
    user_id = Column(Integer, nullable=False, index=True)
    dish_id = Column(Integer, index=True)
    setmeal_id = Column(Integer, index=True)
    dish_flavor = Column(String(50))
    number = Column(Integer, default=1, nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    image = Column(String(255))
    create_time = Column(DateTime, default=datetime.utcnow, nullable=False)
