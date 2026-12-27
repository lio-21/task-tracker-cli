"""Тесты для настройки логирования (logger.py)."""

import logging

from tasktracker.logger import setup_logging

def _clear_tasktracker_handlers():
    """Закрывает и очищает обработчики логгера tasktracker."""
    logger = logging.getLogger("tasktracker")
    for handler in list(logger.handlers):
        handler.close()
    logger.handlers.clear()

def test_setup_logging_creates_file_and_writes_debug(tmp_path):
    log_file = tmp_path / "app.log"
    try:
        logger = setup_logging(log_file, verbose=False)

        assert log_file.exists()
        assert logger.level == logging.DEBUG
        assert len(logger.handlers) == 2

        file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
        assert len(file_handlers) == 1
        assert file_handlers[0].level == logging.DEBUG

        logger.debug("отладочное сообщение")
        logger.info("информационное сообщение")

        content = log_file.read_text(encoding="utf-8")
        assert "[DEBUG] отладочное сообщение" in content
        assert "[INFO] информационное сообщение" in content
    finally:
        _clear_tasktracker_handlers()

def test_verbose_switches_console_level(tmp_path):
    try:
        logger_info = setup_logging(tmp_path / "info.log", verbose=False)
        console_info = [
            h for h in logger_info.handlers
            if isinstance(h, logging.StreamHandler) and not isinstance(h, logging.FileHandler)
        ]
        assert len(console_info) == 1
        assert console_info[0].level == logging.INFO

        logger_debug = setup_logging(tmp_path / "debug.log", verbose=True)
        console_debug = [
            h for h in logger_debug.handlers
            if isinstance(h, logging.StreamHandler) and not isinstance(h, logging.FileHandler)
        ]
        assert len(console_debug) == 1
        assert console_debug[0].level == logging.DEBUG
    finally:
        _clear_tasktracker_handlers()

def test_setup_logging_does_not_duplicate_handlers(tmp_path):
    try:
        setup_logging(tmp_path / "first.log", verbose=False)
        logger = setup_logging(tmp_path / "second.log", verbose=True)
        assert len(logger.handlers) == 2
    finally:
        _clear_tasktracker_handlers()