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
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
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
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=10, y=10), top_right=PixelPoint(x=50, y=50)),
        movement=PatrolMovementConfig(
            waypoints=[PixelPoint(x=100, y=200), PixelPoint(x=300, y=400)],
            mode="loop",
        ),
    )
    context.scene.scenery.drawings = [drawing]

    section = PatrolMovementSection(
        drawing_id="patrol_npc",
        context=context,
    )

    assert section._mode_combo.currentText() == "loop"
    assert len(section.coordinate_list._row_widgets) == 2

    # Test mode change
    section._on_mode_changed(mode="pingpong")
    assert drawing.movement.mode == "pingpong"

    # Test add waypoint via coordinate list
    section.coordinate_list._add_btn.click()
    assert len(drawing.movement.waypoints) == 3

    # Test delete waypoint via coordinate list
    section.coordinate_list._del_buttons[2].click()
    assert len(drawing.movement.waypoints) == 2


@pytest.mark.constraint("F-DSN-INSPECTOR-005-C-003", hash="558cd")
def test_ellipse_movement_section_refresh(qtbot) -> None:
    """Verify EllipseMovementSection populates numeric spinboxes."""
    context = DocumentContext()
    drawing = MovingImageDrawingModel(
        id="bat_prop",
        image="bat.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=10, y=10), top_right=PixelPoint(x=50, y=50)),
        movement=EllipseMovementConfig(
            center=PixelPoint(x=250, y=180),
            radius_x=90,
            radius_y=45,
            render_y_offset=30,
            render_y_offset_random=10,
        ),
    )
    context.scene.scenery.drawings = [drawing]

    section = EllipseMovementSection(
        drawing_id="bat_prop",
        context=context,
    )

    assert section._center_x_spin.value() == 250
    assert section._center_y_spin.value() == 180
    assert section._radius_x_spin.value() == 90
    assert section._radius_y_spin.value() == 45
    assert section._altitude_spin.value() == 30
    assert section._drift_spin.value() == 10

    # Test center change
    section._on_center_changed(x=260, y=None)
    assert drawing.movement.center.x == 260

    # Test radii change
    section._on_radii_changed(rx=100, ry=50)
    assert drawing.movement.radius_x == 100
    assert drawing.movement.radius_y == 50

    # Test altitude change
    section._on_altitude_changed(value=40)
    assert drawing.movement.render_y_offset == 40

    # Test drift change
    section._on_drift_changed(value=15)
    assert drawing.movement.render_y_offset_random == 15


def test_stationary_movement_section_refresh_and_commit(qtbot) -> None:
    """Verify StationaryMovementSection populates fields and persists values."""
    context = DocumentContext()
    drawing = MovingImageDrawingModel(
        id="smoke_prop",
        image="smoke.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=10, y=10), top_right=PixelPoint(x=50, y=50)),
        movement=StationaryMovementConfig(
            position=PixelPoint(x=275, y=310),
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

    assert drawing.movement.position == PixelPoint(x=290, y=320)
    assert drawing.movement.action == "idle"
    assert drawing.movement.fps == 8.0
    assert context.is_dirty is True
