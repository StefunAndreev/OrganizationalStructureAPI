from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI

from app.api.routers import main_router
from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Контекстный менеджер жизненного цикла FastAPI."""
    yield


app = FastAPI(
    title=settings.app.title,
    description="FastAPI для организационной структуры",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(main_router)
