"""Unit tests for LayerInspector."""

import pytest
from PySide6.QtCore import QCoreApplication

from pacdesigner.inspector.layer_inspector import LayerInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.scene.models import SceneryLayerModel


@pytest.mark.spec("F-DSN-INSPECTOR-012-C-002")
@pytest.mark.spec("F-DSN-INSPECTOR-012-C-002")
def test_layer_inspector_edits_and_undo(qapp: QCoreApplication) -> None:
    """LayerInspector displays layer properties and pushes undoable commands."""
    ctx = DocumentContext()
    ctx.scene.scenery.layers = [
        SceneryLayerModel(id="sky", image="assets/backgrounds/sky.png", z_index=-20, scroll_factor_x=0.2)
    ]
    inspector = LayerInspector(layer_id="sky", context=ctx)

    assert inspector._image_edit.text() == "assets/backgrounds/sky.png"
    assert inspector._z_index_spin.value() == -20
    assert inspector._scroll_x_spin.value() == pytest.approx(0.2)

    inspector._z_index_spin.setValue(-5)
    inspector._z_index_spin.editingFinished.emit()
    assert ctx.scene.scenery.layers[0].z_index == -5

    inspector._repeat_x_chk.setChecked(True)
    assert ctx.scene.scenery.layers[0].repeat_x is True

    ctx.undo_stack.undo()
    assert ctx.scene.scenery.layers[0].repeat_x is False
    ctx.undo_stack.undo()
    assert ctx.scene.scenery.layers[0].z_index == -20


@pytest.mark.constraint("F-DSN-INSPECTOR-012-C-005", hash="17a2f")
def test_layer_inspector_scale_controls_keep_aspect_ratio_and_atomic_undo(qapp: QCoreApplication) -> None:
    """LayerInspector Scale X/Y use two-tier dispatch, preserve ratio when locked, and commit atomically."""
    _ = qapp
    ctx = DocumentContext()
    ctx.scene.scenery.layers = [
        SceneryLayerModel(id="clouds", image="assets/backgrounds/clouds.png", z_index=-15, scale_x=1.0, scale_y=1.0)
    ]
    inspector = LayerInspector(layer_id="clouds", context=ctx)

    # Uniform scale -> Keep Aspect Ratio checked by default
    assert inspector._keep_aspect_chk.isChecked() is True
    assert inspector._scale_x_spin.value() == pytest.approx(1.0)
    assert inspector._scale_y_spin.value() == pytest.approx(1.0)

    # Live preview with Keep Aspect Ratio locked updates Scale Y proportionally without pushing undo
    inspector._scale_x_spin.setValue(2.0)
    assert inspector._scale_y_spin.value() == pytest.approx(2.0)
    assert ctx.scene.scenery.layers[0].scale_x == pytest.approx(2.0)
    assert ctx.scene.scenery.layers[0].scale_y == pytest.approx(2.0)
    assert ctx.undo_stack.count() == 0

    # Commit via editingFinished pushes a single atomic undo command
    inspector._scale_x_spin.editingFinished.emit()
    assert ctx.undo_stack.count() == 1
    assert ctx.scene.scenery.layers[0].scale_x == pytest.approx(2.0)
    assert ctx.scene.scenery.layers[0].scale_y == pytest.approx(2.0)

    # Single undo restores both axes to 1.0
    ctx.undo_stack.undo()
    assert ctx.scene.scenery.layers[0].scale_x == pytest.approx(1.0)
    assert ctx.scene.scenery.layers[0].scale_y == pytest.approx(1.0)


@pytest.mark.constraint("F-DSN-INSPECTOR-012-C-005", hash="17a2f")
def test_layer_inspector_non_uniform_scale_and_ratio_preservation_with_clamping(qapp: QCoreApplication) -> None:
    """Non-uniform scale starts unlocked; re-checking Keep Aspect Ratio preserves active ratio and clamps."""
    _ = qapp
    ctx = DocumentContext()
    ctx.scene.scenery.layers = [
        SceneryLayerModel(id="hills", image="assets/backgrounds/hills.png", z_index=-10, scale_x=2.0, scale_y=1.0)
    ]
    inspector = LayerInspector(layer_id="hills", context=ctx)

    # Non-uniform scale -> Keep Aspect Ratio starts unchecked
    assert inspector._keep_aspect_chk.isChecked() is False

    # Independent axis edit when unlocked
    inspector._scale_x_spin.setValue(4.0)
    inspector._scale_x_spin.editingFinished.emit()
    assert ctx.scene.scenery.layers[0].scale_x == pytest.approx(4.0)
    assert ctx.scene.scenery.layers[0].scale_y == pytest.approx(1.0)

    # Re-check Keep Aspect Ratio -> captures 4:1 ratio; editing Scale Y scales Scale X proportionally
    inspector._keep_aspect_chk.setChecked(True)
    inspector._scale_y_spin.setValue(2.0)
    inspector._scale_y_spin.editingFinished.emit()
    assert ctx.scene.scenery.layers[0].scale_x == pytest.approx(8.0)
    assert ctx.scene.scenery.layers[0].scale_y == pytest.approx(2.0)

    # Clamping at upper bound 100.0 (y=50.0 * 4.0 = 200.0 -> clamped to 100.0)
    inspector._scale_y_spin.setValue(50.0)
    inspector._scale_y_spin.editingFinished.emit()
    assert ctx.scene.scenery.layers[0].scale_x == pytest.approx(100.0)
    assert ctx.scene.scenery.layers[0].scale_y == pytest.approx(50.0)


def test_layer_inspector_spinboxes_manual_editing_and_dual_decimal_separator(qapp: QCoreApplication) -> None:
    """Reproduce TASK-320: spinboxes disable keyboardTracking, accept '.' and ',', allow extra decimals and clearing."""
    from PySide6.QtGui import QValidator

    _ = qapp
    ctx = DocumentContext()
    ctx.scene.scenery.layers = [SceneryLayerModel(id="hills", image="assets/backgrounds/hills.png", z_index=-10)]
    inspector = LayerInspector(layer_id="hills", context=ctx)

    assert inspector._z_index_spin.keyboardTracking() is False
    assert inspector._scale_x_spin.keyboardTracking() is False

    # Dual decimal separator ('.' and ',')
    assert inspector._scale_x_spin.validate("1.25", 4)[0] != QValidator.State.Invalid
    assert inspector._scale_x_spin.validate("1,25", 4)[0] != QValidator.State.Invalid
    assert inspector._scale_x_spin.valueFromText("1,75") == pytest.approx(1.75)
    assert inspector._scale_x_spin.valueFromText("1.75") == pytest.approx(1.75)

    # Extra decimal digits beyond decimals() permitted as intermediate while typing
    assert inspector._scale_x_spin.validate("1.255", 5)[0] == QValidator.State.Intermediate
    # Clearing with Backspace/Delete permitted as intermediate
    assert inspector._scale_x_spin.validate("", 0)[0] == QValidator.State.Intermediate
    assert inspector._z_index_spin.validate("", 0)[0] == QValidator.State.Intermediate
