"""Root pytest configuration and shared test fixtures.

This module provides canonical test fixtures for headless Arcade rendering and
Arcade GUI (arcade.gui.UIManager) testing without opening visible desktop windows.
"""

from collections.abc import Generator

import arcade
import arcade.gui
import pytest

pytest_plugins = [
    "tests.functional.support.fixtures.designer_fixtures",
    "tests.functional.e2e.pacdesigner.support.sandbox_fixture",
]


@pytest.fixture(scope="session")
def headless_arcade_window() -> Generator[arcade.Window, None, None]:
    """Provide a shared, invisible Arcade window for tests requiring an active OpenGL context.

    Yields:
        An invisible arcade.Window instance suitable for GUI and texture operations.
    """
    window = arcade.Window(
        width=800,
        height=600,
        title="Headless Test Window",
        visible=False,
    )
    try:
        yield window
    finally:
        window.close()


@pytest.fixture
def gui_manager(headless_arcade_window: arcade.Window) -> Generator[arcade.gui.UIManager, None, None]:
    """Provide an enabled UIManager attached to the headless Arcade window.

    Ensures that the manager is cleanly cleared and disabled after each test run.

    Args:
        headless_arcade_window: Shared headless arcade.Window session fixture.

    Yields:
        An enabled arcade.gui.UIManager instance.
    """
    manager = arcade.gui.UIManager(window=headless_arcade_window)
    manager.enable()
    try:
        yield manager
    finally:
        manager.clear()
        manager.disable()
