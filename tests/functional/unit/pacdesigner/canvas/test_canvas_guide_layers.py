"""Unit tests for the 5-layer canvas stacking architecture and guide visibility modes."""

import pytest
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QApplication

from pacdesigner.canvas.layer_constants import CanvasLayerZ
from pacdesigner.canvas.scene_canvas_view import SceneCanvasView
from pacdesigner.canvas.scene_graphics_scene import SceneGraphicsScene
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import HotspotModel
from pacframework.core.navigation.geometry import Point
from pacframework.rendering.drawables.static_image import StaticImageDrawingModel


@pytest.mark.feature("F-DSN-CANVAS-001", hash="f6640")
@pytest.mark.constraint("F-DSN-CANVAS-001-C-002", hash="a529d")
@pytest.mark.constraint("F-DSN-CANVAS-001-C-003", hash="04d4c")
def test_canvas_5_layer_stacking_and_default_fg_hidden(qapp: QApplication) -> None:
    """Verify strictly separated 5 Z-order planes and foreground hidden by default."""
    _ = qapp
    ctx = DocumentContext()
    ctx.scene.scenery.drawings.append(
        StaticImageDrawingModel(
            id="bench_1",
            image="objects/bench.png",
        )
    )
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_clock",
            name="Grandfather Clock",
            walk_to=Point(x=50, y=50),
            actions={},
        )
    )

    scene = SceneGraphicsScene(context=ctx)

    # 1. Background plane (Z=0.0)
    assert scene._layer_manager.bg_item.zValue() == CanvasLayerZ.BACKGROUND

    # 2. Object plane (Z=100.0..999.0)
    drawing_item = scene._drawing_manager.items["bench_1"]
    assert CanvasLayerZ.OBJECT_BASE <= drawing_item.zValue() <= CanvasLayerZ.OBJECT_MAX

    # 3. Foreground plane (Z=1000.0) and hidden by default
    assert scene._layer_manager.fg_item.zValue() == CanvasLayerZ.FOREGROUND
    assert scene._layer_manager.fg_item.isVisible() is False

    # 4. Passive guide lines (Z=2000.0)
    assert scene.walkbox_item is not None
    assert scene.walkbox_item.zValue() == CanvasLayerZ.PASSIVE_GUIDES
    hotspot_item = scene.hotspot_items["hs_clock"]
    assert hotspot_item.zValue() == CanvasLayerZ.PASSIVE_GUIDES

    # 5. Edit plane (Z=3000.0) on selection
    ctx.set_selection(item_id="walkbox")
    for handle in scene.walkbox_item.handles:
        assert handle.zValue() == CanvasLayerZ.EDIT_PLANE
        assert handle.isVisible() is True

    ctx.set_selection(item_id="hs_clock")
    assert hotspot_item.zValue() == CanvasLayerZ.EDIT_PLANE
    for handle in hotspot_item.handles:
        assert handle.zValue() == CanvasLayerZ.EDIT_PLANE


@pytest.mark.feature("F-DSN-CANVAS-007", hash="5886d")
@pytest.mark.constraint("F-DSN-CANVAS-007-C-001", hash="bc2d7")
@pytest.mark.constraint("F-DSN-CANVAS-007-C-002", hash="c51b1")
@pytest.mark.constraint("F-DSN-CANVAS-007-C-003", hash="38b6a")
@pytest.mark.constraint("F-DSN-CANVAS-007-C-004", hash="2e077")
@pytest.mark.constraint("F-DSN-CANVAS-007-C-005", hash="2938a")
def test_canvas_guide_visibility_modes_and_tree_exclusive_selection(qapp: QApplication) -> None:
    """Verify global guide lines toggle, tree-exclusive selection, and preserved active handles."""
    _ = qapp
    ctx = DocumentContext()
    ctx.scene.hotspots.append(
        HotspotModel(
            id="hs_door",
            name="Iron Door",
            walk_to=Point(x=10, y=10),
            actions={},
        )
    )
    scene = SceneGraphicsScene(context=ctx)
    view = SceneCanvasView(scene=scene)
    assert scene.walkbox_item is not None

    # Tree-Exclusive Selection: direct canvas click does not select
    ctx.set_selection(item_id=None)
    click_event = QMouseEvent(
        QMouseEvent.Type.MouseButtonPress,
        QPointF(100, 100),
        QPointF(100, 100),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    # Test through select tool
    active_tool = view.tool_manager.active_tool
    assert active_tool is not None
    active_tool.mouse_press(event=click_event)
    assert ctx.selected_item_id is None

    # Passive guide visibility toggle
    ctx.set_selection(item_id="hs_door")
    assert scene.hotspot_items["hs_door"].isVisible() is True

    # Turn off global guide lines
    ctx.set_guide_lines_visible(visible=False)
    # Walkbox is not selected -> hidden
    assert scene.walkbox_item.isVisible() is False
    # hs_door is selected -> preserved on edit plane!
    assert scene.hotspot_items["hs_door"].isVisible() is True

    # Re-enable global guide lines
    ctx.set_guide_lines_visible(visible=True)
    assert scene.walkbox_item.isVisible() is True
