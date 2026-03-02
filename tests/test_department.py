from http import HTTPStatus

import pytest


@pytest.mark.parametrize(
    "payload, status, description",
    (
        (
            {"name": "create_department", "parent_id": None},
            HTTPStatus.CREATED,
            "Должна быть возможность создать поразделение."
        ),
        (
            {"name": "parent_not_exist", "parent_id": 100},
            HTTPStatus.NOT_FOUND,
            "Нельзя создать подразделение без существующего родителя."
        ),
        (
            {"name": "with_parent", "parent_id": 1},
            HTTPStatus.CREATED,
            "Должна быть возможность создать поразделение с родителем."
        ),
        (
            {"parent_id": 1},
            HTTPStatus.UNPROCESSABLE_ENTITY,
            "Нельзя создать подразделение без имени."
        ),
    ),
    ids=[
        "create_department",
        "parent_not_exist",
        "with_parent",
        "without_name"
    ]
)
@pytest.mark.asyncio
async def test_create_department(
    client, payload, status, parent_department, description
):
    """Тест создания подразделения с различными сценариями."""
    response = await client.post("/departments/", json=payload)
    assert response.status_code == status, description


@pytest.mark.parametrize(
    "id, payload, status, description",
    (
        (
            1,
            {"parent_id": 5},
            HTTPStatus.CONFLICT,
            "Циклическая ссылка: подразделение не "
            "может быть потомком самого себя."
        ),
        (
            1,
            {"parent_id": 1},
            HTTPStatus.BAD_REQUEST,
            "Нельзя установливать подразделение родителем самого себя."
        ),
        (
            3,
            {
                "name": "Dept 2",
                "parent_id": 1
            },
            HTTPStatus.BAD_REQUEST,
            "Точно такого же подразделения в пределах "
            "одного родителя недолжно существовать."
        ),
    ),
    ids=[
        "circular_reference",
        "parent_himself",
        "duplicate_department",
    ]
)
@pytest.mark.asyncio
async def test_update_department(
    client, department_chain, id, payload, status, description
):
    """Тест обновления подразделения с проверкой бизнес‑ограничений."""
    response = await client.patch(f"/departments/{id}", json=payload)
    assert response.status_code == status, description


@pytest.mark.parametrize(
    "id, mode, reassign_to_department_id, status",
    (
        (1, "cascade", None, HTTPStatus.NO_CONTENT),
        (1, "reassign", 2, HTTPStatus.NO_CONTENT),
    ),
    ids=[
        "cascade",
        "reassign",
    ]
)
@pytest.mark.asyncio
async def test_remove_department(
    client,
    department_chain_with_employees,
    id,
    mode,
    reassign_to_department_id,
    status
):
    """Тест удаления подразделения с двумя режимами."""
    department_ids, dept_to_emps = department_chain_with_employees
    params = {"mode": mode}
    if mode == "reassign":
        params["reassign_to_department_id"] = reassign_to_department_id
    response = await client.delete(f"/departments/{id}", params=params)
    assert response.status_code == status, (
        "Статус не соответствует ожидаемому."
    )
    if mode == "cascade":
        await _assert_all_departments_deleted(client, department_ids)
    else:
        await _assert_department_deleted(client, id)
        for dept_id in department_ids:
            if dept_id != id:
                await _assert_department_exists(client, dept_id)
        await _assert_employees_reassigned(
            client,
            old_dept_id=id,
            new_dept_id=reassign_to_department_id,
            dept_to_emps=dept_to_emps
        )


async def _assert_all_departments_deleted(client, department_ids):
    """Проверяет, что все отделы из списка удалены."""
    for dept_id in department_ids:
        response = await client.get(f"/departments/{dept_id}")
        assert response.status_code != HTTPStatus.OK, (
            f"Отдел {dept_id} должен быть удалён при каскадном удалении"
        )


async def _assert_department_deleted(client, department_id):
    """Проверяет, что конкретный отдел удалён."""
    response = await client.get(f"/departments/{department_id}")
    assert response.status_code != HTTPStatus.OK, (
        f"Отдел {department_id} должен быть удалён"
    )


async def _assert_department_exists(client, department_id):
    """Проверяет, что отдел существует."""
    response = await client.get(f"/departments/{department_id}")
    assert response.status_code == HTTPStatus.OK, (
        f"Отдел {department_id} должен существовать"
    )


async def _assert_employees_reassigned(
        client,
        old_dept_id,
        new_dept_id,
        dept_to_emps
):
    """Проверяет перенос сотрудников из старого отдела в новый."""
    old_employees_count = len(dept_to_emps.get(old_dept_id, []))
    new_dept_response = await client.get(f"/departments/{new_dept_id}")
    new_dept_data = new_dept_response.json()
    new_employees = new_dept_data.get("employees", [])
    existing_new_count = len(dept_to_emps.get(new_dept_id, []))
    expected_total = existing_new_count + old_employees_count
    assert len(new_employees) == expected_total, (
        f"В новом отделе {new_dept_id} должно быть"
        f"{expected_total} сотрудников (было {existing_new_count}, "
        f"добавлено {old_employees_count}), но найдено {len(new_employees)}"
    )


@pytest.mark.parametrize(
    "id, depth, include_employees, sort_by, status",
    (
        (1, 3, True, "created_at", HTTPStatus.OK),
        (1, 4, False, "created_at", HTTPStatus.OK),
    ),
    ids=[
        "with_employees",
        "include_employees",
    ]
)
@pytest.mark.asyncio
async def test_get_department(
    client,
    department_chain_with_employees,
    id,
    depth,
    include_employees,
    sort_by,
    status,
):
    """Тест получения подразделения с настройкой параметров."""
    _, dept_to_emps = department_chain_with_employees
    response = await client.get(
        f"/departments/{id}",
        params={
            "depth": depth,
            "include_employees": include_employees,
            "sort_by": sort_by
        }
    )
    assert response.status_code == status, (
        "Статус не соответствует ожидаемому."
    )
    data = response.json()
    assert "children" in data
    if not include_employees:
        assert "employees" not in data, (
            "'employees' не должны присутствовать при include_employees=False"
        )
    else:
        expected_current_count = len(dept_to_emps.get(id, []))
        assert len(data["employees"]) == expected_current_count, (
            f"Должно быть {expected_current_count} сотрудников "
            "в текущем отделе при include_employees=True"
        )
        if data["employees"]:
            assert "full_name" in data["employees"][0], (
                "Сотрудник должен иметь поле full_name"
            )
            assert "position" in data["employees"][0], (
                "Сотрудник должен иметь поле position"
            )
        await _assert_children_structure(data["children"], dept_to_emps)
    await _assert_hierarchy_depth(data, depth, 0)


async def _assert_hierarchy_depth(node, max_depth, current_level):
    """Рекурсивно проверяет, что глубина иерархии не превышает max_depth."""
    if current_level == max_depth:
        assert not node["children"], (
            f"На уровне {max_depth} не должно быть дочерних отделов"
        )
        return
    if node["children"]:
        for child in node["children"]:
            await _assert_hierarchy_depth(child, max_depth, current_level + 1)


async def _assert_children_structure(children, dept_to_emps):
    """Рекурсивно проверяет сотрудников дочерних отделов."""
    for child in children:
        expected_child_count = len(dept_to_emps.get(child["id"], []))
        assert len(child["employees"]) == expected_child_count, (
            f"Отдел {child["id"]} должен иметь "
            f"{expected_child_count} сотрудников"
        )
        if child["children"]:
            await _assert_children_structure(child["children"], dept_to_emps)
