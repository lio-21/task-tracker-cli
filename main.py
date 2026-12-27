"""Точка входа CLI-утилиты task-tracker-cli."""

import argparse
import json
import logging
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from tasktracker import TaskBoard, TaskPipeline, __version__, setup_logging
from tasktracker.factories import (
    create_priority_filter,
    create_status_filter,
    create_deadline_filter,
    create_pipeline,
)

LOG_FILE = PROJECT_ROOT / "data" / "app.log"

def parse_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="task-tracker-cli",
        description="CLI-утилита для фильтрации и анализа списка задач (вариант 8).",
    )
    parser.add_argument("-i", "--input", required=True, help="Путь к входному JSON-файлу со списком задач")
    parser.add_argument("-o", "--output", default="data/output.json", help="Путь к выходному JSON-файлу")
    parser.add_argument(
        "-m", "--mode",
        choices=["process", "analyze", "stats"],
        default="process",
        help="Режим работы: process, analyze или stats",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="Подробный вывод (уровень DEBUG)")
    parser.add_argument("--min-priority", type=int, default=None, help="Минимальный приоритет задачи")
    parser.add_argument("--status", type=str, default=None, help="Статус задачи (open, done)")
    parser.add_argument("--days-left", type=int, default=None, help="Максимум дней до срока")
    return parser.parse_args()

def build_filters(args: argparse.Namespace) -> list:
    """Собирает список фильтров из фабрик по аргументам CLI."""
    filters = []
    if args.min_priority is not None:
        filters.append(create_priority_filter(args.min_priority))
    if args.status is not None:
        filters.append(create_status_filter(args.status))
    if args.days_left is not None:
        filters.append(create_deadline_filter(args.days_left))
    return filters

def load_data(input_path: Path, logger: logging.Logger) -> tuple[list | None, int]:
    """Читает JSON-файл. Возвращает (данные, код выхода)."""
    if not input_path.exists():
        logger.error(f"Файл не найден: {input_path.as_posix()}")
        return None, 1
    if input_path.is_dir():
        logger.error(f"Ожидался файл, но указана папка: {input_path.as_posix()}")
        return None, 1

    try:
        text = input_path.read_text(encoding="utf-8-sig")
    except PermissionError:
        logger.error(f"Нет прав на чтение файла: {input_path.as_posix()}")
        return None, 1
    except OSError as e:
        logger.error(f"Не удалось прочитать файл {input_path.as_posix()}: {e}")
        return None, 1

    if text.strip() == "":
        logger.warning(f"Файл пустой: {input_path.as_posix()}. Продолжаю с пустым списком.")
        return [], 0

    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        logger.error(f"Ошибка формата JSON в файле {input_path.as_posix()}: {e}")
        return None, 3

    if not isinstance(data, list):
        logger.error("Ошибка структуры: ожидался JSON-массив (список) задач.")
        return None, 3

    for item in data:
        if not isinstance(item, dict):
            logger.error("Ошибка структуры: каждый элемент списка должен быть объектом.")
            return None, 3

    logger.info(f"Загружен файл: {input_path.as_posix()} ({len(text)} символов)")
    return data, 0

def save_data(output_path: Path, data: list, logger: logging.Logger) -> int:
    """Записывает список задач в JSON. Возвращает код выхода (0 или 2)."""
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        logger.error(f"Не удалось создать папку {output_path.parent.as_posix()}: {e}")
        return 2

    try:
        text = json.dumps(data, ensure_ascii=False, indent=2)
        output_path.write_text(text, encoding="utf-8")
    except PermissionError:
        logger.error(f"Нет прав на запись файла: {output_path.as_posix()}")
        return 2
    except OSError as e:
        logger.error(f"Не удалось записать файл {output_path.as_posix()}: {e}")
        return 2

    logger.info(f"Сохранён файл: {output_path.as_posix()} ({len(data)} записей)")
    return 0

def mode_process(data: list, args: argparse.Namespace, logger: logging.Logger) -> list:
    """Режим process: прогоняет данные через конвейер фильтров."""
    filters = build_filters(args)
    if not filters:
        logger.warning("Фильтры не заданы — возвращаю исходные данные без изменений.")
        return data

    if args.verbose:
        processor = TaskPipeline(filters)
        logger.debug(f"Фильтров в конвейере: {len(processor)}")
        return processor.process(data)

    return create_pipeline(filters)(data)

def mode_analyze(data: list, args: argparse.Namespace, logger: logging.Logger) -> list:
    """Режим analyze: применяет фильтры через TaskBoard и показывает историю."""
    filters = build_filters(args)
    board = TaskBoard(list(data))

    for f in filters:
        logger.debug(f"Применяю фильтр: {f.__name__}")
        board(f)

    logger.info("=== Режим analyze ===")
    logger.info(str(board))
    logger.info(f"Количество задач после анализа: {len(board)}")
    logger.info(f"История операций: {board.history()}")
    return list(board._tasks)

def mode_stats(data: list, args: argparse.Namespace, logger: logging.Logger) -> list:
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

    logger.info("=== Режим stats ===")
    logger.info(f"Всего задач: {total}")
    logger.info(f"Открытых (open): {open_count}")
    logger.info(f"Выполненных (done): {done_count}")
    logger.info(f"Средний приоритет: {avg_priority:.2f}")
    logger.info(f"Минимальный срок (days_left): {min_days}")
    return actual

def main() -> int:
    """Связывает разбор аргументов, чтение, обработку и запись результата."""
    args = parse_args()
    logger = setup_logging(LOG_FILE, verbose=args.verbose)

    logger.debug(f"task-tracker-cli v{__version__}")
    logger.debug(f"Входной файл: {args.input}")
    logger.debug(f"Выходной файл: {args.output}")
    logger.debug(f"Режим: {args.mode}")

    data, exit_code = load_data(Path(args.input), logger)
    if exit_code != 0:
        return exit_code

    if args.mode == "process":
        result = mode_process(data, args, logger)
    elif args.mode == "analyze":
        result = mode_analyze(data, args, logger)
    else:
        result = mode_stats(data, args, logger)

    save_code = save_data(Path(args.output), result, logger)
    if save_code != 0:
        return save_code

    logger.info(f"Готово. Результат сохранён в {args.output}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())