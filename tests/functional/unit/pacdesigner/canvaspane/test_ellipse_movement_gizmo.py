"""Unit tests for EllipseMovementGizmo."""

from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QPointF

from pacdesigner.canvaspane.ellipse_movement_gizmo import EllipseMovementGizmo
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelPoint


def _make_gizmo(*, render_y_offset: float) -> EllipseMovementGizmo:
    config = EllipseMovementConfig(
        center=PixelPoint(x=200, y=100),
        radius_x=80,
        radius_y=40,
    )
    return EllipseMovementGizmo(
        drawing_id="scenery:bird",
        config=config,
        render_y_offset=render_y_offset,
        scene_height=720.0,
        context=MagicMock(),
    )


@pytest.mark.spec("F-DSN-CANVAS-012-C-003")
def test_altitude_handle_hidden_and_not_hit_tested_when_offset_zero(qapp: object) -> None:
    """Altitude handle is omitted from rendering and hit-testing when render_y_offset == 0.0."""
    gizmo = _make_gizmo(render_y_offset=0.0)
    painter = MagicMock()
    gizmo.draw_edit_handles(painter=painter)

    # 3 handles (center, rx, ry) -> 3 drawRect calls
    assert painter.drawRect.call_count == 3

    # Clicking at ground center (200, 720 - 100 = 620) selects "center", not "altitude"
    event = MagicMock(spec=CanvasMouseEvent)
    event.scene_pos = QPointF(200.0, 620.0)
    assert gizmo.on_mouse_press(event=event) is True
    assert gizmo._active_handle == "center"


@pytest.mark.spec("F-DSN-CANVAS-012-C-003")
def test_altitude_handle_rendered_and_hit_tested_when_offset_nonzero(qapp: object) -> None:
    """Altitude handle is rendered and hit-tested above ground anchor when render_y_offset != 0.0."""
    gizmo = _make_gizmo(render_y_offset=50.0)
    painter = MagicMock()
    gizmo.draw_edit_handles(painter=painter)

    # 4 handles (center, altitude, rx, ry) -> 4 drawRect calls
    assert painter.drawRect.call_count == 4

    # Clicking at flight center (200, 620 - 50 = 570) selects "altitude"
    event = MagicMock(spec=CanvasMouseEvent)
    event.scene_pos = QPointF(200.0, 570.0)
    assert gizmo.on_mouse_press(event=event) is True
    assert gizmo._active_handle == "altitude"


@pytest.mark.spec("F-DSN-CANVAS-012-C-005")
def test_rx_handle_at_right_apex_adjusts_radius_x(qapp: object) -> None:
    """Horizontal radius handle at right apex adjusts radius_x on drag."""
    gizmo = _make_gizmo(render_y_offset=0.0)
    press_event = MagicMock(spec=CanvasMouseEvent)
    press_event.scene_pos = QPointF(280.0, 620.0)  # center_x (200) + rx (80), ground_y (620)
    assert gizmo.on_mouse_press(event=press_event) is True
    assert gizmo._active_handle == "rx"

    move_event = MagicMock(spec=CanvasMouseEvent)
    move_event.scene_pos = QPointF(310.0, 650.0)  # +30px in X, Y ignored
    assert gizmo.on_mouse_move(event=move_event) is True
    assert gizmo._config.radius_x == 110.0


@pytest.mark.spec("F-DSN-CANVAS-012-C-006")
def test_ry_handle_at_bottom_apex_adjusts_radius_y(qapp: object) -> None:
    """Vertical radius handle at bottom apex adjusts radius_y on drag."""
    gizmo = _make_gizmo(render_y_offset=0.0)
    press_event = MagicMock(spec=CanvasMouseEvent)
    press_event.scene_pos = QPointF(200.0, 660.0)  # center_x (200), ground_y (620) + ry (40)
    assert gizmo.on_mouse_press(event=press_event) is True
    assert gizmo._active_handle == "ry"

    move_event = MagicMock(spec=CanvasMouseEvent)
    move_event.scene_pos = QPointF(250.0, 685.0)  # +25px in Y, X ignored
    assert gizmo.on_mouse_move(event=move_event) is True
    assert gizmo._config.radius_y == 65.0


@pytest.mark.spec("F-DSN-CANVAS-012-C-007")
def test_ellipse_handle_release_pushes_atomic_undo_command_and_preserves_selection(qapp: object) -> None:
    """Releasing a dragged ellipse handle pushes one QUndoCommand and preserves active handle selection."""
    gizmo = _make_gizmo(render_y_offset=0.0)
    press_event = MagicMock(spec=CanvasMouseEvent)
    press_event.scene_pos = QPointF(280.0, 620.0)
    gizmo.on_mouse_press(event=press_event)

    move_event = MagicMock(spec=CanvasMouseEvent)
    move_event.scene_pos = QPointF(300.0, 620.0)
    gizmo.on_mouse_move(event=move_event)

    release_event = MagicMock(spec=CanvasMouseEvent)
    release_event.scene_pos = QPointF(300.0, 620.0)
    assert gizmo.on_mouse_release(event=release_event) is True
    assert gizmo._context is not None
    gizmo._context.push_command.assert_called_once()
    assert 2 in gizmo._selected_indices


@pytest.mark.spec("F-DSN-CANVAS-012-C-009")
def test_inward_drag_clamps_radii_to_non_negative_minimum(qapp: object) -> None:
    """Inward dragging of rx and ry handles clamps to a positive minimum threshold."""
    gizmo = _make_gizmo(render_y_offset=0.0)

    # Drag rx far left past center_x (200)
    press_rx = MagicMock(spec=CanvasMouseEvent)
    press_rx.scene_pos = QPointF(280.0, 620.0)
    gizmo.on_mouse_press(event=press_rx)
    move_rx = MagicMock(spec=CanvasMouseEvent)
    move_rx.scene_pos = QPointF(50.0, 620.0)
    gizmo.on_mouse_move(event=move_rx)
    assert gizmo._config.radius_x >= 1.0

    # Drag ry far up past flight_center_y (620)
    press_ry = MagicMock(spec=CanvasMouseEvent)
    press_ry.scene_pos = QPointF(200.0, 660.0)
    gizmo.on_mouse_press(event=press_ry)
    move_ry = MagicMock(spec=CanvasMouseEvent)
    move_ry.scene_pos = QPointF(200.0, 500.0)
    gizmo.on_mouse_move(event=move_ry)
    assert gizmo._config.radius_y >= 1.0
