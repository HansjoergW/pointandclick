"""Pytest fixtures and configuration for pacdesigner End-to-End (E2E) tests."""

import faulthandler
import os
import threading
from collections.abc import Generator
from pathlib import Path

import pytest
from PySide6.QtWidgets import QApplication
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacdesigner.app.main_window import MainWindow
from pacdesigner.state.document_context import DocumentContext


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register CLI options for pacdesigner E2E testing."""
    group = parser.getgroup("pacdesigner-e2e")
    group.addoption(
        "--designer-headed",
        action="store_true",
        default=False,
        help="Run pacdesigner E2E tests with a visible desktop window instead of offscreen mode.",
    )
    group.addoption(
        "--slowmo",
        action="store",
        type=int,
        default=0,
        help="Pacing delay in milliseconds between E2E user actions (useful with --designer-headed).",
    )


def pytest_configure(config: pytest.Config) -> None:
    """Configure pytest environment.

    When --slowmo is active (> 0), automatically disable pytest stdout capture (-s / --capture=no)
    so step progress prints directly to the console in real time without requiring manual -s flag.
    """
    raw_slowmo = config.getoption("--slowmo", default=0)
    slowmo_ms = int(raw_slowmo) if raw_slowmo is not None else 0
    if slowmo_ms > 0:
        # Disable capture so prints appear live during the test run
        config.option.capture = "no"


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_protocol(item: pytest.Item, nextitem: pytest.Item | None) -> Generator[None, None, None]:
    """Enforce a hard 20s per-test timeout (covering setup, call, and teardown) on all E2E tests."""
    del nextitem

    def _on_timeout() -> None:
        log_path = Path("build") / "e2e_timeout_last.log"
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("w", encoding="utf-8", newline="\n") as f:
            f.write(f"[E2E TIMEOUT] Test '{item.nodeid}' exceeded 20s!\n")
            faulthandler.dump_traceback(file=f, all_threads=True)
        os.write(1, f"\n[E2E TIMEOUT] Test '{item.nodeid}' exceeded 20s! See {log_path}\n".encode())
        os._exit(1)

    timer = threading.Timer(20.0, _on_timeout)
    timer.daemon = True
    timer.start()
    try:
        yield
    finally:
        timer.cancel()


@pytest.fixture(scope="session")
def qapp(request: pytest.FixtureRequest) -> QApplication:
    """Initialize or reuse QApplication for E2E tests.

    Enforces offscreen platform by default unless --designer-headed is explicitly supplied.
    """
    is_headed = request.config.getoption("--designer-headed", default=False)
    if not is_headed:
        os.environ["QT_QPA_PLATFORM"] = "offscreen"

    app = QApplication.instance()
    if isinstance(app, QApplication):
        return app
    return QApplication([])


@pytest.fixture
def designer_app(
    qapp: QApplication,
    designer_sandbox: Path,
    request: pytest.FixtureRequest,
) -> Generator[MainWindow, None, None]:
    """Launch a MainWindow instance connected to the synthetic sandbox project."""
    is_headed = request.config.getoption("--designer-headed", default=False)

    context = DocumentContext()
    window = MainWindow(context=context)

    # Set project root and load scene
    scene_file = designer_sandbox / "assets" / "data" / "scenes" / "room_test.yaml"
    context.set_project_root(project_root=str(designer_sandbox))
    context.load_scene(path=str(scene_file))

    if is_headed:
        window.show()
        window.raise_()
        window.activateWindow()

    # Fit canvas to scene content and flush Qt event queue so graphics items are visible
    window._canvas_view.zoom_to_fit()
    QApplication.processEvents()

    yield window

    window.close()


@pytest.fixture
def designer_driver(
    designer_app: MainWindow,
    qtbot: object,
    capsys: pytest.CaptureFixture[str],
    request: pytest.FixtureRequest,
) -> DesignerAppDriver:
    """Create a DesignerAppDriver wrapping MainWindow, qtbot, and capsys."""
    raw_slowmo = request.config.getoption("--slowmo", default=0)
    slowmo_ms = int(raw_slowmo) if raw_slowmo is not None else 0
    from pytestqt.qtbot import QtBot

    assert isinstance(qtbot, QtBot)
    return DesignerAppDriver(
        window=designer_app,
        qtbot=qtbot,
        slowmo_ms=slowmo_ms,
        capsys=capsys,
    )


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo) -> Generator[None, None, None]:
    """Capture offscreen PNG screenshot of MainWindow upon E2E test failure."""
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed and "designer_app" in item.funcargs:
        window = item.funcargs["designer_app"]
        if isinstance(window, MainWindow):
            failure_dir = Path("build") / "e2e_failures"
            failure_dir.mkdir(parents=True, exist_ok=True)
            screenshot_path = failure_dir / f"{item.name}.png"
            window.grab().save(str(screenshot_path))
