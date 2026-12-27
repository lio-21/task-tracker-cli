"""Класс-конвейер TaskPipeline."""

from typing import Callable

class TaskPipeline:
    """Последовательно применяет фильтры к списку задач и печатает шаги."""

    def __init__(self, filters: list[Callable]) -> None:
        self._filters = list(filters)

    def process(self, tasks: list[dict]) -> list[dict]:
        """Прогоняет задачи через все фильтры и возвращает результат."""
        current_tasks = tasks
        print("--- Старт конвейера ---")
        for f in self._filters:
            current_tasks = f(current_tasks)
            names_left = [t["name"] for t in current_tasks]
            print(f"Шаг '{f.__name__}': осталось {len(current_tasks)} задач.")
            print(f" Промежуточный список: {names_left}")
        print("--- Конец конвейера ---")
        return current_tasks

    def __len__(self) -> int:
        """Возвращает количество фильтров в конвейере."""
        return len(self._filters)

    def __iter__(self):
        """Позволяет перебирать фильтры в цикле for."""
        return iter(self._filters)