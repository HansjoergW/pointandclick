"""Unit tests for PlayerInspector."""

from pathlib import Path

import pytest
from PySide6.QtWidgets import QApplication, QDoubleSpinBox, QSpinBox

from pacdesigner.inspector.player.player_inspector import PlayerInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.drawings import PerspectiveScalingModel


@pytest.mark.feature("F-DSN-INSPECTOR-009", hash="47946")
@pytest.mark.constraint("F-DSN-INSPECTOR-009-C-001", hash="c1022")
def test_player_inspector_refresh(tmp_path: Path, qapp: QApplication) -> None:
    """Test PlayerInspector populates start coordinates and custom perspective scaling."""
    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)
    context.scene.player.start_point = PixelPoint(x=320, y=140)
    context.scene.player.initial_action = "idle"
    context.scene.player.perspective_scaling = PerspectiveScalingModel(
        y_near=50, scale_near=1.2, y_far=350, scale_far=0.6
    )

    inspector = PlayerInspector(context=context)
    assert isinstance(inspector._x_spin, QSpinBox)
    assert isinstance(inspector._y_spin, QSpinBox)
    assert isinstance(inspector._y_near_spin, QSpinBox)
    assert isinstance(inspector._y_far_spin, QSpinBox)
    assert isinstance(inspector._scale_near_spin, QDoubleSpinBox)
    assert isinstance(inspector._scale_far_spin, QDoubleSpinBox)
    assert inspector._x_spin.value() == 320
    assert inspector._y_spin.value() == 140
    assert inspector._action_combo.currentText() == "idle"
    assert inspector._perspective_mode_combo.currentData() == "custom"
    assert inspector._y_near_spin.isEnabled() is True
    assert abs(inspector._scale_near_spin.value() - 1.2) < 0.01


@pytest.mark.constraint("F-DSN-INSPECTOR-009-C-004", hash="87759")
def test_player_inspector_three_mode_perspective_and_info_notice(qapp: QApplication) -> None:
    """PlayerInspector supports Inherit / Custom Override / Disabled modes with info notices and undo."""
    _ = qapp
    context = DocumentContext()
    context.scene.scenery.perspective_scaling = PerspectiveScalingModel(
        y_near=100, scale_near=1.5, y_far=400, scale_far=0.6
    )
    inspector = PlayerInspector(context=context)

    # Default mode: Inherit (Scene Default)
    assert inspector._perspective_mode_combo.currentData() == "inherit"
    assert inspector._y_near_spin.isEnabled() is False
    assert inspector._y_near_spin.value() == 100
    assert "Inheriting scene perspective" in inspector._perspective_info_label.text()
    assert not inspector._perspective_info_label.isHidden()

    # Switch to Custom Override -> shows override info notice
    custom_idx = inspector._perspective_mode_combo.findData("custom")
    inspector._perspective_mode_combo.setCurrentIndex(custom_idx)
    assert context.scene.player.perspective_scaling is not None
    assert context.scene.player.is_inheriting_perspective is True
    assert inspector._y_near_spin.isEnabled() is True
    assert "Overrides scene global" in inspector._perspective_info_label.text()
    assert not inspector._perspective_info_label.isHidden()
    assert context.undo_stack.count() == 1

    # Two-tier spinner dispatch: valueChanged previews without pushing undo; editingFinished commits once
    inspector._y_near_spin.setValue(120)
    assert context.scene.player.perspective_scaling.y_near == 120
    assert context.undo_stack.count() == 1
    inspector._y_near_spin.editingFinished.emit()
    assert context.undo_stack.count() == 2
    # No-op re-commit does not push a duplicate command
    inspector._y_near_spin.editingFinished.emit()
    assert context.undo_stack.count() == 2
    context.undo_stack.undo()
    inspector.refresh()
    assert context.scene.player.perspective_scaling.y_near == 100

    # Switch to Disabled -> clears perspective_scaling and sets is_inheriting_perspective=False
    disabled_idx = inspector._perspective_mode_combo.findData("disabled")
    inspector._perspective_mode_combo.setCurrentIndex(disabled_idx)
    assert context.scene.player.perspective_scaling is None
    assert context.scene.player.is_inheriting_perspective is False
    assert inspector._y_near_spin.isEnabled() is False
    assert "disabled" in inspector._perspective_info_label.text().lower()
    assert not inspector._perspective_info_label.isHidden()

    # Undo restores Custom Override
    context.undo_stack.undo()
    inspector.refresh()
    assert context.scene.player.perspective_scaling is not None
    assert inspector._perspective_mode_combo.currentData() == "custom"

    # Undo again restores Inherit
    context.undo_stack.undo()
    inspector.refresh()
    assert context.scene.player.perspective_scaling is None
    assert context.scene.player.is_inheriting_perspective is True
    assert inspector._perspective_mode_combo.currentData() == "inherit"


@pytest.mark.constraint("F-DSN-INSPECTOR-009-C-005", hash="379ce")
def test_player_inspector_draw_shadow_checkbox_and_undo_redo(qapp: object) -> None:
    """Verify PlayerInspector Render drop shadow checkbox defaults False and supports atomic undo/redo."""
    context = DocumentContext()
    inspector = PlayerInspector(context=context)

    assert context.scene.player.draw_shadow is False
    assert inspector._draw_shadow_chk.text() == "Render drop shadow"
    assert inspector._draw_shadow_chk.isChecked() is False
    assert context.undo_stack.count() == 0

    inspector._draw_shadow_chk.setChecked(True)
    assert context.scene.player.draw_shadow is True
    assert context.undo_stack.count() == 1

    context.undo_stack.undo()
    inspector.refresh()
    assert context.scene.player.draw_shadow is False
    assert inspector._draw_shadow_chk.isChecked() is False
    assert context.undo_stack.count() == 1

    context.undo_stack.redo()
    inspector.refresh()
    assert context.scene.player.draw_shadow is True
    assert inspector._draw_shadow_chk.isChecked() is True
    assert context.undo_stack.count() == 1


@pytest.mark.constraint("F-DSN-INSPECTOR-009-C-006", hash="2c2fd")
def test_player_inspector_anchor_offset_y_and_elevation_undo_redo(qapp: object) -> None:
    """Verify PlayerInspector anchor_offset_y and elevation spinboxes use two-tier preview and atomic undo/redo."""
    context = DocumentContext()
    inspector = PlayerInspector(context=context)

    assert context.scene.player.anchor_offset_y == 0
    assert context.scene.player.elevation == 0
    assert inspector._anchor_offset_y_spin.value() == 0
    assert inspector._elevation_spin.value() == 0
    assert context.undo_stack.count() == 0

    # Live preview via valueChanged without pushing to undo stack
    inspector._anchor_offset_y_spin.setValue(10)
    assert context.scene.player.anchor_offset_y == 10
    assert context.undo_stack.count() == 0

    inspector._anchor_offset_y_spin.editingFinished.emit()
    assert context.undo_stack.count() == 1
    assert context.scene.player.anchor_offset_y == 10

    context.undo_stack.undo()
    inspector.refresh()
    assert context.scene.player.anchor_offset_y == 0
    assert inspector._anchor_offset_y_spin.value() == 0

    # Elevation preview + commit + undo/redo
    inspector._elevation_spin.setValue(35)
    assert context.scene.player.elevation == 35
    inspector._elevation_spin.editingFinished.emit()
    assert context.scene.player.elevation == 35
    assert context.undo_stack.count() == 1

    context.undo_stack.undo()
    inspector.refresh()
    assert context.scene.player.elevation == 0
    assert inspector._elevation_spin.value() == 0

    context.undo_stack.redo()
    inspector.refresh()
    assert context.scene.player.elevation == 35
    assert inspector._elevation_spin.value() == 35
