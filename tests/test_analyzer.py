"""Дымовые тесты для класса TaskBoard."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from tasktracker.analyzers import TaskBoard
from tasktracker.factories import create_status_filter

TASKS = [
    {"name": "A", "priority": 5, "status": "open", "days_left": 1},
    {"name": "B", "priority": 1, "status": "done", "days_left": 0},
    {"name": "C", "priority": 3, "status": "open", "days_left": 2},
    {"name": "D", "priority": 10, "status": "open", "days_left": 10},
]

class TestTaskBoard(unittest.TestCase):
    def test_len(self):
        board = TaskBoard(list(TASKS))
        self.assertEqual(len(board), 4)

    def test_str_contains_count(self):
        board = TaskBoard(list(TASKS))
        self.assertIn("всего задач", str(board))

    def test_history(self):
        board = TaskBoard(list(TASKS))
        board(create_status_filter("open"))
        self.assertEqual(board.history(), ["status_func"])

if __name__ == "__main__":
    unittest.main()