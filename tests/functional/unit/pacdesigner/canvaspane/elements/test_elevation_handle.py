"""Unit tests for shared ElevationHandle and its integration with DrawableElement and PlayerCharacterElement."""

from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QImage, QPainter

from pacdesigner.canvaspane.drawing.static_drawing import StaticDrawing
from pacdesigner.canvaspane.elements.drawable_element import DrawableElement
from pacdesigner.canvaspane.elements.elevation_handle import ELEVATION_HANDLE_INDEX, ElevationHandle
from pacdesigner.canvaspane.elements.player_element import PlayerCharacterElement
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel


@pytest.mark.constraint("F-DSN-CANVAS-011-C-011", hash="97920")
def test_elevation_handle_inactive_when_zero() -> None:
    """ElevationHandle is inactive, draws nothing, and ignores mouse/nudge when elevation == 0."""
    committed: list[tuple[int, int]] = []
    handle = ElevationHandle(
        elevation=0.0,
        on_commit=lambda *, old_elevation, new_elevation: committed.append((old_elevation, new_elevation)),
    )
    assert handle.is_active is False

    painter = MagicMock(spec=QPainter)
    anchor = QPointF(100.0, 200.0)
    handle.draw_guide(painter=painter, anchor=anchor)
    handle.draw_edit_handle(painter=painter, anchor=anchor)
    assert painter.drawLine.call_count == 0
    assert painter.drawRect.call_count == 0

    press = CanvasMouseEvent(scene_pos=Point(x=100.0, y=200.0), button=Qt.MouseButton.LeftButton)
    assert handle.on_mouse_press(event=press, anchor=anchor) is False
    assert handle.nudge(dy=-5.0) is False
    assert committed == []


@pytest.mark.constraint("F-DSN-CANVAS-011-C-011", hash="97920")
def test_elevation_handle_drag_vertical_constraint_and_nudge(qapp: object) -> None:
    """ElevationHandle renders, drags strictly vertically, and supports 1px / 5px vertical nudging."""
    committed: list[tuple[int, int]] = []
    handle = ElevationHandle(
        elevation=50.0,
        on_commit=lambda *, old_elevation, new_elevation: committed.append((old_elevation, new_elevation)),
    )
    assert handle.is_active is True

    anchor = QPointF(100.0, 200.0)
    assert handle.handle_pos(anchor=anchor) == QPointF(100.0, 150.0)

    # Render guide & edit handle
    img = QImage(300, 300, QImage.Format.Format_ARGB32)
    painter = QPainter(img)
    handle.draw_guide(painter=painter, anchor=anchor)
    handle.draw_edit_handle(painter=painter, anchor=anchor)
    painter.end()

    # Click on handle at (100, 150), drag diagonally (+40 X ignored, -20 Y -> +20 elevation = 70)
    press = CanvasMouseEvent(scene_pos=Point(x=100.0, y=150.0), button=Qt.MouseButton.LeftButton)
    assert handle.on_mouse_press(event=press, anchor=anchor) is True
    assert handle.is_selected is True

    move = CanvasMouseEvent(scene_pos=Point(x=140.0, y=130.0), button=Qt.MouseButton.LeftButton)
    assert handle.on_mouse_move(event=move) is True
    assert handle.elevation == 70.0

    release = CanvasMouseEvent(scene_pos=Point(x=140.0, y=130.0), button=Qt.MouseButton.LeftButton)
    assert handle.on_mouse_release(event=release) is True
    assert committed == [(50, 70)]

    # Vertical arrow nudge (dy=-5 canvas -> +5 game elevation = 75)
    assert handle.nudge(dy=-5.0) is True
    assert handle.elevation == 75.0
    assert committed == [(50, 70), (70, 75)]

    # Horizontal-only nudge (dy=0) is ignored
    assert handle.nudge(dy=0.0) is False


@pytest.mark.constraint("F-DSN-CANVAS-011-C-011", hash="97920")
def test_drawable_and_player_elements_commit_elevation_undo_and_preserve_selection(qapp: object) -> None:
    """DrawableElement and PlayerCharacterElement commit atomic elevation commands and preserve selection."""
    ctx = DocumentContext()
    drawing_model = AnimatedSpriteDrawingModel(
        id="ghost",
        image="sprites/ghost.yaml",
        elevation=40,
        movement=StationaryMovementConfig(position=PixelPoint(x=100, y=100)),
    )
    ctx.scene.scenery.drawings = [drawing_model]

    drawable_elem = DrawableElement(
        element_id="ghost",
        drawing=StaticDrawing(elevation=40.0),
        ground_y=500.0,
        pivot=QPointF(100.0, 500.0),
        context=ctx,
        scene_height=600.0,
    )

    # Select elevation handle at (100, 500 - 40 = 460) and nudge up by 5px
    press = CanvasMouseEvent(scene_pos=Point(x=100.0, y=460.0), button=Qt.MouseButton.LeftButton)
    assert drawable_elem.on_edit_mouse_press(event=press) is True
    assert drawable_elem.selected_vertex_indices == {ELEVATION_HANDLE_INDEX}
    assert drawable_elem.nudge(dx=0.0, dy=-5.0) is True
    assert drawing_model.elevation == 45
    assert ctx.undo_stack.count() == 1

    ctx.undo_stack.undo()
    assert drawing_model.elevation == 40

    # Selection restoration across rebuilds (P-CDE-QT6-016)
    rebuilt_drawable = DrawableElement(
        element_id="ghost",
        drawing=StaticDrawing(elevation=40.0),
        ground_y=500.0,
        pivot=QPointF(100.0, 500.0),
        context=ctx,
        scene_height=600.0,
    )
    rebuilt_drawable.restore_selected_vertex_indices(indices={ELEVATION_HANDLE_INDEX})
    assert rebuilt_drawable.selected_vertex_indices == {ELEVATION_HANDLE_INDEX}

    # PlayerCharacterElement elevation drag & undo
    ctx.scene.player.elevation = 30
    player_elem = PlayerCharacterElement(
        drawing=StaticDrawing(elevation=30.0),
        spawn_point=QPointF(200.0, 400.0),
        scene_ground_y=200.0,
        context=ctx,
        scene_height=600.0,
    )
    p_press = CanvasMouseEvent(scene_pos=Point(x=200.0, y=370.0), button=Qt.MouseButton.LeftButton)
    assert player_elem.on_edit_mouse_press(event=p_press) is True
    assert player_elem.selected_vertex_indices == {ELEVATION_HANDLE_INDEX}
    assert player_elem.nudge(dx=0.0, dy=-1.0) is True
    assert ctx.scene.player.elevation == 31

    ctx.undo_stack.undo()
    assert ctx.scene.player.elevation == 30
