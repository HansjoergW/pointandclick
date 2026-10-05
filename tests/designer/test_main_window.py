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


def test_main_window_save_action(qapp: object, tmp_path: object, monkeypatch: object) -> None:
    """Verify action_save_scene triggers saving."""
    from pathlib import Path

    ctx = DocumentContext()
    save_file = Path(str(tmp_path)) / "saved_scene.yaml"
    ctx._file_path = save_file
    window = MainWindow(context=ctx)

    window.action_save_scene()
    assert save_file.exists()


def test_pacdesigner_main_cli(monkeypatch: object, tmp_path: object) -> None:
    """Verify pacdesigner main() parses arguments and constructs window."""
    import sys
    from pathlib import Path

    from PySide6.QtWidgets import QApplication

    from pacdesigner import main as designer_main
    from pacdesigner.state.scene_io import SceneIO

    scene_path = Path(str(tmp_path)) / "scene.yaml"
    SceneIO.save_scene(scene=SceneIO.create_empty_scene(scene_id="cli_scene"), target_path=scene_path)

    monkeypatch.setattr(sys, "argv", ["pac-designer", "--scene", str(scene_path)])
    monkeypatch.setattr(
        designer_main, "MainWindow", lambda *, context: type("MockWindow", (), {"show": lambda self: None})()
    )
    monkeypatch.setattr(sys, "exit", lambda code=0: None)

    app = QApplication.instance()
    if isinstance(app, QApplication):
        monkeypatch.setattr(app, "exec", lambda: 0)

    designer_main.main()
