from typing import Any, Generic, Type, TypeVar

from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from sqlalchemy import and_, exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AbstractBasic

ModelType = TypeVar("ModelType", bound=AbstractBasic)


class CRUDBase(Generic[ModelType]):
    """Базовый класс для CRUD-операций."""

    def __init__(self, model: Type[ModelType]) -> None:
        """Инициализирует класс."""
        self.model = model

    async def get(
        self,
        obj_id: int,
        session: AsyncSession,
    ) -> ModelType | None:
        """Получает объект по его ID."""
        db_obj = await session.execute(
            select(self.model).where(
                self.model.id == obj_id,
            ),
        )
        return db_obj.scalars().first()

    async def create(
        self,
        obj_in: BaseModel,
        session: AsyncSession,
    ) -> ModelType:
        """Создает новый объект на основе входных данных."""
        obj_in_data = obj_in.model_dump()
        db_obj = self.model(**obj_in_data)
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        return db_obj

    async def update(
        self,
        db_obj: ModelType,
        obj_in: BaseModel,
        session: AsyncSession,
    ) -> ModelType:
        """Обновляет существующий объект новыми данными."""
        obj_data = jsonable_encoder(db_obj)
        update_data = obj_in.model_dump(exclude_unset=True)
        for field in obj_data:
            if field in update_data:
                setattr(db_obj, field, update_data[field])
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        return db_obj

    async def remove(
            self,
            db_obj: BaseModel,
            session: AsyncSession,
    ):
        """Удаление объекта из базы данных."""
        await session.delete(db_obj)
        await session.commit()

    async def exists(
        self,
        session: AsyncSession,
        **kwargs: Any,
    ) -> bool:
        """Проверяет существование записи по переданным значениям."""
        filters = []
        for key, value in kwargs.items():
            field = getattr(self.model, key)
            if isinstance(value, list):
                filters.append(field.in_(value))
            elif isinstance(value, bool):
                filters.append(field.is_(value))
            else:
                filters.append(field == value)
        stmt = select(exists().where(and_(*filters)))
        return bool(await session.scalar(stmt))
