"""Тесты для класса-конвейера TaskPipeline (pytest)."""

from tasktracker.pipeline import TaskPipeline
from tasktracker.factories import (
    create_priority_filter,
    create_status_filter,
    create_deadline_filter,
)

def test_task_pipeline_process_applies_filters_in_sequence(sample_tasks):
    pipeline = TaskPipeline([
        create_priority_filter(5),
        create_status_filter("open"),
        create_deadline_filter(3),
    ])
    result = pipeline.process(sample_tasks)
    names = [t["name"] for t in result]
    assert names == ["Написать отчёт", "Исправить баг", "Провести код-ревью"]

def test_task_pipeline_len():
    pipeline = TaskPipeline([create_priority_filter(5), create_status_filter("open")])
    assert len(pipeline) == 2

def test_task_pipeline_iter():
    filters = [create_priority_filter(5), create_status_filter("open")]
    pipeline = TaskPipeline(filters)
    assert list(pipeline) == filters