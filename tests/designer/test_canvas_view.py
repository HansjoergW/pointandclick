"""Unit tests for SceneCanvasView and SceneGraphicsScene."""

from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QWheelEvent

from pacdesigner.canvas.scene_canvas_view import SceneCanvasView
from pacdesigner.canvas.scene_graphics_scene import SceneGraphicsScene
from pacdesigner.state.document_context import DocumentContext


def test_scene_canvas_view_navigation(qapp: object) -> None:
    """Verify zoom and scene construction in SceneCanvasView."""
    ctx = DocumentContext()
    scene = SceneGraphicsScene(context=ctx)
    view = SceneCanvasView(scene=scene)

    assert view.current_zoom == 1.0

    # Simulate wheel zoom in
    wheel_event = QWheelEvent(
        QPoint(100, 100),
        QPoint(100, 100),
        QPoint(0, 0),
        QPoint(0, 120),
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
        Qt.ScrollPhase.NoScrollPhase,
        False,
    )
    view.wheelEvent(wheel_event)
    assert view.current_zoom > 1.0
