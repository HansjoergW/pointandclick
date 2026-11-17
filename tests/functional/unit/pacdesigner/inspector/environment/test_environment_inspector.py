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


@pytest.mark.spec("F-DSN-INSPECTOR-012-C-001")
def test_environment_inspector_world_bounds_spinboxes(qapp: object) -> None:
    """Verify world bounds width/height spinboxes update SceneModel via UpdateWorldBoundsCommand."""
    from pacdesigner.inspector.environment.environment_inspector import EnvironmentInspector
    from pacdesigner.state.document_context import DocumentContext

    ctx = DocumentContext()
    inspector = EnvironmentInspector(context=ctx)
    inspector.refresh()
    inspector._wb_width_spin.setValue(2560)
    inspector._wb_width_spin.editingFinished.emit()
    assert ctx.scene.scenery.world_bounds is not None
    assert ctx.scene.scenery.world_bounds.width == 2560
