"""Unit tests for DrawingPerspectiveSection in pacdesigner."""

import pytest
from PySide6.QtWidgets import QApplication, QDoubleSpinBox, QSpinBox

from pacdesigner.inspector.drawing_perspective_section import DrawingPerspectiveSection
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.drawings import PerspectiveScalingModel
from pacframework.rendering.drawables.animated_sprite import AnimatedSpriteDrawingModel


@pytest.mark.spec("F-DSN-INSPECTOR-011-C-001")
def test_drawing_perspective_section_initialization(qapp: QApplication) -> None:
    """Test that DrawingPerspectiveSection initializes custom scaling correctly."""
    _ = qapp
    context = DocumentContext()
    drawing = AnimatedSpriteDrawingModel(
        id="rat",
        image="assets/sprites/animals/rat.yaml",
        movement=StationaryMovementConfig(position=PixelPoint(x=100, y=100)),
        perspective_scaling=PerspectiveScalingModel(
            y_near=65,
            scale_near=0.6,
            y_far=110,
            scale_far=0.1,
        ),
    )
    context.scene.scenery.drawings.append(drawing)

    section = DrawingPerspectiveSection(context=context)
    section.set_drawing(drawing_id="rat")

    assert section._mode_combo.currentData() == "custom"
    assert isinstance(section._y_near_spin, QSpinBox)
    assert isinstance(section._y_far_spin, QSpinBox)
    assert isinstance(section._scale_near_spin, QDoubleSpinBox)
    assert isinstance(section._scale_far_spin, QDoubleSpinBox)
    assert section._y_near_spin.value() == 65
    assert section._scale_near_spin.value() == 0.6
    assert section._y_far_spin.value() == 110
    assert section._scale_far_spin.value() == 0.1


@pytest.mark.constraint("F-DSN-INSPECTOR-011-C-003", hash="77c3f")
def test_drawing_perspective_section_three_modes_notice_and_undo(qapp: QApplication) -> None:
    """Test 3-mode selector (Inherit / Custom / Disabled), info notices, two-tier commit, and undo."""
    _ = qapp
    context = DocumentContext()
    context.scene.scenery.perspective_scaling = PerspectiveScalingModel(
        y_near=100, scale_near=1.5, y_far=350, scale_far=0.6
    )
    drawing = AnimatedSpriteDrawingModel(
        id="rat",
        image="assets/sprites/animals/rat.yaml",
        movement=StationaryMovementConfig(position=PixelPoint(x=100, y=100)),
        perspective_scaling=None,
    )
    context.scene.scenery.drawings.append(drawing)

    section = DrawingPerspectiveSection(context=context)
    section.set_drawing(drawing_id="rat")
    assert section._mode_combo.currentData() == "inherit"
    assert section._y_near_spin.isEnabled() is False
    assert section._y_near_spin.value() == 100
    assert "Inheriting scene perspective" in section._info_label.text()
    assert not section._info_label.isHidden()

    # Switch to Custom Override -> seeds from scene perspective & displays override notice
    section._mode_combo.setCurrentIndex(section._mode_combo.findData("custom"))
    assert drawing.perspective_scaling is not None
    assert drawing.perspective_scaling.y_near == 100
    assert "Overrides scene global" in section._info_label.text()
    assert not section._info_label.isHidden()
    assert context.undo_stack.count() == 1

    # Two-tier spinner dispatch: valueChanged previews, editingFinished commits
    section._y_near_spin.setValue(80)
    assert drawing.perspective_scaling.y_near == 80
    assert context.undo_stack.count() == 1
    section._y_near_spin.editingFinished.emit()
    assert context.undo_stack.count() == 2

    # Switch to Disabled -> clears perspective_scaling & sets is_inheriting_perspective=False
    section._mode_combo.setCurrentIndex(section._mode_combo.findData("disabled"))
    assert drawing.perspective_scaling is None
    assert drawing.is_inheriting_perspective is False
    assert "disabled" in section._info_label.text().lower()
    assert not section._info_label.isHidden()

    # Undo restores custom scaling
    context.undo_stack.undo()
    assert drawing.perspective_scaling is not None
    assert drawing.perspective_scaling.y_near == 80
    assert drawing.is_inheriting_perspective is True

    # Redo restores disabled
    context.undo_stack.redo()
    assert drawing.perspective_scaling is None
    assert drawing.is_inheriting_perspective is False


def test_drawing_perspective_section_disconnects_on_delete_later(qapp: QApplication) -> None:
    """Verify deleteLater() auto-disconnects bound DocumentContext slots."""
    context = DocumentContext()
    section = DrawingPerspectiveSection(context=context)
    section.set_drawing(drawing_id="rat")
    section.deleteLater()
    qapp.processEvents()
    # Emitting after deletion must not raise RuntimeError or invoke deleted widget
    context.drawing_changed.emit("rat")
    context.environment_changed.emit()
