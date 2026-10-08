"""Unit tests for pacdesigner RunConfigurationDialog."""

import json
from pathlib import Path

from PySide6.QtCore import Qt

from pacdesigner.preview.run_dialog import RunConfigurationDialog
from pacdesigner.state.document_context import DocumentContext
from pacdesigner.state.scene_io import SceneIO
from pacframework.core.interactions.models import EntranceModel
from pacframework.core.navigation.geometry import Point


def test_run_configuration_dialog_defaults(tmp_path: Path, qtbot) -> None:
    """Test default values of RunConfigurationDialog."""
    scene = SceneIO.create_empty_scene(scene_id="scene_courtyard")
    scene.player.entrances = {
        "main_gate": EntranceModel(position=Point(x=100.0, y=200.0)),
    }
    ctx = DocumentContext(scene=scene)
    ctx.set_project_root(project_root=tmp_path)

    dialog = RunConfigurationDialog(context=ctx)
    qtbot.addWidget(dialog)

    config = dialog.get_preview_config()
    assert config.scene_id == "scene_courtyard"
    assert config.entrance_id is None
    assert config.player_facing == "down"
    assert config.inventory == []
    assert config.isolate_scene is True
    assert config.disable_menu is True


def test_run_configuration_dialog_with_items_and_vars(tmp_path: Path, qtbot) -> None:
    """Test dialog populates items from items.json and collects variables."""
    # Write mock items.json
    items_dir = tmp_path / "assets" / "data"
    items_dir.mkdir(parents=True, exist_ok=True)
    items_file = items_dir / "items.json"
    items_file.write_text(
        json.dumps(
            {
                "items": {
                    "key_brass": {"name": "Brass Key"},
                    "journal": {"name": "Old Journal"},
                }
            }
        ),
        encoding="utf-8",
    )

    scene = SceneIO.create_empty_scene(scene_id="scene_crypt")
    ctx = DocumentContext(scene=scene)
    ctx.set_project_root(project_root=tmp_path)

    dialog = RunConfigurationDialog(context=ctx)
    qtbot.addWidget(dialog)

    # Check item count
    assert dialog._item_list.count() == 2

    # Check first item
    item_0 = dialog._item_list.item(0)
    assert item_0 is not None
    item_0.setCheckState(Qt.CheckState.Checked)

    # Add a variable
    dialog._add_variable_row()
    var_name_item = dialog._vars_table.item(0, 0)
    var_val_item = dialog._vars_table.item(0, 1)
    assert var_name_item is not None
    assert var_val_item is not None
    var_name_item.setText("door_open")
    var_val_item.setText("true")

    config = dialog.get_preview_config()
    assert config.inventory == ["key_brass"]
    assert config.narrative_variables == {"door_open": True}
