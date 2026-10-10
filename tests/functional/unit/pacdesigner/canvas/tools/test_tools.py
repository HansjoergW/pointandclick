"""Unit tests for SelectTool, AddVertexTool, and HotspotCreationTool."""

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QKeyEvent, QMouseEvent

from pacdesigner.canvas.scene_canvas_view import SceneCanvasView
from pacdesigner.canvas.scene_graphics_scene import SceneGraphicsScene
from pacdesigner.canvas.tools.hotspot_creation_tool import HotspotCreationTool
from pacdesigner.canvas.tools.select_tool import SelectTool
from pacdesigner.canvas.tools.tool_manager import ToolManager
from pacdesigner.canvas.tools.vertex_tool import AddVertexTool
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.models import HotspotModel


def _create_test_view() -> tuple[DocumentContext, SceneGraphicsScene, SceneCanvasView, ToolManager]:
    """Helper to initialize canvas view and tool manager."""
    ctx = DocumentContext()
    # Setup scene with a 4-vertex walkbox and a 4-vertex hotspot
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

    # Click on hotspot (in Qt coordinates, scene height is 720)
    # Hotspot is at x=450, y=175 in game coords -> Qt y = 720 - 175 = 545
    qt_x, qt_y = scene.to_qt_coords(x=450.0, y=175.0)
    view_pos = view.mapFromScene(QPointF(qt_x, qt_y))

    press_event = QMouseEvent(
        QMouseEvent.Type.MouseButtonPress,
        view_pos,
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    # SelectTool returns False to let QGraphicsView select the item natively
    manager.handle_mouse_press(event=press_event)
    assert ctx.selected_item_id == "door"

    # Click on empty background
    bg_pos = view.mapFromScene(QPointF(10.0, 10.0))
    bg_event = QMouseEvent(
        QMouseEvent.Type.MouseButtonPress,
        bg_pos,
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    manager.handle_mouse_press(event=bg_event)
    assert ctx.selected_item_id is None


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


def test_add_vertex_tool_inserts_point_on_walkbox(qapp: object) -> None:
    """Verify AddVertexTool inserts a point onto the closest edge."""
    ctx, scene, view, manager = _create_test_view()
    vertex_tool = AddVertexTool()
    manager.register_tool(tool=vertex_tool)
    manager.set_active_tool(tool_id="add_vertex")

    assert vertex_tool.tool_id() == "add_vertex"
    assert view.cursor().shape() == Qt.CursorShape.CrossCursor

    # Initial vertices: 4
    assert len(ctx.scene.player.walkbox.vertices) == 4

    # Click near the top horizontal edge (game y=300, between x=100 and x=300)
    # Qt coords: x=200, y=720-300=420
    qt_x, qt_y = scene.to_qt_coords(x=200.0, y=300.0)
    view_pos = view.mapFromScene(QPointF(qt_x, qt_y))

    press_event = QMouseEvent(
        QMouseEvent.Type.MouseButtonPress,
        view_pos,
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    handled = manager.handle_mouse_press(event=press_event)
    assert handled
    # Now walkbox has 5 vertices
    assert len(ctx.scene.player.walkbox.vertices) == 5
    assert ctx.is_dirty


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
