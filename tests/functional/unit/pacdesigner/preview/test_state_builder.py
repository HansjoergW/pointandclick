"""Unit tests for pacdesigner PreviewStateBuilder."""

import json
from pathlib import Path

from pacdesigner.preview.models import PreviewConfigModel
from pacdesigner.preview.state_builder import PreviewStateBuilder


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
