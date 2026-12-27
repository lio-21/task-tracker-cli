"""Декораторы для логирования, подсчёта вызовов и повторов."""

import functools
from typing import Callable

def log_calls(func: Callable) -> Callable:
    """Декоратор: печатает аргументы вызова и результат функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"[LOG] Вызов '{func.__name__}' с аргументами: {args}, {kwargs}")
        result = func(*args, **kwargs)
        print(f"[LOG] Результат: {result}")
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
            for i in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    print(f"[RETRY] Попытка {i + 1} провалилось {e}")
            raise last_exception
        return wrapper
    return decorator