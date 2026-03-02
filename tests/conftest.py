from pathlib import Path

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (AsyncSession, async_sessionmaker,
                                    create_async_engine)
from sqlalchemy.pool import StaticPool

from app.models import Department, Employee
from main import app

try:
    from main import app  # noqa
except (NameError, ImportError) as error:
    raise AssertionError(
        'При импорте объекта приложения `app` из модуля `main` '
        f'возникло исключение:\n{type(error).__name__}: {error}.'
    )

try:
    from app.core.db import Base, get_async_session  # noqa
except (NameError, ImportError) as error:
    raise AssertionError(
        'При импорте объектов `Base, get_async_session` '
        'из модуля `app.core.db` возникло исключение:\n'
        f'{type(error).__name__}: {error}.'
    )


BASE_DIR = Path(__file__).resolve(strict=True).parent.parent


SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={'check_same_thread': False},
    poolclass=StaticPool
)

TestingSessionLocal = async_sessionmaker(
    class_=AsyncSession, autocommit=False, autoflush=False, bind=engine,
)


@pytest_asyncio.fixture
async def db_session():
    """Создаёт сессию БД для тестов."""
    async with TestingSessionLocal() as session:
        yield session


@pytest_asyncio.fixture(autouse=True)
async def init_db():
    """Инициализирует тестовую БД."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture(autouse=True)
def override_dependency():
    """Переопределяет зависимость get_async_session для тестовой сессии."""
    async def _get_test_session():
        async with TestingSessionLocal() as session:
            yield session

    app.dependency_overrides[get_async_session] = _get_test_session
    yield
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def client(db_session):
    """Создаёт тестовый HTTP-клиент с переопределённой сессией БД."""
    app.dependency_overrides[get_async_session] = lambda: db_session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def parent_department(db_session: AsyncSession):
    """Создаёт родительское подразделение для тестов."""
    parent = Department(name="Parent Dept", parent_id=None)
    db_session.add(parent)
    await db_session.commit()
    await db_session.refresh(parent)
    return parent


@pytest_asyncio.fixture
async def department_chain(db_session: AsyncSession):
    """Создаёт цепочку подразделений (Dept 1 → Dept 2 → … → Dept 5)."""
    root = Department(name="Dept 1")
    db_session.add(root)
    await db_session.commit()
    await db_session.refresh(root)
    ids = [root.id]
    for i in range(2, 6):
        parent = ids[-1]
        dept = Department(name=f"Dept {i}", parent_id=parent)
        db_session.add(dept)
        await db_session.commit()
        await db_session.refresh(dept)
        ids.append(dept.id)
    return ids


@pytest_asyncio.fixture
async def department_chain_with_employees(db_session: AsyncSession):
    """Создаёт цепочку подразделений с сотрудниками."""
    root = Department(name="Dept 1")
    db_session.add(root)
    await db_session.commit()
    await db_session.refresh(root)
    root_id = root.id
    department_ids = [root_id]
    dept_to_emps = {root_id: []}
    for k in range(5):
        emp = Employee(
            full_name=f"Root Emp {k}",
            position=f"Pos {k}",
            department_id=root_id
        )
        db_session.add(emp)
        dept_to_emps[root_id].append(emp)
    await db_session.commit()
    for i in range(2, 6):
        parent_id = department_ids[-1]
        dept = Department(name=f"Dept {i}", parent_id=parent_id)
        db_session.add(dept)
        await db_session.commit()
        await db_session.refresh(dept)
        dept_id = dept.id
        department_ids.append(dept_id)
        dept_to_emps[dept_id] = []
        for k in range(5):
            emp = Employee(
                full_name=f"Dept {i} Emp {k}",
                position=f"Pos {k}",
                department_id=dept_id
            )
            db_session.add(emp)
            dept_to_emps[dept_id].append(emp)
        await db_session.commit()
    return department_ids, dept_to_emps
