"""Дымовые тесты для декораторов."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from tasktracker.decorators import log_calls, count_calls, retry

class TestLogCalls(unittest.TestCase):
    def test_returns_result(self):
        @log_calls
        def add(a, b):
            return a + b
        self.assertEqual(add(2, 3), 5)

class TestCountCalls(unittest.TestCase):
    def test_counts(self):
        @count_calls
        def f():
            return 1
        f(); f(); f()
        self.assertEqual(f.call_count, 3)

class TestRetry(unittest.TestCase):
    def test_retries_then_raises(self):
        calls = {"n": 0}

        @retry(times=3)
        def broken():
            calls["n"] += 1
            raise ValueError("boom")

        with self.assertRaises(ValueError):
            broken()
        self.assertEqual(calls["n"], 3)

    def test_succeeds_on_second_try(self):
        calls = {"n": 0}

        @retry(times=3)
        def flaky():
            calls["n"] += 1
            if calls["n"] < 2:
                raise ValueError("boom")
            return "ok"

        self.assertEqual(flaky(), "ok")

if __name__ == "__main__":
    unittest.main()