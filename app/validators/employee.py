from http import HTTPStatus

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import employee_crud
from app.schemas import EmployeeCreate


async def check_employee_exists(
    department_id: int,
    employee_data: EmployeeCreate,
    session: AsyncSession,
) -> None:
    """Валидатор для проверки существования сотрудника в подразделении."""
    if await employee_crud.exists(
        department_id=department_id,
        full_name=employee_data.full_name,
        position=employee_data.position,
        session=session,
    ):
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT,
            detail=(
                "Сотрудник с таким именем и должностью "
                "в этом подразделении уже существует."
            ),
        )
