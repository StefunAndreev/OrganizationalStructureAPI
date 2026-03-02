import secrets
from pathlib import Path

from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent
ENV_FILE = BASE_DIR / ".env"


class CommonSettings(BaseSettings):
    """Базовый класс настроек."""

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
    )


BASE_CONFIG = CommonSettings.model_config


class AppSettings(BaseSettings):
    """Настройки приложения."""

    title: str = "API организационной структуры"
    secret: str = secrets.token_urlsafe(32)
    debug: bool = False

    model_config = BASE_CONFIG | {"env_prefix": "APP_"}


class PostgresSettings(CommonSettings):
    """Настройки базы данных PostgreSQL."""

    user: str = "admin"
    password: str = "admin"
    server: str = "db"
    port: int = 5432
    db: str = "postgres_db"

    @computed_field
    def url(self) -> str:
        """Возвращает url базы данных (PostgreSQL или SQLite при отладке)."""
        if settings.app.debug:
            return "sqlite+aiosqlite:///./debug.db"

        return (
            f"postgresql+asyncpg://{self.user}:{self.password}"
            f"@{self.server}:{self.port}/{self.db}"
        )

    model_config = BASE_CONFIG | {"env_prefix": "POSTGRES_"}


class Settings:
    """Агрегатор всех настроек."""

    app: AppSettings = AppSettings()
    database: PostgresSettings = PostgresSettings()


settings = Settings()
