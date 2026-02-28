from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from app.core.constants import (FULL_NAME_MAX_LENGTH, MIN_LENGTH,
                                POSITION_MAX_LENGTH)


class EmployeeCreate(BaseModel):
    """Базовая схема для сотрудников."""

    full_name: str = Field(
        ...,
        min_length=MIN_LENGTH,
        max_length=FULL_NAME_MAX_LENGTH,
        description="ФИО",
        examples=["Иванов Иван Иванович"],
    )
    position: str = Field(
        ...,
        min_length=MIN_LENGTH,
        max_length=POSITION_MAX_LENGTH,
        description="Должность",
        examples=["Менеджер"],
    )
    hired_at: date | None = Field(
        None,
        description="Дата нанятия сотрудника",
        examples=["2020-01-01"],
    )


class EmployeeInfo(EmployeeCreate):
    """Схема для представления сотрудника."""

    id: int = Field(..., description="Уникальный идентификатор")

    model_config = ConfigDict(from_attributes=True)
