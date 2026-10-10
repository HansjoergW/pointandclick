"""Unit tests verifying discrete drag gestures commit exactly one QUndoCommand on release and support Undo/Redo."""

from PySide6.QtCore import QPointF
from PySide6.QtWidgets import QGraphicsSceneMouseEvent

from pacdesigner.canvas.scene_graphics_scene import SceneGraphicsScene
from pacdesigner.inspector.hotspot_inspector import HotspotInspector
from pacdesigner.inspector.walkbox_inspector import WalkboxInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Point, Polygon


def _create_mock_context() -> DocumentContext:
    """Create initialized DocumentContext with player walkbox and hotspot."""
    ctx = DocumentContext()
    ctx.update_walkbox_vertices(vertices=[(10.0, 10.0), (100.0, 10.0), (100.0, 100.0), (10.0, 100.0)])
    hs = HotspotModel(
        id="hs1",
        name="Door",
        polygon=Polygon(
            vertices=[
                Point(x=20.0, y=20.0),
                Point(x=50.0, y=20.0),
                Point(x=50.0, y=80.0),
                Point(x=20.0, y=80.0),
            ]
        ),
        walk_to=Point(x=35.0, y=15.0),
        actions={},
    )
    ctx.scene.hotspots.append(hs)
    ctx.undo_stack.clear()
    return ctx


def test_walkbox_vertex_handle_drag_commits_single_command(qapp: object) -> None:
    """Verify dragging a walkbox vertex handle creates exactly one command on release and undo works."""
    ctx = _create_mock_context()
    scene = SceneGraphicsScene(context=ctx)

    assert ctx.undo_stack.count() == 0
    walkbox_item = scene._walkbox_item
    assert walkbox_item is not None
    assert len(walkbox_item._handles) == 4

    handle = walkbox_item._handles[1]
    assert handle.pos() == QPointF(100.0, 710.0)

    # 1. Simulate mouse press
    press_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMousePress)
    press_event.setScenePos(QPointF(100.0, 710.0))
    handle.mousePressEvent(press_event)
    assert handle._drag_start_pos == QPointF(100.0, 710.0)

    # 2. Simulate intermediate drag moves
    for step_x in [105.0, 110.0, 120.0]:
        handle.setPos(QPointF(step_x, 705.0))
        walkbox_item._handle_vertex_moved(index=1, new_pos=QPointF(step_x, 705.0))

    # Real-time visual change happened, but NO command in undo stack yet!
    assert ctx.undo_stack.count() == 0
    assert ctx.scene.player.walkbox.vertices[1].x == 120.0
    assert ctx.scene.player.walkbox.vertices[1].y == 15.0

    # 3. Simulate mouse release -> commits exactly 1 command
    release_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMouseRelease)
    handle.mouseReleaseEvent(release_event)

    assert ctx.undo_stack.count() == 1
    assert ctx.undo_stack.canUndo()

    # 4. Undo restores initial coordinate
    ctx.undo_stack.undo()
    assert ctx.scene.player.walkbox.vertices[1].x == 100.0
    assert ctx.scene.player.walkbox.vertices[1].y == 10.0

    # 5. Redo restores dragged coordinate
    ctx.undo_stack.redo()
    assert ctx.scene.player.walkbox.vertices[1].x == 120.0
    assert ctx.scene.player.walkbox.vertices[1].y == 15.0


def test_hotspot_polygon_drag_commits_single_command(qapp: object) -> None:
    """Verify moving an entire hotspot polygon commits one MovePolygonCommand on mouse release."""
    ctx = _create_mock_context()
    scene = SceneGraphicsScene(context=ctx)

    assert ctx.undo_stack.count() == 0
    hs_item = scene._hotspot_items.get("hs1")
    assert hs_item is not None

    # Press (Qt coords: hs1 v0 was (20, 20) -> (20, 700))
    press_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMousePress)
    press_event.setScenePos(QPointF(20.0, 700.0))
    hs_item.mousePressEvent(press_event)

    # Move (+10, -10 in Qt => +10, +10 in Game)
    move_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMouseMove)
    move_event.setScenePos(QPointF(30.0, 690.0))
    hs_item.mouseMoveEvent(move_event)
    assert ctx.undo_stack.count() == 0

    # Release
    release_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMouseRelease)
    hs_item.mouseReleaseEvent(release_event)

    assert ctx.undo_stack.count() == 1
    hs = ctx.get_hotspot(hotspot_id="hs1")
    assert hs is not None
    poly = hs.polygon
    assert poly is not None
    assert poly.vertices[0].x == 30.0
    assert poly.vertices[0].y == 30.0

    # Undo
    ctx.undo_stack.undo()
    hs_undone = ctx.get_hotspot(hotspot_id="hs1")
    assert hs_undone is not None
    poly_undone = hs_undone.polygon
    assert poly_undone is not None
    assert poly_undone.vertices[0].x == 20.0
    assert poly_undone.vertices[0].y == 20.0


def test_inspector_edits_push_commands_and_undo(qapp: object) -> None:
    """Verify HotspotInspector and WalkboxInspector dispatch commands reversible via QUndoStack."""
    ctx = _create_mock_context()

    # Hotspot inspector rename
    hs_inspector = HotspotInspector(hotspot_id="hs1", context=ctx)
    hs_inspector._name_edit.setText("Main Entrance")
    hs_inspector._on_name_committed()

    assert ctx.undo_stack.count() == 1
    hs = ctx.get_hotspot(hotspot_id="hs1")
    assert hs is not None
    assert hs.name == "Main Entrance"

    ctx.undo_stack.undo()
    hs_after_undo = ctx.get_hotspot(hotspot_id="hs1")
    assert hs_after_undo is not None
    assert hs_after_undo.name == "Door"

    # Walkbox inspector vertex edit
    wb_inspector = WalkboxInspector(context=ctx)
    wb_inspector._spinners[0][0].setValue(15.0)  # vertex 0 x
    wb_inspector._on_vertex_committed(index=0)

    assert ctx.undo_stack.count() == 1
    assert ctx.scene.player.walkbox.vertices[0].x == 15.0

    ctx.undo_stack.undo()
    assert ctx.scene.player.walkbox.vertices[0].x == 10.0
