"""Unit tests for pacdesigner PreviewStateBuilder."""

import json
from pathlib import Path

import pytest

from pacdesigner.preview.models import PreviewConfigModel
from pacdesigner.preview.state_builder import PreviewStateBuilder


@pytest.mark.feature("F-DSN-PREVIEW-RUNNER-004", hash="62f9c")
def test_build_savegame_payload_with_custom_values() -> None:
    """Test converting PreviewConfigModel into SaveGameDataModel."""
    config = PreviewConfigModel(
        scene_id="scene_courtyard",
        spawn_position=(250.0, 150.0),
        player_facing="left",
        inventory=["key_bronze", "journal"],
        narrative_variables={"has_key": True, "door_inspected": True},
        isolate_scene=True,
        disable_menu=True,
    )

    payload = PreviewStateBuilder.build_savegame_payload(config=config)

    assert payload.scene_id == "scene_courtyard"
    assert payload.player_position == (250.0, 150.0)
    assert payload.player_facing == "left"
    assert payload.inventory == ["key_bronze", "journal"]
    assert payload.custom_data["preview_mode"] is True
    assert payload.custom_data["isolate_scene"] is True
    assert payload.custom_data["disable_menu"] is True

    ink_dict = json.loads(str(payload.ink_state))
    assert ink_dict == {"has_key": True, "door_inspected": True}


@pytest.mark.constraint("F-DSN-PREVIEW-RUNNER-004-C-001", hash="7d33c")
def test_write_state_file(tmp_path: Path) -> None:
    """Test serializing state into a JSON file."""
    config = PreviewConfigModel(
        scene_id="scene_saloon",
        spawn_position=(50.0, 75.0),
    )
    dest = tmp_path / "temp_preview.json"
    written_path = PreviewStateBuilder.write_state_file(config=config, destination_path=dest)

    assert written_path.exists()
    data = json.loads(written_path.read_text(encoding="utf-8"))
    assert data["scene_id"] == "scene_saloon"
    assert data["player_position"] == [50.0, 75.0]


def test_build_savegame_payload_sets_use_spawn_position_flag() -> None:
    """Reproduce TASK-333: use_spawn_position reflects whether an explicit spawn override was configured."""
    default_cfg = PreviewConfigModel(scene_id="jungle_trail")
    default_payload = PreviewStateBuilder.build_savegame_payload(
        config=default_cfg,
        default_spawn=(187.0, 45.0),
    )
    assert default_payload.player_position == (187.0, 45.0)
    assert default_payload.custom_data["use_spawn_position"] is False

    custom_cfg = PreviewConfigModel(scene_id="jungle_trail", spawn_position=(250.0, 60.0))
    custom_payload = PreviewStateBuilder.build_savegame_payload(
        config=custom_cfg,
        default_spawn=(187.0, 45.0),
    )
    assert custom_payload.player_position == (250.0, 60.0)
    assert custom_payload.custom_data["use_spawn_position"] is True
