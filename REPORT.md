# Отчёт об отладке и профилировании

## Отладка скрипта обработки задач

Поиск ошибок выполнялся в отладчике PyCharm: точки останова (breakpoints), пошаговое выполнение (Step Over / Step Into) и просмотр значений в панели Variables. `print()` для поиска багов не использовался.

| № | Где (функция) | Как проявлялся | Как нашёл (отладчик) | Как исправил |
|---|---|---|---|---|
| 1 | `create_priority_filter` | При `min_priority=5` отбирались задачи с приоритетом ниже 5 | Breakpoint на `return` в comprehension, Step Into: `t['priority'] <= 5` для 3 давало True | Заменил `<=` на `>=` |
| 2 | `create_status_filter` | Статус `"open "` с пробелом не проходил фильтр `"open"` | Breakpoint в `status_filter`, Watch `t.get('status','') == status`: для `"open "` было False | Добавил `.strip()` при сравнении |
| 3 | `create_deadline_filter` | `KeyError: 'days_left'` на задаче без дедлайна | Breakpoint на `return`; Step Over и Variables показали отсутствие ключа `days_left` | Заменил на `t.get('days_left', float('inf'))` |
| 4 | `create_pipeline` | Фильтры применялись в обратном порядке | Breakpoint в `pipeline`; Step Into показал, что первым вызывается последний фильтр из-за `reversed` | Убрал `reversed` |
| 5 | `TaskBoard.__init__` | После `TASKS.append(...)` размер доски увеличивался | Breakpoint в `__init__`, проверка `id(self._tasks) == id(tasks)` показала один и тот же список | Сделал копию `list(tasks)` |
| 6 | `TaskBoard.__call__` | `history()` всегда возвращал `[]` | Breakpoint в `__call__`, Step Over: не было вызова `self._history.append(name)` | Добавил `self._history.append(name)` |
| 7 | `TaskPipeline.process` | Возвращался результат после первого фильтра | Breakpoint на `return current`, Step Over: выход на первой итерации цикла | Вынес `return current` за цикл `for` |

Исправленная версия: `examples/bug_fixed.py`.  
Тесты: `tests/test_bug_fixes.py`.

## Профилирование

Профилирование выполнялось на исправленном коде (`examples/bug_fixed.py`) и основном пакете проекта с помощью скрипта `examples/profile_demo.py` (модули `cProfile`, `pstats`, `timeit`). Для замеров сгенерировано 200 тестовых задач.

### 1. Топ-5 функций по cumulative time (cProfile)

Прогон: 10 вызовов `run_pipeline` (3384 вызова функций, 0.002 с):

1. `run_pipeline` (`examples/profile_demo.py:35`) — cumtime `0.002`, tottime `0.000`
2. `TaskPipeline.process` (`src/tasktracker/pipeline/processor.py:14`) — cumtime `0.002`, tottime `0.001`
3. `priority_func` (`src/tasktracker/factories/transformers.py:7`) — cumtime `0.001`
4. `list.append` (встроенный метод, 2940 вызовов) — cumtime `0.001`
5. `status_func` / `deadline_func` (`src/tasktracker/factories/transformers.py:17,27`) — cumtime `0.000`

Также в профиле видны накладные расходы на `logging.debug` / `isEnabledFor` / `_is_disabled` (по 80 вызовов, суммарно `0.000` с): при отключённом DEBUG-уровне логирование почти не влияет на скорость, но само создание f-строк в `logger.debug(f"...")` происходит до проверки уровня.

### 2. Замеры `timeit`

- 1000 вызовов `create_priority_filter(3)(tasks)` — `0.0190` с
- 200 вызовов `TaskPipeline.process(tasks)` — `0.0314` с

### 3. Сравнение режимов работы (100 прогонов, 200 задач)

| Режим | Время 100 запусков, с |
|---|---:|
| `process` | 0.0040 |
| `analyze` | 0.0052 |
| `stats` | 0.0092 |

**Вывод:** быстрее всего работает `process` (только фильтрация через `create_pipeline`). `analyze` немного медленнее из-за дополнительного вызова фильтров через `TaskBoard.__call__`, записи истории и формирования строкового представления. `stats` самый медленный, так как после фильтрации выполняет несколько дополнительных проходов по списку (генераторы `sum` для подсчёта открытых/выполненных задач и среднего приоритета).

### 4. Рекомендации по оптимизации

1. В `processor.py` заменить f-строки в `logger.debug(...)` на отложенное форматирование через аргументы (`logger.debug("Шаг %s: осталось %d", name, len(current))`) или проверку `logger.isEnabledFor(logging.DEBUG)`, чтобы не тратить время на создание строк, когда DEBUG выключен.
2. В режиме `stats` считать все показатели (total, open, done, средний приоритет, минимальный срок) за один проход по списку, а не несколькими отдельными генераторами.
3. Предварительно нормализовать поля задач (например, `status.strip()`, `days_left` по умолчанию) один раз при загрузке, чтобы не делать это повторно в фильтрах.