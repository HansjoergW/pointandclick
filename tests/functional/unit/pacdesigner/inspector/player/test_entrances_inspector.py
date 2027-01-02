"""Unit tests for EntrancesInspector."""

from pathlib import Path

import pytest
from PySide6.QtWidgets import QApplication

from pacdesigner.inspector.player.entrances_inspector import EntrancesInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import EntranceModel
from pacframework.core.navigation.pixel_geometry import PixelPoint


@pytest.mark.feature("F-DSN-INSPECTOR-009", hash="47946")
@pytest.mark.constraint("F-DSN-INSPECTOR-009-C-002", hash="bdafb")
def test_entrances_inspector_table(tmp_path: Path, qapp: QApplication) -> None:
    """Test EntrancesInspector populates table rows matching scene entrances."""
    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)
    context.scene.player.entrances = {
        "door_north": EntranceModel(position=PixelPoint(x=100, y=200), direction="down"),
        "door_south": EntranceModel(position=PixelPoint(x=300, y=50), direction="up"),
    }

    inspector = EntrancesInspector(context=context)
    assert inspector._table.rowCount() == 2
    item = inspector._table.item(0, 0)
    assert item is not None
    assert item.text() == "door_north"


@pytest.mark.feature("F-DSN-INSPECTOR-009", hash="47946")
@pytest.mark.constraint("F-DSN-INSPECTOR-009-C-002", hash="bdafb")
def test_entrances_inspector_add_and_remove(qapp: QApplication) -> None:
    """Verify EntrancesInspector table operations, adding, and removing entrances."""
    from unittest.mock import patch

    context = DocumentContext()
    context.scene.player.entrances = {
        "door_1": EntranceModel(position=PixelPoint(x=50, y=50), direction="left"),
    }
    inspector = EntrancesInspector(context=context)
    with patch("PySide6.QtWidgets.QInputDialog.getText", return_value=("door_2", True)):
        inspector._on_add_entrance()
        assert "door_2" in (context.scene.player.entrances or {})
    item = inspector._table.item(0, 1)
    if item:
        item.setText("100.0")
        inspector._on_cell_changed(row=0, col=1)
    inspector._table.selectRow(0)
    inspector._on_remove_entrance()
    assert context.is_dirty


def test_entrances_inspector_live_preview_and_atomic_undo(qapp: QApplication) -> None:
    """Verify EntrancesInspector X/Y spinboxes emit live preview and preserve pre-preview origin on undo."""
    from PySide6.QtWidgets import QSpinBox

    context = DocumentContext()
    context.scene.player.entrances = {
        "door_1": EntranceModel(position=PixelPoint(x=50, y=60), direction="left"),
    }
    inspector = EntrancesInspector(context=context)
    env_events: list[bool] = []
    context.environment_changed.connect(lambda: env_events.append(True))

    x_spin = inspector._table.cellWidget(0, 1)
    assert isinstance(x_spin, QSpinBox)
    x_spin.setValue(140)
    assert context.scene.player.entrances["door_1"].position == PixelPoint(x=140, y=60)
    assert len(env_events) >= 1
    assert context.undo_stack.count() == 0

    x_spin.editingFinished.emit()
    assert context.undo_stack.count() == 1
    context.undo_stack.undo()
    assert context.scene.player.entrances["door_1"].position == PixelPoint(x=50, y=60)
    context.undo_stack.redo()
    assert context.scene.player.entrances["door_1"].position == PixelPoint(x=140, y=60)
