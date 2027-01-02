"""Unit tests for EllipseMovementSection integer pixel controls and undoable commands."""

from PySide6.QtWidgets import QSpinBox

from pacdesigner.inspector.movement.ellipse_section import EllipseMovementSection
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelBoundingBox, PixelPoint
from pacframework.rendering.drawables.moving_image import MovingImageDrawingModel


def _create_ellipse_context() -> tuple[DocumentContext, MovingImageDrawingModel]:
    ctx = DocumentContext()
    drawing = MovingImageDrawingModel(
        id="owl_prop",
        image="owl.png",
        drawbox=PixelBoundingBox(bottom_left=PixelPoint(x=0, y=0), top_right=PixelPoint(x=32, y=32)),
        elevation=25,
        movement=EllipseMovementConfig(
            center=PixelPoint(x=200, y=150),
            radius_x=80,
            radius_y=40,
            elevation_drift=10,
        ),
    )
    ctx.scene.scenery.drawings = [drawing]
    return ctx, drawing


def test_ellipse_section_uses_integer_spinboxes(qapp: object) -> None:
    """Verify all discrete pixel ellipse parameters use QSpinBox controls."""
    ctx, _ = _create_ellipse_context()
    section = EllipseMovementSection(drawing_id="owl_prop", context=ctx)

    for spin in (
        section._center_x_spin,
        section._center_y_spin,
        section._radius_x_spin,
        section._radius_y_spin,
        section._drift_spin,
    ):
        assert isinstance(spin, QSpinBox)

    assert section._center_x_spin.value() == 200
    assert section._center_y_spin.value() == 150
    assert section._radius_x_spin.value() == 80
    assert section._radius_y_spin.value() == 40
    assert section._drift_spin.value() == 10


def test_ellipse_section_mutations_and_undo(qapp: object) -> None:
    """Verify center, radii, and elevation_drift edits update integer fields and support Undo."""
    ctx, drawing = _create_ellipse_context()
    section = EllipseMovementSection(drawing_id="owl_prop", context=ctx)

    section._center_x_spin.setValue(240)
    section._center_x_spin.editingFinished.emit()
    assert isinstance(drawing.movement, EllipseMovementConfig)
    assert drawing.movement.center == PixelPoint(x=240, y=150)

    section._radius_x_spin.setValue(110)
    section._radius_x_spin.editingFinished.emit()
    section._radius_y_spin.setValue(55)
    section._radius_y_spin.editingFinished.emit()
    assert drawing.movement.radius_x == 110
    assert drawing.movement.radius_y == 55

    section._drift_spin.setValue(18)
    section._drift_spin.editingFinished.emit()
    assert drawing.movement.elevation_drift == 18

    ctx.undo_stack.undo()
    assert drawing.movement.elevation_drift == 10


def test_ellipse_section_spinboxes_defer_commit_to_editing_finished(qapp: object) -> None:
    """Reproduce TASK-320: ellipse spinboxes disable keyboardTracking and commit on editingFinished."""
    ctx, _ = _create_ellipse_context()
    section = EllipseMovementSection(drawing_id="owl_prop", context=ctx)

    assert section._center_x_spin.keyboardTracking() is False
    section._center_x_spin.setValue(260)
    assert ctx.undo_stack.count() == 0
    section._center_x_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1


def test_ellipse_section_live_preview_and_atomic_undo(qapp: object) -> None:
    """Verify ellipse center, radii, and drift emit live preview on valueChanged and preserve origin on undo."""
    ctx, drawing = _create_ellipse_context()
    section = EllipseMovementSection(drawing_id="owl_prop", context=ctx)
    changed: list[str] = []
    ctx.drawing_changed.connect(changed.append)

    section._center_x_spin.setValue(275)
    assert isinstance(drawing.movement, EllipseMovementConfig)
    assert drawing.movement.center.x == 275
    assert "owl_prop" in changed
    assert ctx.undo_stack.count() == 0

    section._center_x_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1
    ctx.undo_stack.undo()
    assert drawing.movement.center.x == 200

    section._radius_x_spin.setValue(130)
    assert drawing.movement.radius_x == 130
    section._radius_x_spin.editingFinished.emit()
    ctx.undo_stack.undo()
    assert drawing.movement.radius_x == 80

    section._drift_spin.setValue(22)
    assert drawing.movement.elevation_drift == 22
    section._drift_spin.editingFinished.emit()
    ctx.undo_stack.undo()
    assert drawing.movement.elevation_drift == 10
