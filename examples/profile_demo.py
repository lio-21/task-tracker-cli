"""Профилирование проекта через cProfile и timeit."""

import cProfile
import pstats
import sys
import timeit
from io import StringIO
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))
sys.path.insert(0, str(PROJECT_ROOT / "examples"))

from tasktracker import TaskBoard
from tasktracker.factories import (
    create_priority_filter,
    create_status_filter,
    create_deadline_filter,
    create_pipeline,
)
from tasktracker.pipeline import TaskPipeline

def make_tasks(n: int = 200) -> list[dict]:
    """Генерирует n задач для профилирования."""
    tasks = []
    for i in range(n):
        tasks.append({
            "name": f"Задача {i}",
            "priority": (i % 10) + 1,
            "status": "open" if i % 2 == 0 else "done",
            "days_left": i % 15,
        })
    return tasks

def run_pipeline(tasks: list[dict]) -> list[dict]:
    """Прогон через TaskPipeline с тремя фильтрами."""
    filters = [
        create_priority_filter(3),
        create_status_filter("open"),
        create_deadline_filter(10),
    ]
    return TaskPipeline(filters).process(tasks)

def run_process_mode(tasks: list[dict]) -> list[dict]:
    """Режим process (тихий, через create_pipeline)."""
    filters = [create_priority_filter(3), create_status_filter("open")]
    return create_pipeline(filters)(tasks)

def run_analyze_mode(tasks: list[dict]) -> list[dict]:
    """Режим analyze (через TaskBoard)."""
    board = TaskBoard(list(tasks))
    board(create_priority_filter(3))
    board(create_status_filter("open"))
    return list(board._tasks)

def run_stats_mode(tasks: list[dict]) -> int:
    """Режим stats: подсчёт статистики."""
    actual = run_process_mode(tasks)
    total = len(actual)
    _ = sum(1 for t in actual if t.get("status") == "open")
    _ = sum(1 for t in actual if t.get("status") == "done")
    _ = sum(t.get("priority", 0) for t in actual) / total if total else 0.0
    return total

def main() -> None:
    tasks = make_tasks(200)

    # 1. cProfile
    sys.stdout.write("=== cProfile (топ-10 по cumulative) ===\n")
    pr = cProfile.Profile()
    pr.enable()
    for _ in range(10):
        run_pipeline(tasks)
    pr.disable()

    s = StringIO()
    ps = pstats.Stats(pr, stream=s).sort_stats("cumulative")
    ps.print_stats(10)
    sys.stdout.write(s.getvalue())

    # 2. timeit для одного фильтра
    t_filter = timeit.timeit(
        stmt=lambda: create_priority_filter(3)(tasks),
        number=1000,
    )
    sys.stdout.write(f"\ntimeit: 1000 вызовов create_priority_filter(3): {t_filter:.4f} сек\n")

    # 3. timeit для конвейера
    t_pipe = timeit.timeit(
        stmt=lambda: run_pipeline(tasks),
        number=200,
    )
    sys.stdout.write(f"timeit: 200 вызовов TaskPipeline.process: {t_pipe:.4f} сек\n")

    # 4. Сравнение режимов
    sys.stdout.write("\n=== Сравнение режимов (100 прогонов) ===\n")
    for name, fn in [
        ("process", run_process_mode),
        ("analyze", run_analyze_mode),
        ("stats", run_stats_mode),
    ]:
        elapsed = timeit.timeit(stmt=lambda f=fn: f(tasks), number=100)
        sys.stdout.write(f"{name:8s}: {elapsed:.4f} сек (100 запусков)\n")

if __name__ == "__main__":
    main()