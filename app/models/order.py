from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship

from app.models.base import Base, TimestampMixin


class Order(TimestampMixin, Base):
    __tablename__ = "orders"

    PENDING_PAYMENT = 1
    TO_BE_CONFIRMED = 2
    CONFIRMED = 3
    DELIVERY_IN_PROGRESS = 4
    COMPLETED = 5
    CANCELLED = 6

    id = Column(Integer, primary_key=True, index=True)
    number = Column(String(50), unique=True, nullable=False, index=True)
    status = Column(Integer, default=PENDING_PAYMENT, nullable=False)
    user_id = Column(Integer, nullable=False, index=True)
    address_book_id = Column(Integer)
    order_time = Column(DateTime, nullable=False)
    checkout_time = Column(DateTime)
    pay_method = Column(Integer, default=1, nullable=False)
    pay_status = Column(Integer, default=0, nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    remark = Column(String(255))
    phone = Column(String(20))
    address = Column(String(255))
    user_name = Column(String(32))
    consignee = Column(String(32))
    cancel_reason = Column(String(255))
    rejection_reason = Column(String(255))
    cancel_time = Column(DateTime)
    estimated_delivery_time = Column(DateTime)
    delivery_status = Column(Integer, default=1)
    delivery_time = Column(DateTime)
    pack_amount = Column(Integer, default=0)
    tableware_number = Column(Integer, default=0)
    tableware_status = Column(Integer, default=1)

    details = relationship("OrderDetail", cascade="all, delete-orphan", back_populates="order")


class OrderDetail(Base):
    __tablename__ = "order_detail"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(64), nullable=False)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True)
    dish_id = Column(Integer)
    setmeal_id = Column(Integer)
    dish_flavor = Column(String(50))
    number = Column(Integer, nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    image = Column(String(255))

    order = relationship("Order", back_populates="details")
