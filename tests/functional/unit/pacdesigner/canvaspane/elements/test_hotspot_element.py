"""Unit tests for HotspotElement."""

import pytest
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QImage, QPainter, QPolygonF

from pacdesigner.canvaspane.elements.hotspot_element import HotspotElement
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacframework.core.navigation.geometry import Point


@pytest.mark.trace("F-DSN-CANVAS-009")
def test_hotspot_element_properties() -> None:
    """Verifies HotspotElement properties, exit distinction, and 0% GamePane visibility."""
    poly = QPolygonF([QPointF(20.0, 20.0), QPointF(60.0, 20.0), QPointF(60.0, 50.0), QPointF(20.0, 50.0)])
    walk_to = QPointF(40.0, 55.0)
    elem = HotspotElement(
        element_id="door_exit",
        polygon=poly,
        name="Exit to Hallway",
        is_exit=True,
        walk_to=walk_to,
    )

    assert elem.id == "door_exit"
    assert elem.is_exit is True
    assert elem.polygon == poly
    assert elem.walk_to == walk_to
    assert elem.is_visible_in_game_pane is False
    assert elem.is_visible_in_guide_pane is True
    assert elem.is_editable is True
    assert elem.ground_y == 50.0
    assert elem.z_index == 20

    elem.set_visible_in_guide_pane(visible=False)
    assert elem.is_visible_in_guide_pane is False


@pytest.mark.trace("F-DSN-CANVAS-009")
def test_hotspot_element_draw_guide_pane_exit_and_regular() -> None:
    """Verifies draw_guide_pane renders both exit and regular hotspots with walk-to pins."""
    poly = QPolygonF([QPointF(10.0, 10.0), QPointF(40.0, 10.0), QPointF(40.0, 40.0), QPointF(10.0, 40.0)])
    walk_to = QPointF(25.0, 45.0)

    exit_elem = HotspotElement(element_id="exit_1", polygon=poly, is_exit=True, walk_to=walk_to)
    regular_elem = HotspotElement(element_id="hs_clock", polygon=poly, is_exit=False, walk_to=None)

    img = QImage(100, 100, QImage.Format.Format_ARGB32)
    img.fill(0)
    painter = QPainter(img)

    # GamePane draw no-op
    exit_elem.draw_game_pane(painter=painter)
    regular_elem.draw_game_pane(painter=painter)

    # GuidePane draw
    exit_elem.draw_guide_pane(painter=painter)
    regular_elem.draw_guide_pane(painter=painter)
    painter.end()


@pytest.mark.trace("F-DSN-CANVAS-009")
def test_hotspot_element_mouse_events_noop() -> None:
    """Verifies mouse event handlers return False."""
    poly = QPolygonF([QPointF(0.0, 0.0), QPointF(10.0, 0.0), QPointF(10.0, 10.0)])
    elem = HotspotElement(element_id="hs_1", polygon=poly)
    event = CanvasMouseEvent(
        scene_pos=Point(x=5.0, y=5.0),
        button=Qt.MouseButton.LeftButton,
        modifiers=Qt.KeyboardModifier.NoModifier,
    )
    assert elem.on_edit_mouse_press(event=event) is False
    assert elem.on_edit_mouse_move(event=event) is False
    assert elem.on_edit_mouse_release(event=event) is False
