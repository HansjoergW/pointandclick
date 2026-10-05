"""Unit tests for MainWindow and application shell wiring."""

from pacdesigner.app.main_window import MainWindow
from pacdesigner.state.document_context import DocumentContext


def test_main_window_initialization(qapp: object) -> None:
    """Verify MainWindow initializes panels and actions cleanly."""
    ctx = DocumentContext()
    window = MainWindow(context=ctx)

    assert window.windowTitle().startswith("pacdesigner")
    assert window._tree_view is not None
    assert window._canvas_view is not None
    assert window._inspector_panel is not None


def test_main_window_title_dirty_update(qapp: object) -> None:
    """Verify dirty state updates window title."""
    ctx = DocumentContext()
    window = MainWindow(context=ctx)

    assert "*" not in window.windowTitle()

    ctx.update_walkbox_vertices(vertices=[(0, 0), (10, 0), (10, 10), (0, 10)])
    assert "*" in window.windowTitle()
