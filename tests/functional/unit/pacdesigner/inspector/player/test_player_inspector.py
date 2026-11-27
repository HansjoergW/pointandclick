"""Unit tests for PlayerInspector."""

from pathlib import Path

import pytest
from PySide6.QtWidgets import QApplication, QDoubleSpinBox, QSpinBox

from pacdesigner.inspector.player.player_inspector import PlayerInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.models import PerspectiveScalingModel


@pytest.mark.feature("F-DSN-INSPECTOR-009", hash="47946")
@pytest.mark.constraint("F-DSN-INSPECTOR-009-C-001", hash="c1022")
def test_player_inspector_refresh(tmp_path: Path, qapp: QApplication) -> None:
    """Test PlayerInspector populates start coordinates and perspective scaling."""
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
    assert inspector._scaling_box.isChecked()
    assert abs(inspector._scale_near_spin.value() - 1.2) < 0.01
