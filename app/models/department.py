from sqlalchemy import Column, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship

from app.core.constants import NAME_MAX_LENGTH
from app.models import AbstractBasic


class Department(AbstractBasic):
    """Модель для подразделений."""

    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(NAME_MAX_LENGTH), nullable=False)
    parent_id = Column(
        Integer,
        ForeignKey("departments.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    parent = relationship(
        "Department",
        remote_side=[id],
        back_populates="children",
        lazy="selectin"
    )
    children = relationship(
        "Department",
        back_populates="parent",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    employees = relationship(
        "Employee",
        back_populates="department",
        cascade="save-update, merge, delete",
        lazy="selectin"
    )

    __table_args__ = (
        UniqueConstraint(
            "name",
            "parent_id",
            name="uq_department_name_parent"
        ),
    )
