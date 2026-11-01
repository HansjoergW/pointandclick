"""Unit tests for PlayerInspector."""

from pathlib import Path

import pytest
from PySide6.QtWidgets import QApplication

from pacdesigner.inspector.player.player_inspector import PlayerInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.models import PerspectiveScalingModel


@pytest.mark.feature("F-DSN-INSPECTOR-009", hash="33e14")
@pytest.mark.constraint("F-DSN-INSPECTOR-009-C-001", hash="c1022")
def test_player_inspector_refresh(tmp_path: Path, qapp: QApplication) -> None:
    """Test PlayerInspector populates start coordinates and perspective scaling."""
    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)
    context.scene.player.start_point = Point(x=320.0, y=140.0)
    context.scene.player.initial_action = "idle"
    context.scene.player.perspective_scaling = PerspectiveScalingModel(
        y_near=50.0, scale_near=1.2, y_far=350.0, scale_far=0.6
    )

    inspector = PlayerInspector(context=context)
    assert abs(inspector._x_spin.value() - 320.0) < 0.01
    assert abs(inspector._y_spin.value() - 140.0) < 0.01
    assert inspector._action_combo.currentText() == "idle"
    assert inspector._scaling_box.isChecked()
    assert abs(inspector._scale_near_spin.value() - 1.2) < 0.01
