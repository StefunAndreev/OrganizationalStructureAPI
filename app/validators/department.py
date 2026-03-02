from http import HTTPStatus

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import department_crud
from app.models import Department


async def check_department_exists(
    session: AsyncSession,
    dept_id: int | None = None,
    parent_id: int | None = None,
) -> None:
    """Валидатор для проверки существования подразделения."""
    if dept_id is not None and not await department_crud.exists(
        id=dept_id,
        session=session
    ):
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail="Подразделения с таким id не существует.",
        )
    if parent_id is not None and not await department_crud.exists(
        id=parent_id,
        session=session
    ):
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail="Родительское подразделение с таким id не существует.",
        )


async def check_unique_department(
    session: AsyncSession,
    name: str,
    parent_id: int,
) -> None:
    """Валидатор уникальности подразделения в пределах одного родителя."""
    if await department_crud.exists(
        name=name,
        parent_id=parent_id,
        session=session
    ):
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail=(
                "Такое подразделение в пределах одного"
                "родителя уже существует."
            ),
        )


async def check_circular_reference(
    parent_id: int,
    dept_id: int,
    session: AsyncSession,
) -> None:
    """
    Валидатор для предотвращения циклических ссылок в иерархии подразделений.
    """
    if parent_id == dept_id:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail="Нельзя установить подразделение родителем самого себя."
        )
    if parent_id:
        ancestor = await department_crud.get(parent_id, session)
        while ancestor:
            if ancestor.id == dept_id:
                raise HTTPException(
                    status_code=HTTPStatus.CONFLICT,
                    detail=(
                        "Циклическая ссылка: подразделение не "
                        "может быть потомком самого себя."
                    )
                )
            if not ancestor.parent_id:
                break
            ancestor = await department_crud.get(ancestor.parent_id, session)


async def validate_and_process_department_deletion(
    mode: str,
    dept_id: int,
    dept: Department,
    session: AsyncSession,
    reassign_to_department_id: int | None = None,
) -> None:
    """
    Валидатор удаления подразделения с поддержкой разных режимов.
    """
    if mode == "reassign":
        if not reassign_to_department_id:
            raise HTTPException(
                status_code=HTTPStatus.BAD_REQUEST,
                detail=(
                    "Требуется назначить ID reassign_to_department_id "
                    "для переноса сотрудников."
                )
            )
        if reassign_to_department_id == dept_id:
            raise HTTPException(
                status_code=HTTPStatus.BAD_REQUEST,
                detail=(
                    "Невозможно перевести сотрудников в "
                    "подразделение, которое удаляется."
                )
            )
        await check_department_exists(session, reassign_to_department_id)
    else:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail="Укажите режим (mode) для удаления."
        )
