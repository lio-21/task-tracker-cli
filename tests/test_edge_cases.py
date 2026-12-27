"""Граничные случаи и обработка исключений (pytest)."""

import logging

import pytest

import main
from tasktracker.factories import (
    create_priority_filter,
    create_status_filter,
    create_deadline_filter,
    create_pipeline,
)
from tasktracker.pipeline import TaskPipeline

def test_empty_input_returns_empty_list():
    assert create_priority_filter(5)([]) == []
    assert create_status_filter("open")([]) == []
    assert create_deadline_filter(3)([]) == []
    assert create_pipeline([create_priority_filter(5)])([]) == []

def test_missing_optional_keys_do_not_raise_key_error():
    tasks = [{"name": "Без дополнительных полей"}]
    assert len(create_priority_filter(0)(tasks)) == 1
    assert len(create_status_filter("open")(tasks)) == 0
    assert len(create_deadline_filter(3)(tasks)) == 0

def test_single_element_passes_filter():
    tasks = [{"name": "Одна задача", "priority": 5, "status": "open", "days_left": 1}]
    assert create_priority_filter(5)(tasks) == tasks

def test_pipeline_raises_key_error_when_name_missing():
    tasks = [{"priority": 5, "status": "open", "days_left": 1}]
    pipeline = TaskPipeline([create_priority_filter(1)])
    with pytest.raises(KeyError):
        pipeline.process(tasks)

def test_load_data_missing_file_returns_code_1(tmp_path):
    logger = logging.getLogger("test")
    data, code = main.load_data(tmp_path / "missing.json", logger)
    assert data is None
    assert code == 1

def test_load_data_invalid_json_returns_code_3(tmp_path):
    logger = logging.getLogger("test")
    bad_file = tmp_path / "broken.json"
    bad_file.write_text("{ bad json", encoding="utf-8")
    data, code = main.load_data(bad_file, logger)
    assert data is None
    assert code == 3