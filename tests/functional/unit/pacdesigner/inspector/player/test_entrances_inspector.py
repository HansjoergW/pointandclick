"""Unit tests for EntrancesInspector."""

from pathlib import Path

from PySide6.QtWidgets import QApplication

from pacdesigner.inspector.player.entrances_inspector import EntrancesInspector
from pacdesigner.state.document_context import DocumentContext
from pacframework.core.interactions.models import EntranceModel
from pacframework.core.navigation.geometry import Point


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
