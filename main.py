"""Точка входа CLI-утилиты task-tracker-cli (ЛР №10, вариант 8)."""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

# Корень проекта и папка src — чтобы import tasktracker работал из любого места
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from tasktracker import TaskBoard, TaskPipeline, __version__
from tasktracker.factories import (
    create_priority_filter,
    create_status_filter,
    create_deadline_filter,
    create_pipeline,
)

# Файл журнала работы программы (в Git не коммитится)
LOG_FILE = PROJECT_ROOT / "data" / "app.log"

def log_event(level: str, message: str) -> None:
    """Дописывает строку с временной меткой в data/app.log."""
    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{timestamp}] [{level}] {message}\n"
        with LOG_FILE.open("a", encoding="utf-8") as f:
            f.write(line)
    except OSError:
        # Если лог записать нельзя — не роняем программу
        pass

def parse_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="task-tracker-cli",
        description="CLI-утилита для фильтрации и анализа списка задач (вариант 8).",
    )
    parser.add_argument(
        "-i", "--input",
        required=True,
        help="Путь к входному JSON-файлу со списком задач",
    )
    parser.add_argument(
        "-o", "--output",
        default="data/output.json",
        help="Путь к выходному JSON-файлу (по умолчанию: data/output.json)",
    )
    parser.add_argument(
        "-m", "--mode",
        choices=["process", "analyze", "stats"],
        default="process",
        help="Режим работы: process, analyze или stats (по умолчанию: process)",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Подробный вывод шагов обработки",
    )
    parser.add_argument(
        "--min-priority",
        type=int,
        default=None,
        help="Оставить задачи с приоритетом не ниже указанного",
    )
    parser.add_argument(
        "--status",
        type=str,
        default=None,
        help="Оставить задачи с указанным статусом (например, open или done)",
    )
    parser.add_argument(
        "--days-left",
        type=int,
        default=None,
        help="Оставить задачи со сроком не больше указанного числа дней",
    )
    return parser.parse_args()

def build_filters(args: argparse.Namespace) -> list:
    """Собирает список фильтров из фабрик ЛР8 по аргументам CLI."""
    filters = []
    if args.min_priority is not None:
        filters.append(create_priority_filter(args.min_priority))
    if args.status is not None:
        filters.append(create_status_filter(args.status))
    if args.days_left is not None:
        filters.append(create_deadline_filter(args.days_left))
    return filters

def load_data(input_path: Path) -> tuple[list | None, int]:
    """Читает JSON-файл. Возвращает (данные, код_выхода).

    При ошибке данные равны None, а код_выхода — 1 или 3.
    """
    if not input_path.exists():
        msg = f"Файл не найден: {input_path.as_posix()}"
        log_event("ERROR", msg)
        print(f"Ошибка: {msg}")
        return None, 1

    if input_path.is_dir():
        msg = f"Ожидался файл, но указана папка: {input_path.as_posix()}"
        log_event("ERROR", msg)
        print(f"Ошибка: {msg}")
        return None, 1

    try:
        text = input_path.read_text(encoding="utf-8-sig")
    except PermissionError:
        msg = f"Нет прав на чтение файла: {input_path.as_posix()}"
        log_event("ERROR", msg)
        print(f"Ошибка: {msg}")
        return None, 1
    except OSError as e:
        msg = f"Не удалось прочитать файл {input_path.as_posix()}: {e}"
        log_event("ERROR", msg)
        print(f"Ошибка: {msg}")
        return None, 1

    if text.strip() == "":
        msg = f"Файл пустой: {input_path.as_posix()}"
        log_event("WARNING", msg)
        print(f"Предупреждение: {msg}. Продолжаю с пустым списком.")
        return [], 0

    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        msg = f"Ошибка формата JSON в файле {input_path.as_posix()}: {e}"
        log_event("ERROR", msg)
        print(f"Ошибка: {msg}")
        return None, 3

    if not isinstance(data, list):
        msg = "Ошибка структуры: ожидался JSON-массив (список) задач."
        log_event("ERROR", msg)
        print(f"Ошибка: {msg}")
        return None, 3

    for item in data:
        if not isinstance(item, dict):
            msg = "Ошибка структуры: каждый элемент списка должен быть объектом (словарём)."
            log_event("ERROR", msg)
            print(f"Ошибка: {msg}")
            return None, 3

    log_event("INFO", f"Загружен файл: {input_path.as_posix()} ({len(text)} символов)")
    return data, 0

def save_data(output_path: Path, data: list) -> int:
    """Записывает список задач в JSON. Возвращает код выхода (0 или 2)."""
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        msg = f"Не удалось создать папку {output_path.parent.as_posix()}: {e}"
        log_event("ERROR", msg)
        print(f"Ошибка: {msg}")
        return 2

    try:
        text = json.dumps(data, ensure_ascii=False, indent=2)
        output_path.write_text(text, encoding="utf-8")
    except PermissionError:
        msg = f"Нет прав на запись файла: {output_path.as_posix()}"
        log_event("ERROR", msg)
        print(f"Ошибка: {msg}")
        return 2
    except OSError as e:
        msg = f"Не удалось записать файл {output_path.as_posix()}: {e}"
        log_event("ERROR", msg)
        print(f"Ошибка: {msg}")
        return 2

    log_event("INFO", f"Сохранён файл: {output_path.as_posix()} ({len(data)} записей)")
    return 0

def mode_process(data: list, args: argparse.Namespace) -> list:
    """Режим process: прогоняет данные через конвейер фильтров."""
    filters = build_filters(args)
    if not filters:
        print("Фильтры не заданы — возвращаю исходные данные без изменений.")
        return data

    if args.verbose:
        processor = TaskPipeline(filters)
        print(f"[VERBOSE] Фильтров в конвейере: {len(processor)}")
        return processor.process(data)

    return create_pipeline(filters)(data)

def mode_analyze(data: list, args: argparse.Namespace) -> list:
    """Режим analyze: применяет фильтры через TaskBoard и показывает историю."""
    filters = build_filters(args)
    board = TaskBoard(list(data))

    for f in filters:
        if args.verbose:
            print(f"[VERBOSE] Применяю фильтр: {f.__name__}")
        board(f)

    print("=== Режим analyze ===")
    print(board)
    print(f"Количество задач после анализа: {len(board)}")
    print(f"История операций: {board.history()}")
    return list(board._tasks)

def mode_stats(data: list, args: argparse.Namespace) -> list:
    """Режим stats: выводит сводную статистику по задачам."""
    filters = build_filters(args)
    actual = create_pipeline(filters)(data) if filters else data

    total = len(actual)
    open_count = sum(1 for t in actual if t.get("status") == "open")
    done_count = sum(1 for t in actual if t.get("status") == "done")
    priorities = [t.get("priority", 0) for t in actual]
    avg_priority = sum(priorities) / total if total else 0.0
    days = [t.get("days_left", 0) for t in actual]
    min_days = min(days) if days else None

    print("=== Режим stats ===")
    print(f"Всего задач: {total}")
    print(f"Открытых (open): {open_count}")
    print(f"Выполненных (done): {done_count}")
    print(f"Средний приоритет: {avg_priority:.2f}")
    print(f"Минимальный срок (days_left): {min_days}")
    return actual

def main() -> int:
    """Связывает разбор аргументов, чтение, обработку и запись результата."""
    args = parse_args()

    if args.verbose:
        print(f"[VERBOSE] task-tracker-cli v{__version__}")
        print(f"[VERBOSE] Входной файл: {args.input}")
        print(f"[VERBOSE] Выходной файл: {args.output}")
        print(f"[VERBOSE] Режим: {args.mode}")

    data, exit_code = load_data(Path(args.input))
    if exit_code != 0:
        return exit_code

    if args.mode == "process":
        result = mode_process(data, args)
    elif args.mode == "analyze":
        result = mode_analyze(data, args)
    else:
        result = mode_stats(data, args)

    save_code = save_data(Path(args.output), result)
    if save_code != 0:
        return save_code

    print(f"Готово. Результат сохранён в {args.output}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())