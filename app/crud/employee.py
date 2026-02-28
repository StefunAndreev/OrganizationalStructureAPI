from typing import List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models import Employee
from app.schemas import EmployeeCreate


class CRUDEmployee(CRUDBase[Employee]):
    """CRUD-класс для работы с сотрудниками."""

    async def create_in_department(
        self,
        dept_id: int,
        obj_in: EmployeeCreate,
        session: AsyncSession,
    ) -> Employee:
        """Создать нового сотрудника в конкретном подразделении."""
        data = obj_in.model_dump()
        data["department_id"] = dept_id
        db_obj = self.model(**data)
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        return db_obj

    async def get_employees(
        self,
        obj_id: int,
        include_employees: bool,
        sort_by: str,
        session: AsyncSession,
        limit: int = 100,
    ) -> List[Employee]:
        if not include_employees:
            return []
        query = select(Employee).where(Employee.department_id == obj_id)
        if sort_by == "full_name":
            query = query.order_by(Employee.full_name)
        else:
            query = query.order_by(Employee.created_at)
        result = await session.execute(query.limit(limit))
        return result.scalars().all()


employee_crud = CRUDEmployee(Employee)
