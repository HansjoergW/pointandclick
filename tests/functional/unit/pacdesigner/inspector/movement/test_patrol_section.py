"""Unit tests for PatrolMovementSection."""

from pacdesigner.inspector.movement.patrol_section import PatrolMovementSection
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.geometry import BoundingBox, Point
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel


def test_patrol_movement_section_refresh(qapp: object) -> None:
    """Verify PatrolMovementSection populates controls and reflects waypoints via CoordinateListWidget."""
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
    assert len(section.coordinate_list._row_widgets) == 2

    # Mode change
    section._on_mode_changed(mode="pingpong")
    assert drawing.movement.mode == "pingpong"

    # Add waypoint via coordinate list button
    section.coordinate_list._add_btn.click()
    assert len(drawing.movement.waypoints) == 3

    # Delete waypoint via coordinate list button
    section.coordinate_list._del_buttons[2].click()
    assert len(drawing.movement.waypoints) == 2

