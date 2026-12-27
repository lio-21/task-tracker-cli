"""Класс-анализатор TaskBoard."""

from typing import Callable

class TaskBoard:
    """Хранит список задач и историю применённых к нему фильтров."""

    def __init__(self, tasks: list[dict]) -> None:
        self._tasks = tasks
        self._history: list[str] = []

    def __call__(self, filter_func: Callable) -> "TaskBoard":
        """Применяет фильтр к задачам и запоминает его имя в истории."""
        self._tasks = filter_func(self._tasks)
        self._history.append(filter_func.__name__)
        return self

    def __len__(self) -> int:
        """Возвращает количество задач."""
        return len(self._tasks)

    def __str__(self) -> str:
        """Краткое описание: сколько задач и первые три по имени."""
        task_names = [t["name"] for t in self._tasks[:3]]
        return f"TaskBoard (всего задач: {len(self._tasks)}). Первые 3: {task_names}"

    def history(self) -> list[str]:
        """Возвращает список имён применённых фильтров."""
        return self._history