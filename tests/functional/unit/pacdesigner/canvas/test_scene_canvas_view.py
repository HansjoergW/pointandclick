"""Unit tests for SceneCanvasView and SceneGraphicsScene."""

from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QWheelEvent

from pacdesigner.canvas.items.hotspot_item import HotspotGraphicsItem
from pacdesigner.canvas.items.walkbox_item import WalkboxGraphicsItem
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
    assert view.is_panning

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
    assert not view.is_panning

    # Verify RightButton panning as well
    right_press = QMouseEvent(
        QMouseEvent.Type.MouseButtonPress,
        QPoint(50, 50),
        Qt.MouseButton.RightButton,
        Qt.MouseButton.RightButton,
        Qt.KeyboardModifier.NoModifier,
    )
    view.mousePressEvent(right_press)
    assert view.is_panning

    right_release = QMouseEvent(
        QMouseEvent.Type.MouseButtonRelease,
        QPoint(50, 50),
        Qt.MouseButton.RightButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
    )
    view.mouseReleaseEvent(right_release)
    assert not view.is_panning


def test_scene_canvas_view_zoom_to_fit(qapp: object) -> None:
    """Verify zoom_to_fit scales scene rectangle cleanly."""
    ctx = DocumentContext()
    scene = SceneGraphicsScene(context=ctx)
    scene.setSceneRect(0, 0, 1920, 1080)
    view = SceneCanvasView(scene=scene)
    view.resize(800, 600)
    view.show()

    view.zoom_to_fit()
    assert view.current_zoom > 0.0


def test_scene_graphics_scene_coordinate_inversion(qapp: object) -> None:
    """Verify Y-axis inversion mapping between Arcade bottom-left and Qt top-left space."""
    ctx = DocumentContext()
    scene = SceneGraphicsScene(context=ctx)
    scene._scene_height = 800.0

    # Game (100, 200) -> Qt (100, 600)
    qt_x, qt_y = scene.to_qt_coords(x=100.0, y=200.0)
    assert qt_x == 100.0
    assert qt_y == 600.0

    # Qt (100, 600) -> Game (100, 200)
    game_x, game_y = scene.to_game_coords(x=qt_x, y=qt_y)
    assert game_x == 100.0
    assert game_y == 200.0


def test_scene_graphics_scene_synchronization(qapp: object, tmp_path: object) -> None:
    """Verify SceneGraphicsScene item rebuilding, selection sync, and callbacks."""
    from pacframework.core.interactions.models import HotspotModel
    from pacframework.core.navigation.geometry import Point, Polygon

    ctx = DocumentContext()
    scene = SceneGraphicsScene(context=ctx)
    scene._scene_height = 1000.0

    # Add hotspot to scene and rebuild
    from pacframework.core.scene.models import WorldBoundsModel

    ctx.scene.scenery.world_bounds = WorldBoundsModel(width=1000, height=1000)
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

    # Callbacks with coordinate mapping (Qt coordinates get mapped to game coordinates)
    # Qt y=950 on height 1000 -> Game y = 1000 - 950 = 50
    scene._on_walkbox_vertices_changed(vertices=[(0.0, 1000.0), (50.0, 1000.0), (50.0, 950.0), (0.0, 950.0)])
    assert ctx.scene.player.walkbox.vertices[1].x == 50.0
    assert ctx.scene.player.walkbox.vertices[2].y == 50.0

    scene._on_hotspot_selected(hotspot_id="hs_test")
    assert ctx.selected_item_id == "hs_test"

    scene._on_hotspot_polygon_changed(hotspot_id="hs_test", coords=[(5.0, 995.0), (15.0, 995.0), (15.0, 985.0)])
    assert ctx.scene.hotspots[0].polygon is not None
    assert ctx.scene.hotspots[0].polygon.vertices[0].x == 5.0
    assert ctx.scene.hotspots[0].polygon.vertices[0].y == 5.0


def test_scene_graphics_scene_z_order_and_layer_visibility(qapp: object) -> None:
    """Verify correct canvas Z-ordering and reactive layer visibility toggling."""
    from pacframework.core.interactions.models import HotspotModel
    from pacframework.core.navigation.geometry import Point, Polygon

    ctx = DocumentContext()
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_door",
            name="Door",
            walk_to=Point(x=10, y=10),
            polygon=Polygon(vertices=[Point(x=0, y=0), Point(x=10, y=0), Point(x=10, y=10)]),
            actions={},
        )
    )
    scene = SceneGraphicsScene(context=ctx)

    # 1. Verify Z-Order relationships (Walkbox and Hotspots render over Foreground)
    assert scene._bg_item.zValue() == 0.0
    assert scene._fg_item.zValue() == 20.0
    assert scene._walkbox_item is not None
    assert scene._walkbox_item.zValue() == 30.0
    assert scene._hotspot_items["hs_door"].zValue() == 40.0

    # 2. Test Layer Visibility Toggling via DocumentContext
    assert scene._fg_item.isVisible() is True
    assert scene._walkbox_item.isVisible() is True
    assert scene._hotspot_items["hs_door"].isVisible() is True

    # Hide foreground
    ctx.set_layer_visible(layer="foreground", visible=False)
    assert scene._fg_item.isVisible() is False

    # Hide walkbox
    ctx.set_layer_visible(layer="walkbox", visible=False)
    assert scene._walkbox_item.isVisible() is False

    # Hide hotspots
    ctx.set_layer_visible(layer="hotspots", visible=False)
    assert scene._hotspot_items["hs_door"].isVisible() is False

    # Restore visibility
    ctx.set_layer_visible(layer="foreground", visible=True)
    assert scene._fg_item.isVisible() is True


def test_walkbox_handles_and_in_place_reuse(qapp: object) -> None:
    """Verify that WalkboxGraphicsItem reuses VertexHandleItem instances in-place."""
    changed_records: list[list[tuple[float, float]]] = []
    initial_vertices = [(0.0, 0.0), (100.0, 0.0), (100.0, 50.0)]
    item = WalkboxGraphicsItem(
        vertices=initial_vertices,
        on_vertices_changed=lambda verts: changed_records.append(verts),
    )
    assert len(item._handles) == 3
    initial_handles = list(item._handles)

    # 1. Update with same vertex count: handles must be reused in-place
    updated_vertices = [(0.0, 0.0), (120.0, 0.0), (120.0, 60.0)]
    item.set_vertices(vertices=updated_vertices)
    assert len(item._handles) == 3
    assert item._handles == initial_handles
    assert item._handles[1].pos().x() == 120.0

    # 2. Moving handle updates polygon without shifting item position
    assert item.pos().x() == 0.0
    assert item.pos().y() == 0.0
    item._handle_vertex_moved(index=1, new_pos=QPointF(130.0, 10.0))
    assert len(changed_records) == 1
    assert changed_records[0][1] == (130.0, 10.0)
    assert item.pos().x() == 0.0
    assert item.pos().y() == 0.0


def test_hotspot_vertex_handles_and_drag_discipline(qapp: object) -> None:
    """Verify that HotspotGraphicsItem shows vertex handles on selection and preserves coordinate origin."""
    from PySide6.QtCore import QPointF
    from PySide6.QtWidgets import QGraphicsSceneMouseEvent

    changed_polygons: list[list[tuple[float, float]]] = []
    selected_ids: list[str] = []
    hs_item = HotspotGraphicsItem(
        hotspot_id="hs_barrel",
        polygon=[(10.0, 10.0), (50.0, 10.0), (50.0, 40.0)],
        on_selected=lambda h_id: selected_ids.append(h_id),
        on_polygon_changed=lambda h_id, poly: changed_polygons.append(poly),
    )
    # Unselected: no handles
    assert len(hs_item._handles) == 0

    # Select: handles created
    hs_item.setSelected(True)
    assert len(hs_item._handles) == 3
    assert "hs_barrel" in selected_ids

    # Drag handle: polygon updated
    hs_item._handle_vertex_moved(index=0, new_pos=QPointF(15.0, 15.0))
    assert len(changed_polygons) == 1
    assert changed_polygons[0][0] == (15.0, 15.0)

    # Whole item drag simulation via mousePress/mouseMove/mouseRelease
    press_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMousePress)
    press_event.setScenePos(QPointF(20.0, 20.0))
    hs_item.mousePressEvent(press_event)

    move_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMouseMove)
    move_event.setScenePos(QPointF(30.0, 25.0))  # delta: (+10, +5)
    hs_item.mouseMoveEvent(move_event)

    # Item origin remains strictly at (0, 0), while polygon coords shift by delta
    assert hs_item.pos().x() == 0.0
    assert hs_item.pos().y() == 0.0
    latest_poly = changed_polygons[-1]
    assert latest_poly[0] == (25.0, 20.0)  # 15+10, 15+5
    assert latest_poly[1] == (60.0, 15.0)  # 50+10, 10+5

    release_event = QGraphicsSceneMouseEvent(QGraphicsSceneMouseEvent.Type.GraphicsSceneMouseRelease)
    hs_item.mouseReleaseEvent(release_event)
    assert hs_item._drag_start_pos is None


def test_scene_graphics_scene_vertex_commits(qapp: object) -> None:
    """Verify single and multi-vertex commit handling in SceneGraphicsScene."""
    from pacframework.core.interactions.models import HotspotModel
    from pacframework.core.navigation.geometry import Point, Polygon
    from pacframework.core.scene.models import WorldBoundsModel

    ctx = DocumentContext()
    ctx.scene.scenery.world_bounds = WorldBoundsModel(width=1000, height=1000)
    ctx.scene.player.walkbox = Polygon(
        vertices=[Point(x=100, y=100), Point(x=200, y=100), Point(x=200, y=200), Point(x=100, y=200)]
    )
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_bench",
            name="Bench",
            walk_to=Point(x=10, y=10),
            polygon=Polygon(vertices=[Point(x=0, y=0), Point(x=50, y=0), Point(x=50, y=50)]),
            actions={},
        )
    )

    scene = SceneGraphicsScene(context=ctx)
    scene._scene_height = 1000.0
    scene.rebuild_scene_items()

    # 1. Single walkbox vertex committed
    assert ctx.undo_stack.count() == 0
    scene._on_walkbox_vertex_committed(index=0, old_qt=(100.0, 900.0), new_qt=(110.0, 900.0))
    assert ctx.undo_stack.count() == 1
    assert ctx.scene.player.walkbox.vertices[0].x == 110.0

    # 2. Single hotspot vertex committed
    scene._on_hotspot_vertex_committed(hotspot_id="hs_bench", index=1, old_qt=(50.0, 1000.0), new_qt=(60.0, 1000.0))
    assert ctx.undo_stack.count() == 2
    assert ctx.scene.hotspots[0].polygon is not None
    assert ctx.scene.hotspots[0].polygon.vertices[1].x == 60.0

    # 3. Hotspot whole polygon committed
    scene._on_hotspot_polygon_committed(
        hotspot_id="hs_bench",
        old_qt=[(0.0, 1000.0), (60.0, 1000.0), (50.0, 950.0)],
        new_qt=[(10.0, 1000.0), (70.0, 1000.0), (60.0, 950.0)],
    )
    assert ctx.undo_stack.count() == 3
    assert ctx.scene.hotspots[0].polygon.vertices[0].x == 10.0

    # 4. Multi-vertex walkbox drag commit
    wb_item = scene.walkbox_item
    assert wb_item is not None
    h0 = wb_item.handles[0]
    h1 = wb_item.handles[1]
    h0.setSelected(True)
    h1.setSelected(True)
    h0._drag_start_pos = QPointF(110.0, 900.0)
    h0.setPos(QPointF(115.0, 900.0))
    h1._drag_start_pos = QPointF(200.0, 900.0)
    h1.setPos(QPointF(205.0, 900.0))

    scene._on_walkbox_vertex_committed(index=0, old_qt=(110.0, 900.0), new_qt=(115.0, 900.0))
    assert ctx.undo_stack.count() == 4

    # 5. Multi-vertex hotspot drag commit
    hs_item = scene._hotspot_items["hs_bench"]
    hs_item.setSelected(True)
    assert len(hs_item._handles) == 3
    hh0 = hs_item._handles[0]
    hh1 = hs_item._handles[1]
    hh0.setSelected(True)
    hh1.setSelected(True)
    hh0._drag_start_pos = QPointF(10.0, 1000.0)
    hh0.setPos(QPointF(15.0, 1000.0))
    hh1._drag_start_pos = QPointF(70.0, 1000.0)
    hh1.setPos(QPointF(75.0, 1000.0))

    scene._on_hotspot_vertex_committed(
        hotspot_id="hs_bench",
        index=0,
        old_qt=(10.0, 1000.0),
        new_qt=(15.0, 1000.0),
    )
    assert ctx.undo_stack.count() == 5
