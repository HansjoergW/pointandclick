"""Unit tests for PerspectiveHorizonElement on GuidePane."""

from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QImage, QPainter

from pacdesigner.canvaspane.elements.perspective_horizon_element import PerspectiveHorizonElement
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacdesigner.canvaspane.protocols import CanvasElement
from pacframework.core.navigation.geometry import Point


@pytest.mark.constraint("F-DSN-CANVAS-009-C-016", hash="71585")
def test_perspective_horizon_element_protocol_and_coordinates() -> None:
    """PerspectiveHorizonElement implements CanvasElement and projects inverted-Y coordinates."""
    elem = PerspectiveHorizonElement(
        y_near=100,
        y_far=400,
        scene_width=1920.0,
        scene_height=720.0,
        visible=True,
    )
    assert isinstance(elem, CanvasElement)
    assert elem.id == "scene_perspective_horizon"
    assert elem.y_near == 100
    assert elem.y_far == 400
    assert elem.canvas_y_near == pytest.approx(620.0)
    assert elem.canvas_y_far == pytest.approx(320.0)
    assert elem.is_visible_in_game_pane is False
    assert elem.is_visible_in_guide_pane is True
    assert elem.is_editable is False

    # GamePane visibility toggle is a no-op; GuidePane toggle updates state
    elem.set_visible_in_game_pane(visible=True)
    assert elem.is_visible_in_game_pane is False
    elem.set_visible_in_guide_pane(visible=False)
    assert elem.is_visible_in_guide_pane is False

    # Non-interactive mouse/nudge handlers always return False
    evt = CanvasMouseEvent(scene_pos=Point(x=10.0, y=10.0), button=Qt.MouseButton.LeftButton)
    assert elem.on_edit_mouse_press(event=evt) is False
    assert elem.on_edit_mouse_move(event=evt) is False
    assert elem.on_edit_mouse_release(event=evt) is False
    assert elem.nudge(dx=1.0, dy=0.0) is False


@pytest.mark.constraint("F-DSN-CANVAS-009-C-016", hash="71585")
def test_perspective_horizon_element_draws_two_dashed_lines_without_text(qapp: object) -> None:
    """draw_guide_pane draws two dashed horizontal lines spanning scene_width with zero text."""
    _ = qapp
    elem = PerspectiveHorizonElement(
        y_near=100,
        y_far=350,
        scene_width=1280.0,
        scene_height=720.0,
        visible=True,
    )
    mock_painter = MagicMock()
    elem.draw_guide_pane(painter=mock_painter)

    assert mock_painter.drawLine.call_count == 2
    mock_painter.drawText.assert_not_called()

    first_call = mock_painter.drawLine.call_args_list[0].args
    second_call = mock_painter.drawLine.call_args_list[1].args
    assert first_call == (QPointF(0.0, 620.0), QPointF(1280.0, 620.0))
    assert second_call == (QPointF(0.0, 370.0), QPointF(1280.0, 370.0))

    # Smoke test with real QPainter
    img = QImage(64, 64, QImage.Format.Format_ARGB32)
    painter = QPainter(img)
    try:
        elem.draw_game_pane(painter=painter)
        elem.draw_guide_pane(painter=painter)
        elem.draw_edit_pane(painter=painter)
    finally:
        painter.end()

    # Hidden guide draws nothing
    elem.set_visible_in_guide_pane(visible=False)
    mock_painter.reset_mock()
    elem.draw_guide_pane(painter=mock_painter)
    mock_painter.drawLine.assert_not_called()
