"""Тесты для функций main.py и режимов CLI."""

import argparse
import json
import logging
import sys

import main

def _logger():
    """Возвращает отдельный логгер для тестов."""
    return logging.getLogger("test_main")

def _args(**kwargs):
    """Создаёт Namespace с параметрами CLI по умолчанию."""
    defaults = {"min_priority": None, "status": None, "days_left": None, "verbose": False}
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)

def test_load_data_valid_json(tmp_path, sample_tasks):
    path = tmp_path / "tasks.json"
    path.write_text(json.dumps(sample_tasks, ensure_ascii=False), encoding="utf-8")
    data, code = main.load_data(path, _logger())
    assert code == 0
    assert data == sample_tasks

def test_load_data_empty_file_returns_empty_list(tmp_path, caplog):
    path = tmp_path / "empty.json"
    path.write_text("   ", encoding="utf-8")
    with caplog.at_level(logging.WARNING):
        data, code = main.load_data(path, _logger())
    assert code == 0
    assert data == []
    assert "пустой" in caplog.text.lower()

def test_load_data_directory_returns_code_1(tmp_path):
    data, code = main.load_data(tmp_path, _logger())
    assert data is None
    assert code == 1

def test_load_data_not_a_list_returns_code_3(tmp_path):
    path = tmp_path / "dict.json"
    path.write_text('{"name": "not a list"}', encoding="utf-8")
    data, code = main.load_data(path, _logger())
    assert data is None
    assert code == 3

def test_load_data_list_of_non_dicts_returns_code_3(tmp_path):
    path = tmp_path / "numbers.json"
    path.write_text("[1, 2, 3]", encoding="utf-8")
    data, code = main.load_data(path, _logger())
    assert data is None
    assert code == 3

def test_save_data_creates_parent_directories(tmp_path, sample_tasks):
    out = tmp_path / "nested" / "dir" / "output.json"
    code = main.save_data(out, sample_tasks, _logger())
    assert code == 0
    assert out.exists()
    saved = json.loads(out.read_text(encoding="utf-8"))
    assert saved == sample_tasks

def test_save_data_to_directory_returns_code_2(tmp_path, sample_tasks):
    code = main.save_data(tmp_path, sample_tasks, _logger())
    assert code == 2

def test_save_data_when_parent_is_file_returns_code_2(tmp_path, sample_tasks):
    file_path = tmp_path / "file.txt"
    file_path.write_text("x", encoding="utf-8")
    out = file_path / "output.json"
    code = main.save_data(out, sample_tasks, _logger())
    assert code == 2

def test_build_filters_without_args_returns_empty_list():
    assert main.build_filters(_args()) == []

def test_build_filters_creates_three_filters(sample_tasks):
    filters = main.build_filters(_args(min_priority=5, status="open", days_left=3))
    assert len(filters) == 3
    result = sample_tasks
    for f in filters:
        result = f(result)
    assert len(result) == 3

def test_mode_process_without_filters_returns_original(sample_tasks, caplog):
    with caplog.at_level(logging.WARNING):
        result = main.mode_process(list(sample_tasks), _args(), _logger())
    assert result == sample_tasks
    assert "Фильтры не заданы" in caplog.text

def test_mode_process_with_filters(sample_tasks):
    result = main.mode_process(list(sample_tasks), _args(min_priority=5, status="open"), _logger())
    assert len(result) == 4

def test_mode_process_verbose_uses_pipeline(sample_tasks):
    result = main.mode_process(
        list(sample_tasks),
        _args(min_priority=5, verbose=True),
        _logger(),
    )
    assert len(result) == 4

def test_mode_analyze_returns_filtered_tasks(sample_tasks, caplog):
    with caplog.at_level(logging.INFO):
        result = main.mode_analyze(list(sample_tasks), _args(status="open"), _logger())
    assert len(result) == 4
    assert "Режим analyze" in caplog.text

def test_mode_stats_returns_summary(sample_tasks, caplog):
    with caplog.at_level(logging.INFO):
        result = main.mode_stats(list(sample_tasks), _args(), _logger())
    assert len(result) == 5
    assert "Всего задач: 5" in caplog.text
    assert "Средний приоритет" in caplog.text

def test_mode_stats_empty_data(caplog):
    with caplog.at_level(logging.INFO):
        result = main.mode_stats([], _args(), _logger())
    assert result == []
    assert "Всего задач: 0" in caplog.text

def test_main_process_success(tmp_path, sample_tasks, monkeypatch):
    inp = tmp_path / "input.json"
    out = tmp_path / "output.json"
    log = tmp_path / "app.log"
    inp.write_text(json.dumps(sample_tasks, ensure_ascii=False), encoding="utf-8")

    monkeypatch.setattr(main, "LOG_FILE", log)
    monkeypatch.setattr(sys, "argv", [
        "main.py", "-i", str(inp), "-o", str(out),
        "--mode", "process", "--min-priority", "5",
    ])

    assert main.main() == 0
    assert out.exists()
    saved = json.loads(out.read_text(encoding="utf-8"))
    assert len(saved) == 4
    assert log.exists()

def test_main_verbose_writes_debug_to_log(tmp_path, sample_tasks, monkeypatch):
    inp = tmp_path / "input.json"
    out = tmp_path / "output.json"
    log = tmp_path / "app.log"
    inp.write_text(json.dumps(sample_tasks, ensure_ascii=False), encoding="utf-8")

    monkeypatch.setattr(main, "LOG_FILE", log)
    monkeypatch.setattr(sys, "argv", [
        "main.py", "-i", str(inp), "-o", str(out),
        "--mode", "process", "--min-priority", "5", "-v",
    ])

    assert main.main() == 0
    assert "[DEBUG]" in log.read_text(encoding="utf-8")

def test_main_missing_input_returns_1(tmp_path, monkeypatch):
    log = tmp_path / "app.log"
    out = tmp_path / "output.json"
    monkeypatch.setattr(main, "LOG_FILE", log)
    monkeypatch.setattr(sys, "argv", [
        "main.py", "-i", str(tmp_path / "missing.json"), "-o", str(out),
    ])
    assert main.main() == 1
    assert not out.exists()

def test_main_invalid_json_returns_3(tmp_path, monkeypatch):
    inp = tmp_path / "broken.json"
    inp.write_text("{ bad json", encoding="utf-8")
    log = tmp_path / "app.log"
    out = tmp_path / "output.json"
    monkeypatch.setattr(main, "LOG_FILE", log)
    monkeypatch.setattr(sys, "argv", ["main.py", "-i", str(inp), "-o", str(out)])
    assert main.main() == 3

def test_main_write_error_returns_2(tmp_path, sample_tasks, monkeypatch):
    inp = tmp_path / "input.json"
    inp.write_text(json.dumps(sample_tasks, ensure_ascii=False), encoding="utf-8")
    log = tmp_path / "app.log"
    monkeypatch.setattr(main, "LOG_FILE", log)
    monkeypatch.setattr(sys, "argv", ["main.py", "-i", str(inp), "-o", str(tmp_path)])
    assert main.main() == 2