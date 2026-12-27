"""Исправленная версия скрипта для обработки списка задач."""

import functools
import logging
from typing import Callable, List, Dict, Any

logger = logging.getLogger(__name__)
Task = Dict[str, Any]
TaskFilter = Callable[[List[Task]], List[Task]]

def create_priority_filter(min_priority: int) -> TaskFilter:
    """Фильтр: оставляет задачи с приоритетом не ниже min_priority."""
    def priority_filter(tasks: List[Task]) -> List[Task]:
        # Исправлено: было <=, стало >=
        return [t for t in tasks if t.get("priority", 0) >= min_priority]
    priority_filter.__name__ = f"priority_filter(>={min_priority})"
    return priority_filter

def create_status_filter(status: str) -> TaskFilter:
    """Фильтр: оставляет задачи с заданным статусом (без лишних пробелов)."""
    def status_filter(tasks: List[Task]) -> List[Task]:
        # Исправлено: добавлен strip() с обеих сторон
        target = status.strip()
        return [t for t in tasks if t.get("status", "").strip() == target]
    status_filter.__name__ = f"status_filter('{status}')"
    return status_filter

def create_deadline_filter(days_left: int) -> TaskFilter:
    """Фильтр: оставляет задачи со сроком не больше days_left дней."""
    def deadline_filter(tasks: List[Task]) -> List[Task]:
        # Исправлено: безопасное получение days_left через get()
        return [t for t in tasks if t.get("days_left", float("inf")) <= days_left]
    deadline_filter.__name__ = f"deadline_filter(<={days_left})"
    return deadline_filter

def create_pipeline(filters: List[TaskFilter]) -> TaskFilter:
    """Применяет фильтры последовательно слева направо."""
    def pipeline(tasks: List[Task]) -> List[Task]:
        result = tasks
        # Исправлено: убран reversed(filters)
        for f in filters:
            result = f(result)
        return result
    pipeline.__name__ = "pipeline"
    return pipeline

def log_calls(func: Callable) -> Callable:
    """Декоратор: логирует вызов функции и результат."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        logger.debug(f"{func.__name__}(args={args}, kwargs={kwargs}) -> {result}")
        return result
    return wrapper

def count_calls(func: Callable) -> Callable:
    """Декоратор: считает вызовы функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper

def retry(times: int = 3) -> Callable:
    """Декоратор: повторяет вызов до times раз при исключении."""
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

class TaskBoard:
    """Доска задач с историей применённых фильтров."""

    def __init__(self, tasks: List[Task]):
        # Исправлено: копируем список, чтобы внешние изменения не влияли
        self._tasks = list(tasks)
        self._history: List[str] = []

    def __call__(self, filter_func: Callable) -> None:
        """Применяет фильтр и записывает его имя в историю."""
        self._tasks = filter_func(self._tasks)
        name = getattr(filter_func, "__name__", str(filter_func))
        # Исправлено: добавлена запись имени фильтра в историю
        self._history.append(name)

    def __len__(self) -> int:
        return len(self._tasks)

    def __str__(self) -> str:
        preview = self._tasks[:3]
        lines = [
            f"  - {t.get('title', '?')} (приоритет: {t.get('priority', '?')}, {t.get('status', '?')})"
            for t in preview
        ]
        result = "Доска задач:\n" + "\n".join(lines)
        if len(self._tasks) > 3:
            result += f"\n  ... и ещё {len(self._tasks) - 3} задач"
        return result

    def history(self) -> List[str]:
        return list(self._history)

    @property
    def tasks(self) -> List[Task]:
        return list(self._tasks)

class TaskPipeline:
    """Конвейер последовательной фильтрации задач."""

    def __init__(self, filters: List[TaskFilter]):
        self._filters = list(filters)

    def process(self, tasks: List[Task]) -> List[Task]:
        """Применяет все фильтры по очереди и возвращает итоговый список."""
        current = list(tasks)
        for f in self._filters:
            name = getattr(f, "__name__", str(f))
            current = f(current)
            logger.debug(f"[{name}] осталось задач: {len(current)}")
        logger.debug(f"[FINAL] Итоговый результат: {len(current)} задач")
        # Исправлено: return вынесен за пределы цикла for
        return current

    def __len__(self) -> int:
        return len(self._filters)

    def __iter__(self):
        return iter(self._filters)

TASKS = [
    {"title": "Написать отчёт", "priority": 5, "status": "open ", "days_left": 3},
    {"title": "Исправить баг", "priority": 7, "status": "open", "days_left": 1},
    {"title": "Обновить документацию", "priority": 3, "status": "done", "days_left": 5},
    {"title": "Провести код-ревью", "priority": 5, "status": "open", "days_left": 3},
    {"title": "Подготовить релиз", "priority": 9, "status": "open", "days_left": 7},
    {"title": "Задача без дедлайна", "priority": 4, "status": "open"},
]

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
    pf = create_priority_filter(5)
    sf = create_status_filter("open")
    df = create_deadline_filter(3)
    result = create_pipeline([pf, sf, df])(TASKS)
    logger.info(f"Итоговое количество задач: {len(result)}")