"""Unit tests for CanvasMouseEvent value object."""

from PySide6.QtCore import Qt

from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacframework.core.navigation.geometry import Point


def test_canvas_mouse_event_creation() -> None:
    """Verify default and explicit instantiation of CanvasMouseEvent."""
    pt = Point(x=120.5, y=340.0)
    event = CanvasMouseEvent(scene_pos=pt)

    assert event.scene_pos.x == 120.5
    assert event.scene_pos.y == 340.0
    assert event.button == Qt.MouseButton.NoButton
    assert event.modifiers == Qt.KeyboardModifier.NoModifier

    click_event = CanvasMouseEvent(
        scene_pos=pt,
        button=Qt.MouseButton.LeftButton,
        modifiers=Qt.KeyboardModifier.ShiftModifier,
    )
    assert click_event.button == Qt.MouseButton.LeftButton
    assert click_event.modifiers == Qt.KeyboardModifier.ShiftModifier
