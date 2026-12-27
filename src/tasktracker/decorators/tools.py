"""Декораторы для логирования, подсчёта вызовов и повторов."""

import functools
import logging
from typing import Callable

logger = logging.getLogger(__name__)

def log_calls(func: Callable) -> Callable:
    """Декоратор: логирует аргументы вызова и результат функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger.debug(f"Вызов '{func.__name__}' с аргументами: args={args}, kwargs={kwargs}")
        result = func(*args, **kwargs)
        logger.debug(f"Результат '{func.__name__}': {result}")
        return result
    return wrapper

def count_calls(func: Callable) -> Callable:
    """Декоратор: считает вызовы функции в wrapper.call_count."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper

def retry(times: int = 3) -> Callable:
    """Декоратор с параметром: повторяет вызов до times раз при исключении."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    logger.warning(f"Попытка {attempt + 1}/{times} не удалась: {e}")
            raise last_exception
        return wrapper
    return decorator