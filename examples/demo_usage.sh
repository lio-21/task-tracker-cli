#!/usr/bin/env bash
# Примеры запуска CLI-утилиты task-tracker-cli (ЛР №10, вариант 8 / Closure_2).
# Запускать из корня проекта: bash examples/demo_usage.sh
# В Windows те же команды работают в PowerShell (без префикса bash).

# 1. Справка по аргументам
python main.py --help

# 2. Режим process: фильтр по приоритету >= 3 и статусу open, подробный вывод
python main.py -i data/input.json -o data/output.json --mode process --min-priority 3 --status open -v

# 3. Режим analyze: применить фильтр и показать историю операций
python main.py -i data/input.json --mode analyze --status open

# 4. Режим stats: сводная статистика по задачам со сроком не больше 2 дней
python main.py -i data/input.json --mode stats --days-left 2

# 5. Примеры ошибок и кодов выхода:
#    - нет файла -> код 1
python main.py -i data/no_such.json
#    - путь указывает на папку -> код 1
python main.py -i data
#    - ошибка записи -> код 2
python main.py -i data/input.json -o data