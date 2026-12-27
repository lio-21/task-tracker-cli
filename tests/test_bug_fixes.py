"""Тесты, проверяющие исправление 7 багов скрипта."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "examples"))

from bug_fixed import (
    TASKS,
    create_priority_filter,
    create_status_filter,
    create_deadline_filter,
    create_pipeline,
    TaskBoard,
    TaskPipeline,
)

class TestBugFixes(unittest.TestCase):
    def test_bug1_priority_ge(self):
        res = create_priority_filter(5)(TASKS)
        self.assertTrue(all(t["priority"] >= 5 for t in res))

    def test_bug2_status_strip(self):
        res = create_status_filter("open")(TASKS)
        self.assertEqual(len(res), 5)

    def test_bug3_missing_days_left(self):
        res = create_deadline_filter(3)(TASKS)
        self.assertEqual(len(res), 3)

    def test_bug4_pipeline_order(self):
        pipe = create_pipeline([create_priority_filter(5), create_status_filter("open")])
        res = pipe(TASKS)
        self.assertEqual(len(res), 4)

    def test_bug5_board_copies_list(self):
        tasks_copy = list(TASKS)
        board = TaskBoard(tasks_copy)
        tasks_copy.append({"title": "ВНЕШНЯЯ", "priority": 1, "status": "open", "days_left": 9})
        self.assertEqual(len(board), len(TASKS))

    def test_bug6_history_not_empty(self):
        board = TaskBoard(TASKS)
        board(create_priority_filter(5))
        self.assertTrue(len(board.history()) > 0)

    def test_bug7_pipeline_returns_after_all_filters(self):
        tp = TaskPipeline([create_priority_filter(5), create_status_filter("open")])
        res = tp.process(TASKS)
        self.assertIsInstance(res, list)
        self.assertEqual(len(res), 4)

if __name__ == "__main__":
    unittest.main()