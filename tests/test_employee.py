from http import HTTPStatus

import pytest


@pytest.mark.parametrize(
    "id, payload, status, description",
    (
        (
            1,
            {
                "full_name": "Иванов Иван Иванович",
                "position": "Менеджер",
                "hired_at": "2020-01-01"
            },
            HTTPStatus.CREATED,
            "Должна быть возможность создать сотрудника."
        ),
        (
            1,
            {
                "full_name": "Иванов Иван Иванович",
                "position": "Менеджер",
            },
            HTTPStatus.CREATED,
            "Можно создавать сотрудника без 'hired_at'."
        ),
        (
            1,
            {
                "position": "Менеджер",
            },
            HTTPStatus.UNPROCESSABLE_ENTITY,
            "Нельзя создавать сотрудника без имени."
        ),
        (
            1,
            {
                "full_name": "Иванов Иван Иванович",
            },
            HTTPStatus.UNPROCESSABLE_ENTITY,
            "Нельзя создать сотрудника без должности."
        ),
        (
            999,
            {
                "full_name": "Иванов Иван Иванович",
                "position": "Менеджер",
            },
            HTTPStatus.NOT_FOUND,
            "Нельзя создавать сотрудника в несуществующем отделе."
        ),

    ),
    ids=[
        "create_employee",
        "without_hired_at",
        "without_full_name",
        "without_position",
        "nonexistent_department"
    ]
)
@pytest.mark.asyncio
async def test_create_employee(
    client, payload, status, parent_department, description, id
):
    """Тест создания сотрудника с различными сценариями."""
    response = await client.post(
        f"/departments/{id}/employees/",
        json=payload
    )
    assert response.status_code == status, description
