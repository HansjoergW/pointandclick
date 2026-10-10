"""Unit tests for HotspotCreationTool."""

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QKeyEvent, QMouseEvent

from pacdesigner.canvas.scene_canvas_view import SceneCanvasView
from pacdesigner.canvas.scene_graphics_scene import SceneGraphicsScene
from pacdesigner.canvas.tools.hotspot_creation_tool import HotspotCreationTool
from pacdesigner.canvas.tools.tool_manager import ToolManager
from pacdesigner.state.document_context import DocumentContext


def _create_test_view() -> tuple[DocumentContext, SceneGraphicsScene, SceneCanvasView, ToolManager]:
    """Helper to initialize canvas view and tool manager."""
    ctx = DocumentContext()
    scene = SceneGraphicsScene(context=ctx)
    scene.setSceneRect(0, 0, 1280, 720)
    view = SceneCanvasView(scene=scene)
    view.resize(800, 600)
    view.show()

    manager = ToolManager(view=view, scene=scene)
    return ctx, scene, view, manager


def test_hotspot_creation_tool_workflow(qapp: object) -> None:
    """Verify HotspotCreationTool clicks, preview, cancellation, and Enter finalization."""
    ctx, scene, view, manager = _create_test_view()
    hs_tool = HotspotCreationTool()
    manager.register_tool(tool=hs_tool)
    manager.set_active_tool(tool_id="create_hotspot")

    assert hs_tool.tool_id() == "create_hotspot"
    assert view.cursor().shape() == Qt.CursorShape.CrossCursor

    initial_count = len(ctx.scene.hotspots)

    # Click 1: (10, 10)
    p1 = view.mapFromScene(QPointF(10.0, 10.0))
    manager.handle_mouse_press(
        event=QMouseEvent(
            QMouseEvent.Type.MouseButtonPress,
            p1,
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier,
        )
    )
    # Click 2: (50, 10)
    p2 = view.mapFromScene(QPointF(50.0, 10.0))
    manager.handle_mouse_press(
        event=QMouseEvent(
            QMouseEvent.Type.MouseButtonPress,
            p2,
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier,
        )
    )
    assert len(hs_tool.current_points) == 2

    # Move mouse to test preview
    move_pt = view.mapFromScene(QPointF(50.0, 50.0))
    manager.handle_mouse_move(
        event=QMouseEvent(
            QMouseEvent.Type.MouseMove,
            move_pt,
            Qt.MouseButton.NoButton,
            Qt.MouseButton.NoButton,
            Qt.KeyboardModifier.NoModifier,
        )
    )

    # Click 3: (50, 50)
    manager.handle_mouse_press(
        event=QMouseEvent(
            QMouseEvent.Type.MouseButtonPress,
            move_pt,
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier,
        )
    )
    assert len(hs_tool.current_points) == 3

    # Press Enter to finalize
    enter_event = QKeyEvent(QKeyEvent.Type.KeyPress, Qt.Key.Key_Return, Qt.KeyboardModifier.NoModifier)
    handled = manager.handle_key_press(event=enter_event)
    assert handled

    # Hotspot added
    assert len(ctx.scene.hotspots) == initial_count + 1
    new_hs = ctx.scene.hotspots[-1]
    assert new_hs.polygon is not None
    assert len(new_hs.polygon.vertices) == 3
    assert ctx.selected_item_id == new_hs.id
    assert len(hs_tool.current_points) == 0

    # Test tool deactivation cleanup (CDE-QT6-006)
    manager.set_active_tool(tool_id="create_hotspot")
    manager.handle_mouse_press(
        event=QMouseEvent(
            QMouseEvent.Type.MouseButtonPress,
            p1,
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier,
        )
    )
    assert len(hs_tool.current_points) == 1
    hs_tool.deactivate()
    assert len(hs_tool.current_points) == 0
    assert hs_tool._preview_item is None
