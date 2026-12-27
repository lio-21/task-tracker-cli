"""Общие настройки и фикстуры для pytest."""

import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src"))
sys.path.insert(0, str(PROJECT_ROOT / "examples"))

@pytest.fixture
def sample_tasks() -> list[dict]:
    """Набор тестовых задач для тестов фабрик, анализатора и конвейера."""
    return [
        {"name": "Написать отчёт", "priority": 5, "status": "open", "days_left": 3},
        {"name": "Исправить баг", "priority": 7, "status": "open", "days_left": 1},
        {"name": "Обновить документацию", "priority": 3, "status": "done", "days_left": 5},
        {"name": "Провести код-ревью", "priority": 5, "status": "open", "days_left": 3},
        {"name": "Подготовить релиз", "priority": 9, "status": "open", "days_left": 7},
    ]