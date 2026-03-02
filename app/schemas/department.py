from typing import List

from pydantic import BaseModel, ConfigDict, Field, PositiveInt

from app.core.constants import MIN_LENGTH, NAME_MAX_LENGTH
from app.schemas.employee import EmployeeInfo


class DepartmentBase(BaseModel):
    """Базовая схема для подразделений."""

    name: str | None = Field(
        None,
        min_length=MIN_LENGTH,
        max_length=NAME_MAX_LENGTH,
        description="Название подразделения",
        examples=["Backend"],
    )
    parent_id: PositiveInt | None = Field(
        None,
        description="ID подразделения",
        examples=[1],
    )


class DepartmentCreate(DepartmentBase):
    """Схема для создания нового подразделения."""

    name: str = Field(
        ...,
        min_length=MIN_LENGTH,
        max_length=NAME_MAX_LENGTH,
        description="Название подразделения",
        examples=["Backend"],
    )


class DepartmentUpdate(DepartmentBase):
    """Схема для обновления подразделения."""


class DepartmentShortInfo(DepartmentCreate):
    """Схема для представления подразделений."""

    id: int = Field(..., description="Уникальный идентификатор")

    model_config = ConfigDict(from_attributes=True)


class DepartmentInfo(DepartmentShortInfo):
    """Схема для представления подразделений."""

    employees: List[EmployeeInfo] = Field(
        default_factory=list,
        description="Список сотрудников отдела"
    )
    children: List["DepartmentInfo"] = Field(
        default_factory=list,
        description="Дети подразделений"
    )

    model_config = ConfigDict(from_attributes=True)


class DepartmentInfoWithoutEmployees(DepartmentShortInfo):
    """Схема для представления подразделений без сотрудников."""

    children: List["DepartmentInfo"] = Field(
        default_factory=list,
        description="Дети подразделений"
    )

    model_config = ConfigDict(from_attributes=True)


DepartmentInfo.model_rebuild()
