"""Unit tests for pacdesigner RunConfigurationDialog."""

import json
from pathlib import Path

import pytest
from PySide6.QtCore import Qt

from pacdesigner.preview.run_dialog import RunConfigurationDialog
from pacdesigner.state.document_context import DocumentContext
from pacdesigner.state.scene_io import SceneIO
from pacframework.core.interactions.models import EntranceModel
from pacframework.core.navigation.pixel_geometry import PixelPoint


@pytest.mark.feature("F-DSN-PREVIEW-RUNNER-005", hash="2c069")
@pytest.mark.constraint("F-DSN-PREVIEW-RUNNER-005-C-001", hash="8de6e")
def test_run_configuration_dialog_defaults(tmp_path: Path, qtbot) -> None:
    """Test default values of RunConfigurationDialog."""
    scene = SceneIO.create_empty_scene(scene_id="scene_courtyard")
    scene.player.entrances = {
        "main_gate": EntranceModel(position=PixelPoint(x=100, y=200)),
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


@pytest.mark.constraint("F-DSN-PREVIEW-RUNNER-005-C-002", hash="c4a35")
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
    assert var_name_item is not None
    var_name_item.setText("door_open")
    cell_widget = dialog._vars_table.cellWidget(0, 1)
    assert cell_widget is not None
    cell_widget.setChecked(True)

    config = dialog.get_preview_config()
    assert config.inventory == ["key_brass"]
    # Verify narrative variable duality: has_key_brass is True, has_journal is False, door_open is True
    assert config.narrative_variables["has_key_brass"] is True
    assert config.narrative_variables["has_journal"] is False
    assert config.narrative_variables["door_open"] is True


def test_run_configuration_dialog_persistence_and_spawn(tmp_path: Path, qtbot) -> None:
    """Test dialog restores pre-existing configuration and resolves spawn coordinates."""
    from pacdesigner.preview.models import PreviewConfigModel

    scene = SceneIO.create_empty_scene(scene_id="scene_hall")
    scene.player.start_point = PixelPoint(x=350, y=85)
    scene.player.entrances = {
        "side_door": EntranceModel(position=PixelPoint(x=120, y=70)),
    }
    ctx = DocumentContext(scene=scene)
    ctx.set_project_root(project_root=tmp_path)

    # 1. Test default spawn resolution without entrance
    dialog_default = RunConfigurationDialog(context=ctx)
    qtbot.addWidget(dialog_default)
    config_default = dialog_default.get_preview_config()
    assert config_default.spawn_position == (350.0, 85.0)

    # 2. Test entrance spawn resolution
    dialog_default._entrance_combo.setCurrentIndex(1)  # side_door
    config_entrance = dialog_default.get_preview_config()
    assert config_entrance.entrance_id == "side_door"
    assert config_entrance.spawn_position == (120.0, 70.0)

    # 3. Test persistence via initial_config
    initial = PreviewConfigModel(
        scene_id="scene_hall",
        entrance_id="side_door",
        player_facing="left",
        inventory=["item_test"],
        narrative_variables={"knows_secret": True},
        isolate_scene=False,
        disable_menu=False,
    )
    dialog_persisted = RunConfigurationDialog(context=ctx, initial_config=initial)
    qtbot.addWidget(dialog_persisted)

    assert dialog_persisted._entrance_combo.currentData() == "side_door"
    assert dialog_persisted._facing_combo.currentText() == "left"
    assert dialog_persisted._isolate_check.isChecked() is False
    assert dialog_persisted._disable_menu_check.isChecked() is False

    re_config = dialog_persisted.get_preview_config()
    assert re_config.player_facing == "left"
    assert re_config.isolate_scene is False
    assert re_config.disable_menu is False
    assert re_config.narrative_variables.get("knows_secret") is True
    assert re_config.spawn_position == (120.0, 70.0)
