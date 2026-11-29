"""Functional tests for savegame data models."""

from datetime import UTC, datetime

import pytest

from pacframework.core.savegame.models import SaveGameDataModel, SaveMetadataModel


@pytest.mark.feature("F-FW-SAVEGAME-001", hash="92244")
@pytest.mark.constraint("F-FW-SAVEGAME-001-C-001", hash="2ab3b")
def test_save_metadata_creation_and_defaults() -> None:
    """Test creating SaveMetadataModel and verify default values."""
    meta = SaveMetadataModel(slot_id="slot_01", scene_id="room_street")
    assert meta.slot_id == "slot_01"
    assert meta.scene_id == "room_street"
    assert meta.playtime_seconds == 0.0
    assert meta.scene_title == ""
    assert meta.thumbnail_file is None
    assert isinstance(meta.timestamp, datetime)


@pytest.mark.constraint("F-FW-SAVEGAME-001-C-002", hash="93546")
def test_save_game_data_serialization_roundtrip() -> None:
    """Test SaveGameDataModel model dumping and validation roundtrip."""
    now = datetime(2026, 9, 4, 15, 30, 0, tzinfo=UTC)
    meta = SaveMetadataModel(
        slot_id="slot_02",
        timestamp=now,
        playtime_seconds=124.5,
        scene_title="Dark Alley",
        scene_id="room_alley",
        thumbnail_file="slot_02.png",
    )
    save_data = SaveGameDataModel(
        metadata=meta,
        scene_id="room_alley",
        player_position=(120.0, 85.5),
        player_facing="left",
        inventory=["key", "gold_coin"],
        ink_state='{"variablesState": {"has_key": true}}',
        custom_data={"visited_count": 3},
    )

    dumped = save_data.model_dump(mode="json")
    assert dumped["scene_id"] == "room_alley"
    assert dumped["inventory"] == ["key", "gold_coin"]
    assert dumped["metadata"]["slot_id"] == "slot_02"

    restored = SaveGameDataModel.model_validate(dumped)
    assert restored.scene_id == "room_alley"
    assert restored.player_position == (120.0, 85.5)
    assert restored.player_facing == "left"
    assert restored.inventory == ["key", "gold_coin"]
    assert restored.metadata.playtime_seconds == 124.5
    assert restored.custom_data["visited_count"] == 3
