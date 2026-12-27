# task-tracker-cli

CLI-утилита для управления и фильтрации списка задач.  
Лабораторная работа № 10, вариант 8 (Closure_2).

![Python](https://img.shields.io/badge/Python-3.13-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Tests](https://img.shields.io/badge/Tests-16%20passed-brightgreen)
![GitHub](https://img.shields.io/badge/GitHub-lio--21%2Ftask--tracker--cli-black)

Ссылка на репозиторий: [https://github.com/lio-21/task-tracker-cli](https://github.com/lio-21/task-tracker-cli)

## Вариант и предметная область

- **Вариант ЛР №8:** Closure_2
- **Предметная область:** задачи (Task Tracker)
- **Тип данных на входе:** `list[dict]` — список словарей с полями `name`, `priority`, `status`, `days_left`
- **Формат файла:** `.json` — выбран потому, что каждая задача является записью с несколькими полями, а не плоским текстом или числом
- **Параметры фильтрации CLI:**
  - `--min-priority` (`int`) — минимальный приоритет задачи
  - `--status` (`str`) — статус задачи (`open`, `done` и т. п.)
  - `--days-left` (`int`) — максимальное число дней до срока

## Структура проекта

```text
task-tracker-cli/
├── main.py                    # CLI: argparse, pathlib, коды выхода, лог
├── data/
│   ├── input.json             # входные задачи
│   ├── output.json            # результат запуска (не коммитится)
│   └── app.log                # журнал работы (не коммитится)
├── examples/
│   └── demo_usage.sh          # примеры запуска
├── src/
│   └── tasktracker/
│       ├── __init__.py        # __version__, публичный API
│       ├── factories/         # Задание 1 ЛР8: фабрики-замыкания
│       ├── decorators/        # Задание 2 ЛР8: @log_calls, @count_calls, @retry
│       ├── analyzers/         # Задание 3 ЛР8: TaskBoard
│       └── pipeline/          # Задание 4 ЛР8: TaskPipeline
├── tests/                     # 16 unittest-тестов
├── README.md
├── LICENSE                    # MIT
├── requirements.txt           # только стандартная библиотека
└── .gitignore
```

## Установка и запуск

Требуется Python 3.13. Внешние зависимости не нужны.

```bash
# 1. Создать и активировать виртуальное окружение (в PyCharm создаётся автоматически)
python -m venv .venv
.\.venv\Scripts\activate

# 2. Посмотреть справку
python main.py --help

# 3. Режим process с фильтрами и подробным выводом
python main.py -i data/input.json -o data/output.json --mode process --min-priority 3 --status open -v

# 4. Режим analyze
python main.py -i data/input.json --mode analyze --status open

# 5. Режим stats
python main.py -i data/input.json --mode stats --days-left 2
```

## Аргументы командной строки

| Аргумент | Короткий | Тип | Обязательный | По умолчанию | Назначение |
|---|---|---|---|---|---|
| `--input` | `-i` | `str` | да | — | путь к входному JSON-файлу |
| `--output` | `-o` | `str` | нет | `data/output.json` | путь к выходному JSON-файлу |
| `--mode` | `-m` | `str` (`process` / `analyze` / `stats`) | нет | `process` | режим работы |
| `--verbose` | `-v` | флаг | нет | `False` | подробный вывод шагов |
| `--min-priority` | — | `int` | нет | `None` | фильтр по минимальному приоритету |
| `--status` | — | `str` | нет | `None` | фильтр по статусу |
| `--days-left` | — | `int` | нет | `None` | фильтр по числу дней до срока |
| `--help` | `-h` | — | — | — | справка от `argparse` |

Если не задан ни один фильтр, программа выводит предупреждение и возвращает исходные данные без изменений (это не ошибка).

## Режимы работы

- **process** — собирает конвейер из фабрик ЛР8 и применяет его к задачам. Без `-v` используется фабрика `create_pipeline`, с `-v` — класс `TaskPipeline` (печатает шаги).
- **analyze** — применяет фильтры через класс `TaskBoard` и выводит размер, `__str__` и историю операций `history()`.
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

Журнал пишется в `data/app.log` в режиме дозаписи (`"a"`, UTF-8). Формат строки:

```text
[2026-12-27 18:49:48] [INFO] Загружен файл: data/input.json (307 символов)
[2026-12-27 18:53:52] [ERROR] Файл не найден: data/no_such.json
```

## Тесты

```bash
python -m unittest discover tests -v
```

Ожидаемый результат: `Ran 16 tests ... OK`.

## Примеры запуска

Готовый набор команд лежит в `examples/demo_usage.sh`.

## Git и история коммитов

Проект ведётся в ветке `main` по Conventional Commits:

- `initial: create project structure`
- `feat: refactor LR8 code into modular package`
- `feat: add CLI interface with argparse`
- `feat: implement file I/O with pathlib and error handling`
- `test: add unit tests for factories and pipeline`
- `docs: add README with usage examples`

## Лицензия

MIT — см. файл [LICENSE](LICENSE).