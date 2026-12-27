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