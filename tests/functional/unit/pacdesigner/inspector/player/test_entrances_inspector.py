"""Unit tests for EntrancesInspector."""

from pathlib import Path

import pytest
from PySide6.QtWidgets import QApplication

from pacdesigner.inspector.player.entrances_inspector import EntrancesInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import EntranceModel
from pacframework.core.navigation.geometry import Point


@pytest.mark.feature("F-DSN-INSPECTOR-009", hash="47946")
@pytest.mark.constraint("F-DSN-INSPECTOR-009-C-002", hash="bdafb")
def test_entrances_inspector_table(tmp_path: Path, qapp: QApplication) -> None:
    """Test EntrancesInspector populates table rows matching scene entrances."""
    context = DocumentContext()
    context.set_project_root(project_root=tmp_path)
    context.scene.player.entrances = {
        "door_north": EntranceModel(position=Point(x=100.0, y=200.0), direction="down"),
        "door_south": EntranceModel(position=Point(x=300.0, y=50.0), direction="up"),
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

    from pacframework.core.interactions.models import EntranceModel
    from pacframework.core.navigation.geometry import Point

    context = DocumentContext()
    context.scene.player.entrances = {
        "door_1": EntranceModel(position=Point(x=50.0, y=50.0), direction="left"),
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
