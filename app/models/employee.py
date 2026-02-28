from sqlalchemy import Column, Date, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.core.constants import FULL_NAME_MAX_LENGTH, POSITION_MAX_LENGTH
from app.models import AbstractBasic


class Employee(AbstractBasic):
    """Модель для сотрудников."""

    __tablename__ = "employees"

    department_id = Column(
        Integer,
        ForeignKey("departments.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    full_name = Column(String(FULL_NAME_MAX_LENGTH), nullable=False)
    position = Column(String(POSITION_MAX_LENGTH), nullable=False)
    hired_at = Column(Date, nullable=True)

    department = relationship("Department", back_populates="employees")
