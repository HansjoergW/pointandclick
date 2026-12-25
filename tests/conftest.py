"""Root pytest configuration and shared test fixtures.

This module provides canonical test fixtures for headless Arcade rendering and
Arcade GUI (arcade.gui.UIManager) testing without opening visible desktop windows.
"""

import faulthandler
import os
import threading
from collections.abc import Generator
from pathlib import Path

import arcade
import arcade.gui
import pytest

_DEFAULT_TEST_TIMEOUT_SECONDS = 20.0
_SLOWMO_TEST_TIMEOUT_SECONDS = 120.0
_DEFAULT_TIMEOUT_LOG_PATH = Path("build") / "test_timeout_last.log"

pytest_plugins = [
    "tests.functional.support.fixtures.designer_fixtures",
    "tests.functional.e2e.pacdesigner.support.sandbox_fixture",
]


def _resolve_test_timeout_seconds(*, config: pytest.Config) -> float:
    """Resolve the per-test watchdog timeout duration from pytest configuration.

    Returns 120.0s when ``--slowmo`` is registered and positive (visual E2E pacing),
    otherwise defaults safely to 20.0s even when ``--slowmo`` is not registered.

    Args:
        config: Active pytest configuration object.

    Returns:
        Timeout duration in seconds.
    """
    try:
        raw_slowmo = config.getoption("--slowmo", default=0)
    except ValueError:
        raw_slowmo = 0
    slowmo_ms = int(raw_slowmo) if raw_slowmo is not None else 0
    if slowmo_ms > 0:
        return _SLOWMO_TEST_TIMEOUT_SECONDS
    return _DEFAULT_TEST_TIMEOUT_SECONDS


def _handle_test_timeout(
    *,
    nodeid: str,
    timeout_s: float,
    log_path: Path = _DEFAULT_TIMEOUT_LOG_PATH,
) -> None:
    """Dump all thread tracebacks to disk, print a diagnostic line, and force-exit on hang.

    Args:
        nodeid: Pytest node identifier of the hung test.
        timeout_s: Elapsed timeout threshold in seconds.
        log_path: Destination file path for the thread traceback dump.
    """
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("w", encoding="utf-8", newline="\n") as log_file:
        log_file.write(f"[TEST TIMEOUT] Test '{nodeid}' exceeded {timeout_s:.0f}s!\n")
        faulthandler.dump_traceback(file=log_file, all_threads=True)
    os.write(1, f"\n[TEST TIMEOUT] Test '{nodeid}' exceeded {timeout_s:.0f}s! See {log_path}\n".encode())
    os._exit(1)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_protocol(item: pytest.Item, nextitem: pytest.Item | None) -> Generator[None, None, None]:
    """Enforce a hard per-test timeout (covering setup, call, and teardown) across all tests."""
    del nextitem

    timeout_s = _resolve_test_timeout_seconds(config=item.config)
    timer = threading.Timer(
        timeout_s,
        _handle_test_timeout,
        kwargs={"nodeid": item.nodeid, "timeout_s": timeout_s},
    )
    timer.daemon = True
    timer.start()
    try:
        yield
    finally:
        timer.cancel()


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
