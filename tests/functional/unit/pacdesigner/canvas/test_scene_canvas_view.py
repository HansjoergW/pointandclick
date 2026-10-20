"""Unit tests for SceneCanvasView and SceneGraphicsScene."""

import pytest
from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QWheelEvent

from pacdesigner.canvas.scene_canvas_view import SceneCanvasView
from pacdesigner.canvas.scene_graphics_scene import SceneGraphicsScene
from pacdesigner.state.document_context import DocumentContext


@pytest.mark.feature("F-DSN-CANVAS-001", hash="f6640")
@pytest.mark.constraint("F-DSN-CANVAS-001-C-001", hash="90ac5")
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


@pytest.mark.feature("F-DSN-CANVAS-002", hash="79ba2")
@pytest.mark.constraint("F-DSN-CANVAS-002-C-001", hash="e3fb2")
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


@pytest.mark.constraint("F-DSN-CANVAS-001-C-002", hash="a529d")
@pytest.mark.constraint("F-DSN-CANVAS-001-C-003", hash="04d4c")
def test_scene_graphics_scene_z_order_and_layer_visibility(qapp: object) -> None:
    """Verify correct canvas Z-ordering and reactive layer visibility toggling."""
    from pacdesigner.canvas.layer_constants import CanvasLayerZ
    from pacframework.core.interactions.models import HotspotModel
    from pacframework.core.navigation.geometry import Point, Polygon
    from pacframework.rendering.drawables.static_image import StaticImageDrawingModel

    ctx = DocumentContext()
    ctx.scene.scenery.drawings.append(
        StaticImageDrawingModel(
            id="bench_1",
            image="objects/bench.png",
        )
    )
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

    # 1. Verify 5 Z-Order planes
    assert scene.bg_item.zValue() == CanvasLayerZ.BACKGROUND
    drawing_item = scene._drawing_manager.items["bench_1"]
    assert CanvasLayerZ.OBJECT_BASE <= drawing_item.zValue() <= CanvasLayerZ.OBJECT_MAX
    assert scene.fg_item.zValue() == CanvasLayerZ.FOREGROUND
    assert scene._walkbox_item is not None
    assert scene._walkbox_item.zValue() == CanvasLayerZ.PASSIVE_GUIDES
    assert scene._hotspot_items["hs_door"].zValue() == CanvasLayerZ.PASSIVE_GUIDES

    # 2. Foreground is hidden by default
    assert scene.fg_item.isVisible() is False
    assert scene._walkbox_item.isVisible() is True
    assert scene._hotspot_items["hs_door"].isVisible() is True

    # 3. Edit plane activation on selection
    ctx.set_selection(item_id="walkbox")
    for handle in scene._walkbox_item.handles:
        assert handle.zValue() == CanvasLayerZ.EDIT_PLANE
        assert handle.isVisible() is True

    ctx.set_selection(item_id="hs_door")
    assert scene._hotspot_items["hs_door"].zValue() == CanvasLayerZ.EDIT_PLANE

    # 4. Global guide lines visibility toggle
    ctx.set_guide_lines_visible(visible=False)
    assert scene._walkbox_item.isVisible() is False
    assert scene._hotspot_items["hs_door"].isVisible() is True  # preserved on edit plane

    ctx.set_guide_lines_visible(visible=True)
    assert scene._walkbox_item.isVisible() is True

    # 5. Layer visibility toggling
    ctx.set_layer_visible(layer="foreground", visible=True)
    assert scene.fg_item.isVisible() is True
    ctx.set_layer_visible(layer="foreground", visible=False)
    assert scene.fg_item.isVisible() is False


def test_scene_graphics_scene_vertex_commits(qapp: object) -> None:
    """Verify SceneGraphicsScene delegates vertex and polygon commits to its dispatcher."""
    from pacframework.core.interactions.models import HotspotModel
    from pacframework.core.navigation.geometry import Point, Polygon
    from pacframework.core.scene.models import WorldBoundsModel

    ctx = DocumentContext()
    ctx.scene.scenery.world_bounds = WorldBoundsModel(width=1000, height=1000)
    ctx.scene.player.walkbox = Polygon(vertices=[Point(x=100, y=100), Point(x=200, y=100), Point(x=200, y=200)])
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_bench",
            name="Bench",
            walk_to=Point(x=10, y=10),
            polygon=Polygon(vertices=[Point(x=0, y=0), Point(x=50, y=0)]),
            actions={},
        )
    )

    scene = SceneGraphicsScene(context=ctx)
    scene._scene_height = 1000.0
    scene.rebuild_scene_items()

    # Verify walkbox and hotspot vertex commit delegation
    assert ctx.undo_stack.count() == 0
    scene._on_walkbox_vertex_committed(index=0, old_qt=(100.0, 900.0), new_qt=(110.0, 900.0))
    assert ctx.undo_stack.count() == 1
    assert ctx.scene.player.walkbox.vertices[0].x == 110.0

    scene._on_hotspot_vertex_committed(hotspot_id="hs_bench", index=1, old_qt=(50.0, 1000.0), new_qt=(60.0, 1000.0))
    assert ctx.undo_stack.count() == 2
    assert ctx.scene.hotspots[0].polygon is not None
    assert ctx.scene.hotspots[0].polygon.vertices[1].x == 60.0
