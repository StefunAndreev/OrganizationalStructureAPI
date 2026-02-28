from datetime import datetime

from sqlalchemy import Column, DateTime

from app.core.db import Base


class AbstractBasic(Base):
    """Абстрактная модель для объектов подразделений."""

    __abstract__ = True

    created_at = Column(DateTime(timezone=True), default=datetime.now)
