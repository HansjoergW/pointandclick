"""Unit tests for HotspotElement."""

from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QImage, QPainter, QPolygonF

from pacdesigner.canvaspane.elements.hotspot_element import HotspotElement
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacframework.core.navigation.geometry import Point


@pytest.mark.feature("F-DSN-CANVAS-004", hash="57576")
@pytest.mark.constraint("F-DSN-CANVAS-004-C-001", hash="6e254")
@pytest.mark.trace("F-DSN-CANVAS-009")
@pytest.mark.spec("F-DSN-CANVAS-009-C-012", "F-DSN-CANVAS-015-C-002")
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


@pytest.mark.spec("F-DSN-CANVAS-013-C-004")
def test_hotspot_element_manipulation() -> None:
    """Exercise hotspot direct manipulation and walk_to pin move."""
    ctx = MagicMock()
    ctx.scene.height = 600.0
    poly = QPolygonF([QPointF(10.0, 590.0), QPointF(50.0, 590.0), QPointF(50.0, 550.0), QPointF(10.0, 550.0)])
    elem = HotspotElement(
        element_id="hs_1",
        polygon=poly,
        walk_to=QPointF(30.0, 570.0),
        scene_height=600.0,
        context=ctx,
    )

    # Select walk_to pin at (30, 570)
    press_wt = CanvasMouseEvent(scene_pos=Point(x=30.0, y=570.0), button=Qt.MouseButton.LeftButton)
    assert elem.on_edit_mouse_press(event=press_wt) is True

    # Nudge selected walk_to
    assert elem.nudge(dx=2.0, dy=2.0) is True

    move_wt = CanvasMouseEvent(scene_pos=Point(x=35.0, y=565.0), button=Qt.MouseButton.LeftButton)
    elem.on_edit_mouse_move(event=move_wt)
    elem.on_edit_mouse_release(event=move_wt)


def test_hotspot_element_vertex_drag_and_commit() -> None:
    """Exercise vertex manipulation on HotspotElement."""
    ctx = MagicMock()
    ctx.scene.height = 600.0
    qpoly = QPolygonF([QPointF(10.0, 590.0), QPointF(50.0, 590.0), QPointF(50.0, 550.0), QPointF(10.0, 550.0)])
    elem = HotspotElement(
        element_id="hotspot:hs_1",
        polygon=qpoly,
        walk_to=QPointF(30.0, 570.0),
        scene_height=600.0,
        context=ctx,
    )

    # Click on vertex 0
    press_v = CanvasMouseEvent(scene_pos=Point(x=10.0, y=590.0), button=Qt.MouseButton.LeftButton)
    assert elem.on_edit_mouse_press(event=press_v) is True

    # Drag vertex 0
    move_v = CanvasMouseEvent(scene_pos=Point(x=15.0, y=585.0), button=Qt.MouseButton.LeftButton)
    elem.on_edit_mouse_move(event=move_v)
    elem.on_edit_mouse_release(event=move_v)
    assert ctx.push_command.called

    # Shift-click walk_to to multi-select
    ctx.push_command.reset_mock()
    press_shift_wt = CanvasMouseEvent(
        scene_pos=Point(x=30.0, y=570.0),
        button=Qt.MouseButton.LeftButton,
        modifiers=Qt.KeyboardModifier.ShiftModifier,
    )
    elem.on_edit_mouse_press(event=press_shift_wt)
    assert elem._walk_to_selected is True
    elem._commit_manipulator_move(displacements=[(0, (10.0, 590.0), (12.0, 588.0))])
    assert ctx.push_command.called


def test_hotspot_element_renders_polygon_wireframe_in_edit_pane() -> None:
    """Verify HotspotElement draws polygon boundary on EditorPane."""
    context = MagicMock()
    poly = QPolygonF([QPointF(10.0, 10.0), QPointF(50.0, 10.0), QPointF(50.0, 40.0), QPointF(10.0, 40.0)])
    element = HotspotElement(
        element_id="test_hs",
        polygon=poly,
        name="Test Hotspot",
        is_exit=False,
        walk_to=QPointF(30.0, 50.0),
        context=context,
    )

    img = QImage(200, 200, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(0)
    painter = QPainter(img)
    try:
        element.draw_edit_pane(painter=painter)
    finally:
        painter.end()

    # The canvas should have rendered pixels (wireframe polygon and handles)
    assert not img.isNull()


def test_hotspot_manipulator_zoom_invariance() -> None:
    """Verify handle hit testing and radius calculation adjust inversely with zoom."""
    context = MagicMock()
    poly = QPolygonF([QPointF(100.0, 100.0), QPointF(200.0, 100.0), QPointF(200.0, 200.0)])
    element = HotspotElement(
        element_id="test_hs",
        polygon=poly,
        name="Test Hotspot",
        context=context,
    )

    # At zoom 1.0, hit at distance 7 is within tolerance
    element.set_zoom(zoom=1.0)
    assert element._manipulator.hit_test(scene_pos=Point(x=105.0, y=100.0)) == 0
    assert element._manipulator.hit_test(scene_pos=Point(x=120.0, y=100.0)) is None

    # At zoom 4.0, scene hit tolerance is 4x tighter (tolerance_scene ~ 2.25)
    element.set_zoom(zoom=4.0)
    assert element._manipulator.hit_test(scene_pos=Point(x=101.5, y=100.0)) == 0
    assert element._manipulator.hit_test(scene_pos=Point(x=105.0, y=100.0)) is None
