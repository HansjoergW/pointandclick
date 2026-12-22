"""Unit tests for EnvironmentInspector."""

from pathlib import Path

import pytest
from PySide6.QtWidgets import QApplication

from pacdesigner.inspector.environment.environment_inspector import EnvironmentInspector
from pacdesigner.state.document_context import DocumentContext


@pytest.mark.feature("F-DSN-INSPECTOR-008", hash="b391b")
@pytest.mark.constraint("F-DSN-INSPECTOR-008-C-001", hash="8ce9a")
def test_environment_inspector_refresh(tmp_path: Path, qapp: QApplication) -> None:
    """Test EnvironmentInspector initializes and reflects scene changes."""
    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)
    context.scene.scenery.background_image = "assets/backgrounds/test.png"

    inspector = EnvironmentInspector(context=context, target_layer="background")
    assert inspector._path_edit.text() == "assets/backgrounds/test.png"

    fg_inspector = EnvironmentInspector(context=context, target_layer="foreground")
    assert fg_inspector._path_edit.text() == "(None)"


@pytest.mark.constraint("F-DSN-INSPECTOR-012-C-003", hash="b7fb4")
def test_environment_inspector_omits_world_bounds_controls(qapp: QApplication) -> None:
    """EnvironmentInspector for Background/Foreground no longer duplicates world_bounds spinboxes."""
    from PySide6.QtWidgets import QSpinBox

    _ = qapp
    ctx = DocumentContext()
    bg_inspector = EnvironmentInspector(context=ctx, target_layer="background")
    fg_inspector = EnvironmentInspector(context=ctx, target_layer="foreground")
    assert bg_inspector.findChildren(QSpinBox) == []
    assert fg_inspector.findChildren(QSpinBox) == []
