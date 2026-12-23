"""Unit tests for WalkboxElement."""

from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QImage, QPainter, QPolygonF

from pacdesigner.canvaspane.elements.walkbox_element import WalkboxElement
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacframework.core.navigation.geometry import Point


@pytest.mark.feature("F-DSN-CANVAS-003", hash="75370")
@pytest.mark.constraint("F-DSN-CANVAS-003-C-001", hash="b9ed1")
@pytest.mark.trace("F-DSN-CANVAS-009")
@pytest.mark.spec("F-DSN-CANVAS-009-C-005")
def test_walkbox_element_properties() -> None:
    """Verifies WalkboxElement properties and 0% GamePane visibility."""
    poly = QPolygonF([QPointF(0.0, 0.0), QPointF(100.0, 0.0), QPointF(100.0, 80.0), QPointF(0.0, 80.0)])
    elem = WalkboxElement(element_id="wb_main", polygon=poly, name="Main Area")

    assert elem.id == "wb_main"
    assert elem.polygon == poly
    assert elem.is_visible_in_game_pane is False
    assert elem.is_visible_in_guide_pane is True
    assert elem.is_editable is True
    assert elem.ground_y == 80.0
    assert elem.z_index == 10

    elem.set_visible_in_guide_pane(visible=False)
    assert elem.is_visible_in_guide_pane is False


@pytest.mark.trace("F-DSN-CANVAS-009")
def test_walkbox_element_draw_guide_pane() -> None:
    """Verifies draw_guide_pane renders with QPainter without errors."""
    poly = QPolygonF([QPointF(10.0, 10.0), QPointF(50.0, 10.0), QPointF(50.0, 40.0), QPointF(10.0, 40.0)])
    elem = WalkboxElement(element_id="wb_main", polygon=poly)

    img = QImage(100, 100, QImage.Format.Format_ARGB32)
    img.fill(0)
    painter = QPainter(img)

    # GamePane draw is a no-op
    elem.draw_game_pane(painter=painter)

    # GuidePane draw
    elem.draw_guide_pane(painter=painter)
    painter.end()


@pytest.mark.trace("F-DSN-CANVAS-009")
def test_walkbox_element_mouse_events_noop() -> None:
    """Verifies mouse event handlers return False."""
    poly = QPolygonF([QPointF(0.0, 0.0), QPointF(10.0, 0.0), QPointF(10.0, 10.0)])
    elem = WalkboxElement(element_id="wb_main", polygon=poly)
    event = CanvasMouseEvent(
        scene_pos=Point(x=5.0, y=5.0),
        button=Qt.MouseButton.LeftButton,
        modifiers=Qt.KeyboardModifier.NoModifier,
    )
    assert elem.on_edit_mouse_press(event=event) is False
    assert elem.on_edit_mouse_move(event=event) is False
    assert elem.on_edit_mouse_release(event=event) is False


def test_walkbox_element_manipulation() -> None:
    """Exercise walkbox manipulation methods."""
    ctx = MagicMock()
    ctx.scene.height = 600.0
    poly = QPolygonF([QPointF(10.0, 590.0), QPointF(50.0, 590.0), QPointF(50.0, 550.0), QPointF(10.0, 550.0)])
    elem = WalkboxElement(element_id="wb_1", polygon=poly, scene_height=600.0, context=ctx)

    # Click on vertex at (10, 590) to select it
    press_evt = CanvasMouseEvent(scene_pos=Point(x=10.0, y=590.0), button=Qt.MouseButton.LeftButton)
    assert elem.on_edit_mouse_press(event=press_evt) is True

    # Nudge selected vertex
    assert elem.nudge(dx=5.0, dy=-5.0) is True

    # Move and release
    move_evt = CanvasMouseEvent(scene_pos=Point(x=20.0, y=580.0), button=Qt.MouseButton.LeftButton)
    elem.on_edit_mouse_move(event=move_evt)
    elem.on_edit_mouse_release(event=move_evt)


@pytest.mark.constraint("F-DSN-CANVAS-009-C-017", hash="a4167")
def test_conditional_walkbox_and_connectivity_overlay_draw_guide_pane() -> None:
    """Verify conditional walkbox dashed rendering and WalkboxConnectivityElement GuidePane drawing."""
    from PySide6.QtCore import QLineF

    from pacdesigner.canvaspane.elements.walkbox_element import WalkboxConnectivityElement

    poly = QPolygonF([QPointF(10.0, 10.0), QPointF(50.0, 10.0), QPointF(50.0, 40.0), QPointF(10.0, 40.0)])
    cond_elem = WalkboxElement(element_id="walkbox:bridge", polygon=poly, is_conditional=True)
    assert cond_elem.is_conditional is True

    overlay = WalkboxConnectivityElement(
        overlap_polygons=[poly],
        shared_edges=[QLineF(QPointF(50.0, 10.0), QPointF(50.0, 40.0))],
    )
    assert overlay.is_editable is False
    assert overlay.is_visible_in_game_pane is False
    assert overlay.is_visible_in_guide_pane is True
    assert overlay.nudge(dx=1.0, dy=0.0) is False

    img = QImage(100, 100, QImage.Format.Format_ARGB32)
    img.fill(0)
    painter = QPainter(img)
    cond_elem.draw_guide_pane(painter=painter)
    overlay.draw_guide_pane(painter=painter)
    painter.end()
