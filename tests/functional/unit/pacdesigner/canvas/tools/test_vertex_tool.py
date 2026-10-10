"""Unit tests for AddVertexTool."""

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QMouseEvent

from pacdesigner.canvas.scene_canvas_view import SceneCanvasView
from pacdesigner.canvas.scene_graphics_scene import SceneGraphicsScene
from pacdesigner.canvas.tools.tool_manager import ToolManager
from pacdesigner.canvas.tools.vertex_tool import AddVertexTool
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.geometry import Point, Polygon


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
    scene = SceneGraphicsScene(context=ctx)
    scene.setSceneRect(0, 0, 1280, 720)
    view = SceneCanvasView(scene=scene)
    view.resize(800, 600)
    view.show()

    manager = ToolManager(view=view, scene=scene)
    return ctx, scene, view, manager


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


def test_add_vertex_tool_inserts_point_on_hotspot(qapp: object) -> None:
    """Verify AddVertexTool inserts a point onto a hotspot polygon edge."""
    from pacframework.core.scene.models import HotspotModel

    ctx, scene, view, manager = _create_test_view()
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
    scene.rebuild_scene_items()

    vertex_tool = AddVertexTool()
    manager.register_tool(tool=vertex_tool)
    manager.set_active_tool(tool_id="add_vertex")

    # Select hotspot explicitly first
    ctx.set_selection(item_id="door")

    # Click on the top horizontal edge of the hotspot (game y=250, x=450)
    qt_x, qt_y = scene.to_qt_coords(x=450.0, y=250.0)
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
    assert hs.polygon is not None
    assert len(hs.polygon.vertices) == 5

    # Click on hotspot when not selected (unselected branch)
    ctx.set_selection(item_id=None)
    qt_x2, qt_y2 = scene.to_qt_coords(x=450.0, y=100.0)
    view_pos2 = view.mapFromScene(QPointF(qt_x2, qt_y2))
    handled2 = manager.handle_mouse_press(
        event=QMouseEvent(
            QMouseEvent.Type.MouseButtonPress,
            view_pos2,
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier,
        )
    )
    assert handled2
    assert ctx.selected_item_id == "door"
    assert hs.polygon is not None
    assert len(hs.polygon.vertices) == 6

    # Click far away in empty space -> returns False
    far_pos = view.mapFromScene(QPointF(10.0, 10.0))
    handled_miss = manager.handle_mouse_press(
        event=QMouseEvent(
            QMouseEvent.Type.MouseButtonPress,
            far_pos,
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier,
        )
    )
    assert not handled_miss
