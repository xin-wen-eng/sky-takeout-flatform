from sqlalchemy import Column, Integer, String

from app.models.base import AuditMixin, Base


class Employee(AuditMixin, Base):
    __tablename__ = "employee"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    phone = Column(String(20))
    sex = Column(String(2))
    id_number = Column(String(20))
    status = Column(Integer, default=1, nullable=False)
