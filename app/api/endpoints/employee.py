from http import HTTPStatus

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.crud import employee_crud
from app.schemas import EmployeeCreate, EmployeeInfo
from app.services import log_action
from app.validators import check_department_exists, check_employee_exists

router = APIRouter()


@router.post(
    "/",
    response_model=EmployeeInfo,
    summary="Создание сотрудника",
    status_code=HTTPStatus.CREATED,
)
@log_action("Создание сотрудника.")
async def create_employee(
    dept_id: int,
    employee_data: EmployeeCreate,
    session: AsyncSession = Depends(get_async_session),
) -> EmployeeInfo:
    """Создание нового сотрудника в подразделении."""
    await check_department_exists(session, dept_id)
    await check_employee_exists(
        dept_id,
        employee_data,
        session
    )
    return await employee_crud.create_in_department(
        dept_id,
        employee_data,
        session
    )
