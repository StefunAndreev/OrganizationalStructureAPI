import functools
from typing import Any, Callable

from app.core import logger


def _extract_params(kwargs: dict[str, Any]) -> dict[str, Any]:
    """Обрабатывает параметры, исключая чувствительные и ненужные ключи."""
    exclude_keys = {
        'session',
        'credentials',
    }
    sensitive_fields = {'password'}
    params = {}
    for k, v in kwargs.items():
        if k in exclude_keys:
            continue
        if hasattr(v, 'dict') and callable(getattr(v, 'dict', None)):
            model_dict = v.dict(exclude_none=True)
            params[k] = {
                field: '[FILTERED]' if field in sensitive_fields else value
                for field, value in model_dict.items()
            }
        else:
            params[k] = v
    return params


def _log_start(action: str, params: dict[str, Any]) -> None:
    """Логирует запуск процесса."""
    msg = f'Запуск 🚀 {action}' + (f' | параметры: {params}' if params else '')
    logger.info(msg)


def _log_success(action: str) -> None:
    """Логирует успешное завершение процесса."""
    logger.info(f'Успешно ✅ {action}')


def _log_error(action: str, error: Exception) -> None:
    """Логирует неуспешное завершение процесса."""
    logger.error(f'Неудача ❌ {action} {str(error)}')


def log_action(
    action: str,
) -> Callable:
    """Декоратор для логирования процессов."""

    def wrapper(func: Callable) -> Callable:

        @functools.wraps(func)
        async def async_inner(*args: Any, **kwargs: Any) -> Any:
            params = _extract_params(kwargs)
            _log_start(action, params)
            try:
                result = await func(*args, **kwargs)
                _log_success(action)
                return result
            except Exception as e:
                _log_error(action, e)
                raise

        return async_inner

    return wrapper
