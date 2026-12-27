"""Тесты для декораторов (pytest)."""

import logging

import pytest

from tasktracker.decorators import log_calls, count_calls, retry

def test_log_calls_logs_and_returns_result(caplog):
    @log_calls
    def add(a, b):
        return a + b

    with caplog.at_level(logging.DEBUG, logger="tasktracker.decorators.tools"):
        result = add(2, 3)

    assert result == 5
    assert "add" in caplog.text
    assert "5" in caplog.text

def test_count_calls_increments_and_is_independent():
    @count_calls
    def first():
        return 1

    @count_calls
    def second():
        return 2

    first()
    first()
    second()

    assert first.call_count == 2
    assert second.call_count == 1

def test_retry_succeeds_after_failures():
    calls = {"n": 0}

    @retry(times=3)
    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise ValueError("временная ошибка")
        return "ok"

    assert flaky() == "ok"
    assert calls["n"] == 3

def test_retry_raises_after_all_attempts_fail():
    calls = {"n": 0}

    @retry(times=3)
    def broken():
        calls["n"] += 1
        raise ValueError("постоянная ошибка")

    with pytest.raises(ValueError):
        broken()
    assert calls["n"] == 3

def test_decorators_preserve_function_metadata():
    @log_calls
    def logged():
        """Docstring logged."""
        return 1

    @count_calls
    def counted():
        """Docstring counted."""
        return 2

    times=2
    def retried():
        """Docstring retried."""
        return 3

    assert logged.__name__ == "logged"
    assert logged.__doc__ == "Docstring logged."
    assert counted.__name__ == "counted"
    assert counted.__doc__ == "Docstring counted."
    assert retried.__name__ == "retried"
    assert retried.__doc__ == "Docstring retried."