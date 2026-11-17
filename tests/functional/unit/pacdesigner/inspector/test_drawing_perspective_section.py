"""Unit tests for DrawingPerspectiveSection in pacdesigner."""

import pytest
from PySide6.QtWidgets import QApplication

from pacdesigner.inspector.drawing_perspective_section import DrawingPerspectiveSection
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.models import PerspectiveScalingModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel


@pytest.mark.spec("F-DSN-INSPECTOR-011-C-001")
def test_drawing_perspective_section_initialization(qapp: QApplication) -> None:
    """Test that DrawingPerspectiveSection initializes and toggles scaling correctly."""
    context = DocumentContext()
    drawing = AnimatedSpriteDrawingModel(
        id="rat",
        image="assets/sprites/animals/rat.yaml",
        movement=StationaryMovementConfig(position=Point(x=100.0, y=100.0)),
        perspective_scaling=PerspectiveScalingModel(
            y_near=65.0,
            scale_near=0.6,
            y_far=110.0,
            scale_far=0.1,
        ),
    )
    context.scene.scenery.drawings.append(drawing)

    section = DrawingPerspectiveSection(context=context)
    section.set_drawing(drawing_id="rat")

    assert section._group_box.isChecked() is True
    assert section._y_near_spin.value() == 65.0
    assert section._scale_near_spin.value() == 0.6
    assert section._y_far_spin.value() == 110.0
    assert section._scale_far_spin.value() == 0.1


def test_drawing_perspective_section_toggle_and_undo(qapp: QApplication) -> None:
    """Test toggling perspective scaling pushes an undoable command."""
    context = DocumentContext()
    drawing = AnimatedSpriteDrawingModel(
        id="rat",
        image="assets/sprites/animals/rat.yaml",
        movement=StationaryMovementConfig(position=Point(x=100.0, y=100.0)),
        perspective_scaling=None,
    )
    context.scene.scenery.drawings.append(drawing)

    section = DrawingPerspectiveSection(context=context)
    section.set_drawing(drawing_id="rat")
    assert section._group_box.isChecked() is False

    # Toggle on
    section._group_box.setChecked(True)
    assert drawing.perspective_scaling is not None
    assert drawing.perspective_scaling.y_near == 50.0

    # Undo
    context.undo_stack.undo()
    assert drawing.perspective_scaling is None

    # Redo
    context.undo_stack.redo()
    assert drawing.perspective_scaling is not None


def test_drawing_perspective_section_disconnects_on_delete_later(qapp) -> None:
    """Verify deleteLater() auto-disconnects bound DocumentContext slot."""
    context = DocumentContext()
    section = DrawingPerspectiveSection(context=context)
    section.set_drawing(drawing_id="rat")
    section.deleteLater()
    qapp.processEvents()
    # Emitting after deletion must not raise RuntimeError or invoke deleted widget
    context.drawing_changed.emit("rat")
