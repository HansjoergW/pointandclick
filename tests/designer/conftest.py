"""Shared fixtures for pacdesigner tests."""

import os
import sys

import pytest
from PySide6.QtWidgets import QApplication


@pytest.fixture(scope="session")
def qapp() -> QApplication:
    """Create or retrieve the QApplication instance for headless Qt testing."""
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    app = QApplication.instance()
    if isinstance(app, QApplication):
        return app
    return QApplication(sys.argv[:1])


@pytest.fixture
def sample_scene_dict() -> dict:
    """Return a minimal valid scene dictionary for testing."""
    return {
        "id": "room_test",
        "background": "assets/test_bg.png",
        "walkbox": [
            [10, 10],
            [100, 10],
            [100, 100],
            [10, 100],
        ],
        "hotspots": [
            {
                "id": "door_1",
                "name": "Heavy Door",
                "walk_to": [50, 15],
                "cursor": "door",
                "target_scene": "room_hallway",
                "polygon": [
                    [40, 20],
                    [60, 20],
                    [60, 80],
                    [40, 80],
                ],
                "actions": {
                    "look": "A sturdy wooden door.",
                    "use": "It is locked tight.",
                },
            }
        ],
    }
