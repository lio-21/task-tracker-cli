"""Фабрики-замыкания для фильтрации списка задач."""

from typing import Callable

def create_priority_filter(min_priority: int) -> Callable[[list[dict]], list[dict]]:
    """Возвращает фильтр, оставляющий задачи с приоритетом >= min_priority."""
    def priority_func(tasks: list[dict]) -> list[dict]:
        result = []
        for task in tasks:
            if task["priority"] >= min_priority:
                result.append(task)
        return result
    return priority_func

def create_status_filter(status: str) -> Callable[[list[dict]], list[dict]]:
    """Возвращает фильтр, оставляющий задачи со статусом status."""
    def status_func(tasks: list[dict]) -> list[dict]:
        result = []
        for task in tasks:
            if task["status"] == status:
                result.append(task)
        return result
    return status_func

def create_deadline_filter(days_left: int) -> Callable[[list[dict]], list[dict]]:
    """Возвращает фильтр, оставляющий задачи со сроком <= days_left дней."""
    def deadline_func(tasks: list[dict]) -> list[dict]:
        result = []
        for task in tasks:
            if task["days_left"] <= days_left:
                result.append(task)
        return result
    return deadline_func

def create_pipeline(filters: list[Callable[[list[dict]], list[dict]]]) -> Callable[[list[dict]], list[dict]]:
    """Возвращает конвейер, последовательно применяющий filters к списку задач."""
    def pipeline(tasks: list[dict]) -> list[dict]:
        current_tasks = tasks
        for f in filters:
            current_tasks = f(current_tasks)
        return current_tasks
    return pipeline