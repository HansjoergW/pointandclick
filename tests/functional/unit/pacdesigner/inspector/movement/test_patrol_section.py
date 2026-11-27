"""Unit tests for PatrolMovementSection."""

from pacdesigner.inspector.movement.patrol_section import PatrolMovementSection
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel


def test_patrol_movement_section_refresh(qapp: object) -> None:
    """Verify PatrolMovementSection populates controls and reflects waypoints via CoordinateListWidget."""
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

    # Mode change
    section._on_mode_changed(mode="pingpong")
    assert drawing.movement.mode == "pingpong"

    # Add waypoint via coordinate list button
    section.coordinate_list._add_btn.click()
    assert len(drawing.movement.waypoints) == 3

    # Delete waypoint via coordinate list button
    section.coordinate_list._del_buttons[2].click()
    assert len(drawing.movement.waypoints) == 2
