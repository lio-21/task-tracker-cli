"""tasktracker - пакет для обработки списка задач (Task Tracker)."""
__version__ = "1.0.0"

from .analyzers import TaskBoard
from .pipeline import TaskPipeline
from .logger import setup_logging

__all__ = ["TaskBoard", "TaskPipeline", "__version__", "setup_logging"]