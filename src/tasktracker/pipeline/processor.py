"""Класс-конвейер TaskPipeline."""

import logging
from typing import Callable

logger = logging.getLogger(__name__)

class TaskPipeline:
    """Последовательно применяет фильтры к списку задач."""

    def __init__(self, filters: list[Callable]) -> None:
        self._filters = list(filters)

    def process(self, tasks: list[dict]) -> list[dict]:
        """Прогоняет задачи через все фильтры и возвращает результат."""
        current_tasks = tasks
        logger.debug("--- Старт конвейера ---")
        for f in self._filters:
            current_tasks = f(current_tasks)
            names_left = [t["name"] for t in current_tasks]
            logger.debug(f"Шаг '{f.__name__}': осталось {len(current_tasks)} задач.")
            logger.debug(f"Промежуточный список: {names_left}")
        logger.debug("--- Конец конвейера ---")
        return current_tasks

    def __len__(self) -> int:
        """Возвращает количество фильтров в конвейере."""
        return len(self._filters)

    def __iter__(self):
        """Позволяет перебирать фильтры в цикле for."""
        return iter(self._filters)