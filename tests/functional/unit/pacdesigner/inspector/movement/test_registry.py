"""Functional tests for Movement Inspector sub-widgets and registry."""

import pytest

from pacdesigner.inspector.movement.ellipse_section import EllipseMovementSection
from pacdesigner.inspector.movement.patrol_section import PatrolMovementSection
from pacdesigner.inspector.movement.registry import (
    MovementInspectorRegistry,
)
from pacdesigner.inspector.movement.stationary_section import StationaryMovementSection
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
from pacframework.core.navigation.geometry import BoundingBox, Point
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel


@pytest.mark.feature("F-DSN-INSPECTOR-005", hash="0747d")
@pytest.mark.constraint("F-DSN-INSPECTOR-005-C-001", hash="faf93")
def test_movement_inspector_registry_resolution(qtbot) -> None:
    """Verify registry resolves Patrol and Ellipse sections."""
    reg = MovementInspectorRegistry()
    context = DocumentContext()

    patrol_section = reg.create_section(
        movement_type="patrol",
        drawing_id="guard",
        context=context,
    )
    assert isinstance(patrol_section, PatrolMovementSection)

    ellipse_section = reg.create_section(
        movement_type="ellipse",
        drawing_id="bat",
        context=context,
    )
    assert isinstance(ellipse_section, EllipseMovementSection)

    stationary_section = reg.create_section(
        movement_type="stationary",
        drawing_id="smoke",
        context=context,
    )
    assert isinstance(stationary_section, StationaryMovementSection)

    unknown_section = reg.create_section(
        movement_type="unknown_type",
        drawing_id="other",
        context=context,
    )
    assert unknown_section is None


@pytest.mark.constraint("F-DSN-INSPECTOR-005-C-002", hash="be349")
def test_patrol_movement_section_refresh(qtbot) -> None:
    """Verify PatrolMovementSection populates controls and reflects waypoints."""
    context = DocumentContext()
    drawing = MovingImageDrawingModel(
        id="patrol_npc",
        image="test.png",
        drawbox=BoundingBox(bottom_left=Point(x=10, y=10), top_right=Point(x=50, y=50)),
        movement=PatrolMovementConfig(
            waypoints=[Point(x=100.0, y=200.0), Point(x=300.0, y=400.0)],
            mode="loop",
        ),
    )
    context.scene.scenery.drawings = [drawing]

    section = PatrolMovementSection(
        drawing_id="patrol_npc",
        context=context,
    )

    assert section._mode_combo.currentText() == "loop"
    assert section._waypoints_layout.count() == 2

    # Test mode change
    section._on_mode_changed(mode="pingpong")
    assert drawing.movement.mode == "pingpong"

    # Test coord change
    section._on_coord_changed(index=0, x=150, y=None)
    assert drawing.movement.waypoints[0].x == 150.0

    # Test add waypoint
    section._on_add_waypoint()
    assert len(drawing.movement.waypoints) == 3

    # Test delete waypoint
    section._on_delete_waypoint(index=2)
    assert len(drawing.movement.waypoints) == 2


@pytest.mark.constraint("F-DSN-INSPECTOR-005-C-003", hash="558cd")
def test_ellipse_movement_section_refresh(qtbot) -> None:
    """Verify EllipseMovementSection populates numeric spinboxes."""
    context = DocumentContext()
    drawing = MovingImageDrawingModel(
        id="bat_prop",
        image="bat.png",
        drawbox=BoundingBox(bottom_left=Point(x=10, y=10), top_right=Point(x=50, y=50)),
        movement=EllipseMovementConfig(
            center=Point(x=250.0, y=180.0),
            radius_x=90.0,
            radius_y=45.0,
            render_y_offset=30.0,
            render_y_offset_random=10.0,
        ),
    )
    context.scene.scenery.drawings = [drawing]

    section = EllipseMovementSection(
        drawing_id="bat_prop",
        context=context,
    )

    assert section._center_x_spin.value() == 250
    assert section._center_y_spin.value() == 180
    assert section._radius_x_spin.value() == 90.0
    assert section._radius_y_spin.value() == 45.0
    assert section._altitude_spin.value() == 30.0
    assert section._drift_spin.value() == 10.0

    # Test center change
    section._on_center_changed(x=260, y=None)
    assert drawing.movement.center.x == 260.0

    # Test radii change
    section._on_radii_changed(rx=100.0, ry=50.0)
    assert drawing.movement.radius_x == 100.0
    assert drawing.movement.radius_y == 50.0

    # Test altitude change
    section._on_altitude_changed(value=40.0)
    assert drawing.movement.render_y_offset == 40.0

    # Test drift change
    section._on_drift_changed(value=15.0)
    assert drawing.movement.render_y_offset_random == 15.0


def test_stationary_movement_section_refresh_and_commit(qtbot) -> None:
    """Verify StationaryMovementSection populates fields and persists values."""
    context = DocumentContext()
    drawing = MovingImageDrawingModel(
        id="smoke_prop",
        image="smoke.png",
        drawbox=BoundingBox(bottom_left=Point(x=10, y=10), top_right=Point(x=50, y=50)),
        movement=StationaryMovementConfig(
            position=Point(x=275.0, y=310.0),
            action="smoke_loop",
            fps=5.0,
        ),
    )
    context.scene.scenery.drawings = [drawing]

    section = StationaryMovementSection(
        drawing_id="smoke_prop",
        context=context,
    )

    assert section._x_spin.value() == 275
    assert section._y_spin.value() == 310
    assert section._action_edit.text() == "smoke_loop"
    assert section._fps_spin.value() == 5.0

    # Modify position, action, and FPS
    section._x_spin.setValue(290)
    section._y_spin.setValue(320)
    section._action_edit.setText("idle")
    section._fps_spin.setValue(8.0)
    section._on_values_committed()

    assert drawing.movement.position == Point(x=290.0, y=320.0)
    assert drawing.movement.action == "idle"
    assert drawing.movement.fps == 8.0
    assert context.is_dirty is True
