# Отчёт о покрытии кода тестами

## Команды запуска

    python -m coverage run -m pytest tests/ -v
    python -m coverage report -m

## Результат coverage report

```text
Name                                   Stmts   Miss  Cover   Missing
--------------------------------------------------------------------
examples\bug_fixed.py                    103     40    61%   49-54, 58-63, 67-79, 100-108, 115, 135, 138, 150-155
main.py                                  138     13    91%   64-69, 107-109, 180-183, 193
src\tasktracker\__init__.py                5      0   100%
src\tasktracker\analyzers\__init__.py      2      0   100%
src\tasktracker\analyzers\analyzer.py     16      0   100%
src\tasktracker\decorators\__init__.py     2      0   100%
src\tasktracker\decorators\tools.py       33      0   100%
src\tasktracker\factories\__init__.py      2      0   100%
src\tasktracker\factories\transformers.py 32      0   100%
src\tasktracker\logger.py                 20      0   100%
src\tasktracker\pipeline\__init__.py       2      0   100%
src\tasktracker\pipeline\processor.py     20      0   100%
tests\__init__.py                          0      0   100%
tests\conftest.py                         10      0   100%
tests\test_analyzer.py                    22      0   100%
tests\test_bug_fixes.py                   36      1    97%   56
tests\test_decorators.py                  59      3    95%   66, 71, 76
tests\test_edge_cases.py                  35      0   100%
tests\test_factories.py                   35      0   100%
tests\test_logger.py                      40      0   100%
tests\test_main.py                       136      0   100%
tests\test_pipeline.py                    14      0   100%
--------------------------------------------------------------------
TOTAL                                    762     57    93%