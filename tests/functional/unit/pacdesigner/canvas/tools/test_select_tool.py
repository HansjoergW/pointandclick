"""Unit tests for SelectTool."""

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QKeyEvent, QMouseEvent

from pacdesigner.canvas.scene_canvas_view import SceneCanvasView
from pacdesigner.canvas.scene_graphics_scene import SceneGraphicsScene
from pacdesigner.canvas.tools.select_tool import SelectTool
from pacdesigner.canvas.tools.tool_manager import ToolManager
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.models import HotspotModel


def _create_test_view() -> tuple[DocumentContext, SceneGraphicsScene, SceneCanvasView, ToolManager]:
    """Helper to initialize canvas view and tool manager."""
    ctx = DocumentContext()
    ctx.scene.player.walkbox = Polygon(
        vertices=[
            Point(x=100.0, y=100.0),
            Point(x=300.0, y=100.0),
            Point(x=300.0, y=300.0),
            Point(x=100.0, y=300.0),
        ]
    )
    hs = HotspotModel(
        id="door",
        name="Tavern Door",
        polygon=Polygon(
            vertices=[
                Point(x=400.0, y=100.0),
                Point(x=500.0, y=100.0),
                Point(x=500.0, y=250.0),
                Point(x=400.0, y=250.0),
            ]
        ),
        actions={},
    )
    ctx.scene.hotspots.append(hs)

    scene = SceneGraphicsScene(context=ctx)
    scene.setSceneRect(0, 0, 1280, 720)
    view = SceneCanvasView(scene=scene)
    view.resize(800, 600)
    view.show()

    manager = ToolManager(view=view, scene=scene)
    return ctx, scene, view, manager


def test_select_tool_activation_and_selection(qapp: object) -> None:
    """Verify SelectTool updates document selection on left click."""
    ctx, scene, view, manager = _create_test_view()
    select_tool = SelectTool()
    manager.register_tool(tool=select_tool)
    manager.set_active_tool(tool_id="select")

    assert select_tool.tool_id() == "select"
    assert view.cursor().shape() == Qt.CursorShape.ArrowCursor

    # AC-5 & F-DSN-CANVAS-007-C-004: Direct canvas clicks over passive items never alter or steal selection
    qt_x, qt_y = scene.to_qt_coords(x=450.0, y=175.0)
    view_pos = view.mapFromScene(QPointF(qt_x, qt_y))

    press_event = QMouseEvent(
        QMouseEvent.Type.MouseButtonPress,
        view_pos,
        view_pos,
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    manager.handle_mouse_press(event=press_event)
    # Selection remains unchanged (None) because selection happens strictly via tree view
    assert ctx.selected_item_id is None

    # Setting selection via context/tree works
    ctx.set_selection(item_id="door")
    assert ctx.selected_item_id == "door"

    # Click on empty canvas does not clear selection (AC-9: cleared strictly by tree view click)
    bg_pos = view.mapFromScene(QPointF(10.0, 10.0))
    bg_event = QMouseEvent(
        QMouseEvent.Type.MouseButtonPress,
        bg_pos,
        bg_pos,
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    manager.handle_mouse_press(event=bg_event)
    assert ctx.selected_item_id == "door"


def test_select_tool_vertex_deletion(qapp: object) -> None:
    """Verify SelectTool deletes selected vertex handle if more than 3 remain."""
    ctx, scene, view, manager = _create_test_view()
    select_tool = SelectTool()
    manager.register_tool(tool=select_tool)
    manager.set_active_tool(tool_id="select")

    # Select walkbox
    ctx.set_selection(item_id="walkbox")
    wb_item = scene.walkbox_item
    assert wb_item is not None
    assert len(wb_item.handles) == 4

    # Select first vertex handle
    handle = wb_item.handles[0]
    handle.setSelected(True)

    del_event = QKeyEvent(QKeyEvent.Type.KeyPress, Qt.Key.Key_Delete, Qt.KeyboardModifier.NoModifier)
    handled = manager.handle_key_press(event=del_event)
    assert handled
    assert len(ctx.scene.player.walkbox.vertices) == 3

    # Attempt to delete another vertex when only 3 remain -> must be prevented
    wb_item = scene.walkbox_item
    assert wb_item is not None
    wb_item.handles[0].setSelected(True)
    handled_second = manager.handle_key_press(event=del_event)
    assert not handled_second
    assert len(ctx.scene.player.walkbox.vertices) == 3


def test_select_tool_arrow_key_nudge(qapp: object) -> None:
    """Verify SelectTool nudges selected vertex handles with arrow keys and supports undo."""
    ctx, scene, view, manager = _create_test_view()
    select_tool = SelectTool()
    manager.register_tool(tool=select_tool)
    manager.set_active_tool(tool_id="select")

    ctx.set_selection(item_id="walkbox")
    wb_item = scene.walkbox_item
    assert wb_item is not None
    assert len(wb_item.handles) == 4

    # Select first handle at (100, 100) game space
    handle = wb_item.handles[0]
    handle.setSelected(True)

    # Nudge Right by 1
    right_event = QKeyEvent(QKeyEvent.Type.KeyPress, Qt.Key.Key_Right, Qt.KeyboardModifier.NoModifier)
    handled = manager.handle_key_press(event=right_event)
    assert handled
    assert ctx.scene.player.walkbox.vertices[0].x == 101.0

    # Nudge Up with Shift (+10 in game space, -10 in Qt space)
    shift_up_event = QKeyEvent(QKeyEvent.Type.KeyPress, Qt.Key.Key_Up, Qt.KeyboardModifier.ShiftModifier)
    handled_up = manager.handle_key_press(event=shift_up_event)
    assert handled_up
    assert ctx.scene.player.walkbox.vertices[0].y == 110.0

    # Test Undo
    assert ctx.undo_stack.count() >= 2
    ctx.undo_stack.undo()
    assert ctx.scene.player.walkbox.vertices[0].y == 100.0
