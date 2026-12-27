# task-tracker-cli

CLI-утилита для фильтрации и анализа списка задач в формате JSON.

![Python](https://img.shields.io/badge/Python-3.13-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Tests](https://img.shields.io/badge/Tests-60%20passed-brightgreen)
![Coverage](https://img.shields.io/badge/Coverage-93%25-brightgreen)
![GitHub](https://img.shields.io/badge/GitHub-lio--21%2Ftask--tracker--cli-black)

Ссылка на репозиторий: [https://github.com/lio-21/task-tracker-cli](https://github.com/lio-21/task-tracker-cli)

## Описание и формат данных

- **Предметная область:** задачи (Task Tracker)
- **Тип данных на входе:** `list[dict]` — список словарей с полями `name`, `priority`, `status`, `days_left`
- **Формат файла:** `.json` — каждая задача является записью с несколькими полями, а не плоским текстом или числом
- **Параметры фильтрации CLI:**
  - `--min-priority` (`int`) — минимальный приоритет задачи
  - `--status` (`str`) — статус задачи (`open`, `done` и т. п.)
  - `--days-left` (`int`) — максимальное число дней до срока

## Структура проекта

    task-tracker-cli/
    ├── main.py                      # CLI: argparse, pathlib, коды выхода, логирование
    ├── data/
    │   ├── input.json               # входные задачи
    │   ├── output.json              # результат запуска (не коммитится)
    │   └── app.log                  # журнал работы (не коммитится)
    ├── examples/
    │   ├── demo_usage.sh            # примеры запуска
    │   ├── bug_fixed.py             # исправленный отладочный скрипт
    │   └── profile_demo.py          # профилирование cProfile и timeit
    ├── src/
    │   └── tasktracker/
    │       ├── __init__.py          # __version__, публичный API
    │       ├── logger.py            # настройка logging
    │       ├── factories/           # фабрики-замыкания
    │       ├── decorators/          # @log_calls, @count_calls, @retry
    │       ├── analyzers/           # класс TaskBoard
    │       └── pipeline/            # класс TaskPipeline
    ├── tests/                       # 60 pytest-тестов
    │   ├── conftest.py
    │   ├── test_factories.py
    │   ├── test_decorators.py
    │   ├── test_analyzer.py
    │   ├── test_pipeline.py
    │   ├── test_edge_cases.py
    │   ├── test_logger.py
    │   ├── test_main.py
    │   └── test_bug_fixes.py
    ├── REPORT.md                    # отчёт об отладке и профилировании
    ├── REPORT_COVERAGE.md           # отчёт о покрытии кода
    ├── README.md
    ├── LICENSE                      # MIT
    ├── requirements.txt             # pytest, coverage
    └── .gitignore

## Установка и запуск

Требуется Python 3.13.

    # 1. Создать и активировать виртуальное окружение (в PyCharm создаётся автоматически)
    python -m venv .venv
    .\.venv\Scripts\activate

    # 2. Установить зависимости для тестов
    python -m pip install -r requirements.txt

    # 3. Посмотреть справку
    python main.py --help

    # 4. Режим process с фильтрами и подробным выводом
    python main.py -i data/input.json -o data/output.json --mode process --min-priority 3 --status open -v

    # 5. Режим analyze
    python main.py -i data/input.json --mode analyze --status open

    # 6. Режим stats
    python main.py -i data/input.json --mode stats --days-left 2

## Аргументы командной строки

| Аргумент | Короткий | Тип | Обязательный | По умолчанию | Назначение |
|---|---|---|---|---|---|
| `--input` | `-i` | `str` | да | — | путь к входному JSON-файлу |
| `--output` | `-o` | `str` | нет | `data/output.json` | путь к выходному JSON-файлу |
| `--mode` | `-m` | `str` (`process` / `analyze` / `stats`) | нет | `process` | режим работы |
| `--verbose` | `-v` | флаг | нет | `False` | подробный вывод (уровень DEBUG) |
| `--min-priority` | — | `int` | нет | `None` | фильтр по минимальному приоритету |
| `--status` | — | `str` | нет | `None` | фильтр по статусу |
| `--days-left` | — | `int` | нет | `None` | фильтр по числу дней до срока |
| `--help` | `-h` | — | — | — | справка от `argparse` |

Если не задан ни один фильтр, программа выводит предупреждение и возвращает исходные данные без изменений (это не ошибка).

## Режимы работы

- **process** — собирает конвейер из фабрик и применяет его к задачам. Без `-v` используется `create_pipeline`, с `-v` — класс `TaskPipeline` (логирует шаги).
- **analyze** — применяет фильтры через `TaskBoard` и выводит размер, `__str__` и историю операций `history()`.
- **stats** — выводит сводную статистику:
  1. всего задач;
  2. открытых (`open`);
  3. выполненных (`done`);
  4. средний приоритет;
  5. минимальный срок `days_left`.

## Коды выхода

| Ситуация | Код |
|---|---|
| Успешная работа или пустой входной файл (с предупреждением) | `0` |
| Файл не найден, путь является папкой, нет прав на чтение | `1` |
| Нет прав / не удалось записать выходной файл | `2` |
| Битый JSON или неверная структура (ожидался список словарей) | `3` |

## Логирование

Используется стандартный модуль `logging` (настройка — в `src/tasktracker/logger.py`, функция `setup_logging`).

- Логи пишутся одновременно в консоль и в файл `data/app.log` (режим дозаписи `"a"`, кодировка UTF-8).
- Формат строки: `[YYYY-MM-DD HH:MM:SS] [LEVEL] Сообщение`.
- Уровни:
  - `DEBUG` — шаги конвейера, вызовы `@log_calls`, параметры запуска при `-v`;
  - `INFO` — загрузка/сохранение файлов, результаты режимов `analyze` и `stats`;
  - `WARNING` — пустой файл, не заданы фильтры, повторные попытки в `@retry`;
  - `ERROR` — ошибки чтения/записи и неверный формат JSON.
- Без `-v` в консоли видны только `INFO`, `WARNING`, `ERROR`.
- С `-v` в консоль попадают все сообщения, включая `DEBUG`.
- В файл `data/app.log` всегда записываются все уровни от `DEBUG` и выше.

Пример строк в файле:

    [2026-12-27 18:49:48] [INFO] Загружен файл: data/input.json (307 символов)
    [2026-12-27 18:53:52] [ERROR] Файл не найден: data/no_such.json

## Отладка

Ошибки искались через встроенный отладчик PyCharm:

1. Кликнуть слева от номера строки, чтобы поставить точку останова (breakpoint).
2. Запустить отладку: `Shift+F9` (или кнопка с жуком).
3. Выполнять пошагово: `F8` (Step Over) и `F7` (Step Into).
4. Смотреть значения переменных в панели `Variables` или через `Add to Watches`.

Исправленная версия отладочного скрипта находится в `examples/bug_fixed.py`, проверяющие тесты — в `tests/test_bug_fixes.py`. Таблица найденных ошибок — в `REPORT.md`.

## Профилирование

Замеры производительности выполняются скриптом `examples/profile_demo.py`:

    python examples/profile_demo.py

Скрипт использует `cProfile` (топ функций по cumulative time), `timeit` (отдельные фильтры и конвейер) и сравнивает время работы режимов `process`, `analyze`, `stats`.

Также можно профилировать CLI напрямую:

    python -m cProfile -s cumulative main.py -i data/input.json --mode process --min-priority 3

Результаты замеров и рекомендации — в `REPORT.md`.

## Тестирование

Тесты написаны на `pytest`. Запуск:

    python -m pytest tests/ -v

Ожидаемый результат: 60 тестов, все проходят.

## Покрытие кода

Измерение покрытия:

    python -m coverage run -m pytest tests/ -v
    python -m coverage report -m

Текущее покрытие — 93% (TOTAL). Подробный отчёт и анализ — в `REPORT_COVERAGE.md`.

Для генерации HTML-отчёта:

    python -m coverage html

Файл `htmlcov/index.html` открывается в браузере; папка `htmlcov/` исключена из Git через `.gitignore`.

## Лицензия

MIT — см. файл [LICENSE](LICENSE).