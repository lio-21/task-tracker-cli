"""Тесты для класса-анализатора TaskBoard (pytest)."""

from tasktracker.analyzers import TaskBoard
from tasktracker.factories import create_status_filter, create_priority_filter

def test_task_board_len(sample_tasks):
    board = TaskBoard(list(sample_tasks))
    assert len(board) == 5

def test_task_board_call_filters_and_updates_history(sample_tasks):
    board = TaskBoard(list(sample_tasks))
    board(create_status_filter("open"))
    assert len(board) == 4
    assert board.history() == ["status_func"]

def test_task_board_str_contains_count_and_preview(sample_tasks):
    board = TaskBoard(list(sample_tasks))
    text = str(board)
    assert "TaskBoard" in text
    assert "всего задач: 5" in text
    assert "Написать отчёт" in text
    assert "object at 0x" not in text

def test_task_board_history_returns_filter_names(sample_tasks):
    board = TaskBoard(list(sample_tasks))
    board(create_priority_filter(5))
    board(create_status_filter("open"))
    assert board.history() == ["priority_func", "status_func"]