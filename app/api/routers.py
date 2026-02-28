from fastapi import APIRouter

from app.api.endpoints import departments_router, employees_router

main_router = APIRouter()

main_router.include_router(
    departments_router,
    prefix="/departments",
    tags=["Подразделения"],
)

main_router.include_router(
    employees_router,
    prefix="/departments/{department_id}/employees",
    tags=["Сотрудники"],
)
