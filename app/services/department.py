
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Department


async def reassign_department(
    dept: Department,
    reassign_to_department_id: int,
    session: AsyncSession,
) -> None:
    """Перенос сотрудников и дочерних подразделений."""
    for emp in dept.employees:
        emp.department_id = reassign_to_department_id
    if dept.children:
        new_parent_id = dept.parent_id
        for child in dept.children:
            child.parent_id = new_parent_id
    await session.flush()
