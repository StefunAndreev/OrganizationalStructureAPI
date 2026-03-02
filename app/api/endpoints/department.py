from http import HTTPStatus
from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import DEPTH_MAX_LENGTH, DEPTH_MIN_LENGTH
from app.core.db import get_async_session
from app.crud import department_crud
from app.schemas import (DepartmentCreate, DepartmentInfo,
                         DepartmentInfoWithoutEmployees, DepartmentShortInfo,
                         DepartmentUpdate)
from app.services import log_action, reassign_department
from app.validators import (check_circular_reference, check_department_exists,
                            check_unique_department,
                            validate_and_process_department_deletion)

router = APIRouter()


@router.post(
    "/",
    response_model=DepartmentShortInfo,
    summary="Создание подразделения",
    status_code=HTTPStatus.CREATED,
)
@log_action("Создание подразделения.")
async def create_department(
    dept_data: DepartmentCreate,
    session: AsyncSession = Depends(get_async_session),
) -> DepartmentShortInfo:
    """Создание нового подразделения."""
    if dept_data.parent_id:
        await check_department_exists(session, parent_id=dept_data.parent_id)
        await check_unique_department(
            session,
            dept_data.name,
            dept_data.parent_id
        )
    return await department_crud.create(dept_data, session)


@router.get(
    "/{dept_id}",
    response_model=DepartmentInfo | DepartmentInfoWithoutEmployees,
    summary="Получение подразделения по ID",
)
@log_action("Получение подразделения по ID.")
async def get_department(
    dept_id: int,
    depth: int = Query(
        default=DEPTH_MIN_LENGTH,
        ge=DEPTH_MIN_LENGTH,
        le=DEPTH_MAX_LENGTH,
        description="Глубина просмотра вложенности подразделений (1–5)"
    ),
    include_employees: bool = Query(
        True,
        description="Показать сотрудников"
    ),
    sort_by: Literal["full_name", "created_at"] = Query(
        default="created_at",
        description="Поле для сортировки сотрудников по full_name, created_at"
    ),
    session: AsyncSession = Depends(get_async_session),
) -> DepartmentInfo | DepartmentInfoWithoutEmployees:
    """Получение подразделения по ID."""
    await check_department_exists(session, dept_id)
    dept = await department_crud.get_with_tree(
        dept_id,
        session,
        depth,
    )
    tree = await department_crud.build_department_tree(
        dept,
        depth,
        include_employees,
        sort_by,
        session
    )
    if include_employees:
        return DepartmentInfo(**tree)
    else:
        return DepartmentInfoWithoutEmployees(**tree)


@router.patch(
    "/{dept_id}",
    response_model=DepartmentUpdate,
    summary="Обновление подразделения по ID",
    status_code=HTTPStatus.OK,
)
@log_action("Обновление подразделения по ID.")
async def update_department(
    dept_id: int,
    dept_data: DepartmentUpdate,
    session: AsyncSession = Depends(get_async_session),
) -> DepartmentShortInfo:
    """Обновление подразделения по ID."""
    await check_department_exists(
        session,
        dept_id,
        dept_data.parent_id
    )
    await check_unique_department(
        session,
        dept_data.name,
        dept_data.parent_id
    )
    await check_circular_reference(
        dept_data.parent_id,
        dept_id,
        session
    )
    dept = await department_crud.get(dept_id, session)
    return await department_crud.update(dept, dept_data, session)


@router.delete(
    "/{dept_id}",
    summary="Удаление подразделения по ID",
    status_code=HTTPStatus.NO_CONTENT,
)
@log_action("Удаление подразделения по ID.")
async def remove_department(
        dept_id: int,
        mode: Literal["cascade", "reassign"] = Query(
            default="reassign",
            description=(
                "Каскадное удаление или с дальнейшим "
                "переводом сотрудников в др. подразделение"
            )
        ),
        reassign_to_department_id: int | None = Query(
            default=None,
            description=(
                "Укажите ID подразделения для перевода "
                "сотрудников перед удалением"
            )
        ),
        session: AsyncSession = Depends(get_async_session),
):
    """Удаление подразделения по ID."""
    await check_department_exists(session, dept_id)
    dept = await department_crud.get_with_tree(dept_id, session)
    if mode != "cascade":
        await validate_and_process_department_deletion(
            mode,
            dept_id,
            dept,
            session,
            reassign_to_department_id
        )
        await reassign_department(
            dept,
            reassign_to_department_id,
            session
        )
        await department_crud.delete_department(dept_id, session)
    else:
        return await department_crud.remove(dept, session)
