"""Дымовые тесты для фабрик-фильтров."""

import sys
import unittest
from pathlib import Path

# Добавляем src в путь импорта, чтобы найти пакет tasktracker
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from tasktracker.factories import (
    create_priority_filter,
    create_status_filter,
    create_deadline_filter,
    create_pipeline,
)

TASKS = [
    {"name": "A", "priority": 5, "status": "open", "days_left": 1},
    {"name": "B", "priority": 1, "status": "done", "days_left": 0},
    {"name": "C", "priority": 3, "status": "open", "days_left": 2},
    {"name": "D", "priority": 10, "status": "open", "days_left": 10},
]

class TestPriorityFilter(unittest.TestCase):
    def test_keeps_high_priority(self):
        f = create_priority_filter(3)
        self.assertEqual([t["name"] for t in f(TASKS)], ["A", "C", "D"])

    def test_empty_input(self):
        self.assertEqual(create_priority_filter(3)([]), [])

class TestStatusFilter(unittest.TestCase):
    def test_keeps_open(self):
        f = create_status_filter("open")
        self.assertEqual([t["name"] for t in f(TASKS)], ["A", "C", "D"])

    def test_unknown_status_returns_empty(self):
        self.assertEqual(create_status_filter("nope")(TASKS), [])

class TestDeadlineFilter(unittest.TestCase):
    def test_keeps_soon(self):
        f = create_deadline_filter(2)
        self.assertEqual([t["name"] for t in f(TASKS)], ["A", "B", "C"])

class TestPipeline(unittest.TestCase):
    def test_chain_two_filters(self):
        pipe = create_pipeline([create_priority_filter(3), create_status_filter("open")])
        self.assertEqual([t["name"] for t in pipe(TASKS)], ["A", "C", "D"])

if __name__ == "__main__":
    unittest.main()