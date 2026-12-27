"""Дымовые тесты для класса TaskPipeline."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from tasktracker.pipeline import TaskPipeline
from tasktracker.factories import create_priority_filter, create_status_filter

TASKS = [
    {"name": "A", "priority": 5, "status": "open", "days_left": 1},
    {"name": "B", "priority": 1, "status": "done", "days_left": 0},
    {"name": "C", "priority": 3, "status": "open", "days_left": 2},
    {"name": "D", "priority": 10, "status": "open", "days_left": 10},
]

class TestTaskPipeline(unittest.TestCase):
    def test_len(self):
        p = TaskPipeline([create_priority_filter(3), create_status_filter("open")])
        self.assertEqual(len(p), 2)

    def test_iter(self):
        p = TaskPipeline([create_priority_filter(3)])
        self.assertEqual(len(list(p)), 1)

    def test_process(self):
        p = TaskPipeline([create_priority_filter(3), create_status_filter("open")])
        result = p.process(TASKS)
        self.assertEqual([t["name"] for t in result], ["A", "C", "D"])

if __name__ == "__main__":
    unittest.main()