from sqlalchemy import Column, Integer, String

from app.models.base import AuditMixin, Base


class Category(AuditMixin, Base):
    __tablename__ = "category"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(Integer, nullable=False, index=True)
    name = Column(String(32), nullable=False, unique=True, index=True)
    sort = Column(Integer, default=0, nullable=False)
    status = Column(Integer, default=1, nullable=False)
