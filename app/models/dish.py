from sqlalchemy import Column, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import relationship

from app.models.base import AuditMixin, Base


class Dish(AuditMixin, Base):
    __tablename__ = "dish"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(32), nullable=False, unique=True, index=True)
    category_id = Column(Integer, ForeignKey("category.id"), nullable=False, index=True)
    price = Column(Numeric(10, 2), nullable=False)
    image = Column(String(255), nullable=False)
    description = Column(Text)
    status = Column(Integer, default=0, nullable=False)

    category = relationship("Category")
    flavors = relationship("DishFlavor", cascade="all, delete-orphan", back_populates="dish")


class DishFlavor(Base):
    __tablename__ = "dish_flavor"

    id = Column(Integer, primary_key=True, index=True)
    dish_id = Column(Integer, ForeignKey("dish.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(32), nullable=False)
    value = Column(String(255), nullable=False)

    dish = relationship("Dish", back_populates="flavors")
