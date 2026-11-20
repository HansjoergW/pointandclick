"""Unit tests for HotspotElement resize and walk-to handle commits."""

from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QPolygonF

from pacdesigner.canvaspane.elements.hotspot_element import HotspotElement
from pacdesigner.canvaspane.events import CanvasMouseEvent


def _make_mouse_event(*, x: float, y: float) -> MagicMock:
    event = MagicMock(spec=CanvasMouseEvent)
    event.button = Qt.MouseButton.LeftButton
    event.modifiers = Qt.KeyboardModifier.NoModifier
    event.scene_pos = MagicMock(x=x, y=y)
    return event


@pytest.mark.spec("F-DSN-CANVAS-004-C-002")
def test_hotspot_resize_handle_release_commits_dimensions(qapp: object) -> None:
    """Dragging vertex/resize handles updates hotspot dimensions on mouse release."""
    context = MagicMock()
    poly = QPolygonF([QPointF(100.0, 100.0), QPointF(150.0, 100.0), QPointF(150.0, 180.0), QPointF(100.0, 180.0)])
    elem = HotspotElement(
        element_id="hotspot:hs_door",
        polygon=poly,
        scene_height=720.0,
        context=context,
    )
    assert elem.on_edit_mouse_press(event=_make_mouse_event(x=150.0, y=180.0)) is True
    elem.on_edit_mouse_move(event=_make_mouse_event(x=190.0, y=220.0))
    assert elem.on_edit_mouse_release(event=_make_mouse_event(x=190.0, y=220.0)) is True
    context.push_command.assert_called_once()


@pytest.mark.spec("F-DSN-CANVAS-013-C-005")
def test_hotspot_walk_to_handle_release_commits_coordinates(qapp: object) -> None:
    """Dropping dragged walk-to handle commits new coordinates with a single atomic QUndoCommand."""
    context = MagicMock()
    poly = QPolygonF([QPointF(100.0, 100.0), QPointF(150.0, 100.0), QPointF(150.0, 180.0), QPointF(100.0, 180.0)])
    elem = HotspotElement(
        element_id="hotspot:hs_door",
        polygon=poly,
        walk_to=QPointF(125.0, 200.0),
        scene_height=720.0,
        context=context,
    )
    assert elem.on_edit_mouse_press(event=_make_mouse_event(x=125.0, y=200.0)) is True
    elem.on_edit_mouse_move(event=_make_mouse_event(x=160.0, y=240.0))
    assert elem.on_edit_mouse_release(event=_make_mouse_event(x=160.0, y=240.0)) is True
    context.push_command.assert_called_once()
