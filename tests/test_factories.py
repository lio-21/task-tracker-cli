"""Тесты для фабрик-фильтров (pytest)."""

import pytest

from tasktracker.factories import (
    create_priority_filter,
    create_status_filter,
    create_deadline_filter,
    create_pipeline,
)

def test_priority_filter_leaves_high_priority_tasks(sample_tasks):
    result = create_priority_filter(5)(sample_tasks)
    assert len(result) == 4
    assert all(t["priority"] >= 5 for t in result)

@pytest.mark.parametrize(
    "threshold, expected_count",
    [
        (1, 5),
        (5, 4),
        (7, 2),
        (10, 0),
    ],
)
def test_priority_filter_parametrized(threshold, expected_count, sample_tasks):
    result = create_priority_filter(threshold)(sample_tasks)
    assert len(result) == expected_count

def test_status_filter_leaves_tasks_with_matching_status(sample_tasks):
    result = create_status_filter("open")(sample_tasks)
    assert len(result) == 4
    assert all(t["status"] == "open" for t in result)

def test_deadline_filter_leaves_soon_tasks(sample_tasks):
    result = create_deadline_filter(3)(sample_tasks)
    assert len(result) == 3
    assert all(t["days_left"] <= 3 for t in result)

def test_filters_return_empty_list_for_empty_input():
    assert create_priority_filter(5)([]) == []
    assert create_status_filter("open")([]) == []
    assert create_deadline_filter(3)([]) == []

def test_priority_filter_includes_boundary_value():
    tasks = [{"name": "Граница", "priority": 5, "status": "open", "days_left": 1}]
    result = create_priority_filter(5)(tasks)
    assert len(result) == 1

def test_filters_are_independent(sample_tasks):
    open_tasks = create_status_filter("open")(sample_tasks)
    done_tasks = create_status_filter("done")(sample_tasks)
    assert len(open_tasks) == 4
    assert len(done_tasks) == 1

def test_pipeline_applies_filters_in_order(sample_tasks):
    pipe = create_pipeline([
        create_priority_filter(5),
        create_status_filter("open"),
    ])
    result = pipe(sample_tasks)
    assert len(result) == 4