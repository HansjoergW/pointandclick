"""Unit tests for EllipseMovementGizmo."""

from unittest.mock import MagicMock

import pytest
from PySide6.QtCore import QPointF

from pacdesigner.canvaspane.ellipse_movement_gizmo import EllipseMovementGizmo
from pacdesigner.canvaspane.events import CanvasMouseEvent
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig


def _make_gizmo(*, render_y_offset: float) -> EllipseMovementGizmo:
    config = EllipseMovementConfig(
        center=Point(x=200.0, y=100.0),
        radius_x=80.0,
        radius_y=40.0,
        speed=1.0,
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
