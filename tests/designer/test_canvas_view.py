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

    # Simulate wheel zoom out
    wheel_out = QWheelEvent(
        QPoint(100, 100),
        QPoint(100, 100),
        QPoint(0, 0),
        QPoint(0, -120),
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
        Qt.ScrollPhase.NoScrollPhase,
        False,
    )
    view.wheelEvent(wheel_out)
    assert view.current_zoom == 1.0


def test_scene_canvas_view_panning(qapp: object) -> None:
    """Verify middle-drag panning on SceneCanvasView."""
    ctx = DocumentContext()
    scene = SceneGraphicsScene(context=ctx)
    view = SceneCanvasView(scene=scene)

    from PySide6.QtGui import QMouseEvent

    press_event = QMouseEvent(
        QMouseEvent.Type.MouseButtonPress,
        QPoint(50, 50),
        Qt.MouseButton.MiddleButton,
        Qt.MouseButton.MiddleButton,
        Qt.KeyboardModifier.NoModifier,
    )
    view.mousePressEvent(press_event)
    assert view._is_panning

    move_event = QMouseEvent(
        QMouseEvent.Type.MouseMove,
        QPoint(70, 80),
        Qt.MouseButton.MiddleButton,
        Qt.MouseButton.MiddleButton,
        Qt.KeyboardModifier.NoModifier,
    )
    view.mouseMoveEvent(move_event)

    release_event = QMouseEvent(
        QMouseEvent.Type.MouseButtonRelease,
        QPoint(70, 80),
        Qt.MouseButton.MiddleButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
    )
    view.mouseReleaseEvent(release_event)
    assert not view._is_panning


def test_scene_graphics_scene_synchronization(qapp: object, tmp_path: object) -> None:
    """Verify SceneGraphicsScene item rebuilding, selection sync, and callbacks."""
    from pacframework.core.interactions.models import HotspotModel
    from pacframework.core.navigation.geometry import Point, Polygon

    ctx = DocumentContext()
    scene = SceneGraphicsScene(context=ctx)

    # Add hotspot to scene and rebuild
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_test",
            name="Test Hotspot",
            walk_to=Point(x=10, y=10),
            polygon=Polygon(vertices=[Point(x=0, y=0), Point(x=20, y=0), Point(x=20, y=20), Point(x=0, y=20)]),
            actions={},
        )
    )
    scene.rebuild_scene_items()

    assert "hs_test" in scene._hotspot_items
    scene.sync_selection(item_id="hs_test")
    assert scene._hotspot_items["hs_test"].isSelected()

    # Callbacks
    scene._on_walkbox_vertices_changed(vertices=[(0.0, 0.0), (50.0, 0.0), (50.0, 50.0), (0.0, 50.0)])
    assert ctx.scene.player.walkbox.vertices[1].x == 50.0

    scene._on_hotspot_selected(hotspot_id="hs_test")
    assert ctx.selected_item_id == "hs_test"

    scene._on_hotspot_polygon_changed(hotspot_id="hs_test", coords=[(5.0, 5.0), (15.0, 5.0), (15.0, 15.0)])
    assert ctx.scene.hotspots[0].polygon is not None
    assert ctx.scene.hotspots[0].polygon.vertices[0].x == 5.0
