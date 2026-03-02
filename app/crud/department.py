from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy.sql import delete

from app.core.constants import DEPTH_MIN_LENGTH
from app.crud.base import CRUDBase
from app.crud.employee import employee_crud
from app.models import Department
from app.schemas import EmployeeInfo


class CRUDDepartment(CRUDBase[Department]):
    """CRUD-класс для работы с подразделениями."""

    async def get_with_tree(
        self,
        obj_id: int,
        session: AsyncSession,
        depth: int = DEPTH_MIN_LENGTH,
    ) -> Department:
        """Получает объект по ID с загрузкой детей до указанной глубины."""
        stmt = select(self.model).where(self.model.id == obj_id)
        stmt = stmt.options(selectinload(Department.parent))
        if depth > 0:
            children_option = selectinload(Department.children)
            for _ in range(depth - 1):
                children_option = children_option.selectinload(
                    Department.children
                )
            stmt = stmt.options(children_option)
        result = await session.execute(stmt)
        return result.scalars().first()

    async def build_department_tree(
        self,
        dept: Department,
        depth: int,
        include_employees: bool,
        sort_by: str,
        session: AsyncSession,
    ) -> dict:
        """Рекурсивно строит дерево подразделений до заданной глубины."""
        children = []
        if depth > 0:
            for child in dept.children:
                child_tree = await self.build_department_tree(
                    child,
                    depth - 1,
                    include_employees,
                    sort_by,
                    session
                )
                children.append(child_tree)
        result = {
            "id": dept.id,
            "name": dept.name,
            "parent_id": dept.parent_id,
            "children": children,
        }
        if include_employees:
            employees_orm = await employee_crud.get_employees(
                dept.id,
                sort_by,
                session
            )
            employees = [
                EmployeeInfo.model_validate(e).model_dump(
                ) for e in employees_orm
            ]
            result["employees"] = employees
        return result

    async def delete_department(
            self,
            dept_id: int,
            session: AsyncSession
    ) -> None:
        """Удаляет подразделение по ID без каскадного удаления."""
        stmt = delete(Department).where(Department.id == dept_id)
        await session.execute(stmt)
        await session.commit()


department_crud = CRUDDepartment(Department)
