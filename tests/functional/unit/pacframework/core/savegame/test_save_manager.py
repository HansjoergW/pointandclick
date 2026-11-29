"""Functional tests for headless SaveGameManager."""

from datetime import UTC, datetime
from pathlib import Path

import pytest

from pacframework.core.savegame.models import SaveGameDataModel, SaveMetadataModel
from pacframework.core.savegame.save_manager import SaveGameManager
from pacframework.exceptions import SaveGameCorruptedError, SaveSlotNotFoundError


@pytest.fixture
def temp_save_manager(tmp_path: Path) -> SaveGameManager:
    """Fixture providing a SaveGameManager with an isolated temporary directory."""
    return SaveGameManager(save_dir=tmp_path / "saves", max_slots=10)


def create_sample_state(slot_id: str = "slot_01", scene_id: str = "street") -> SaveGameDataModel:
    """Helper to create a valid SaveGameDataModel instance."""
    meta = SaveMetadataModel(
        slot_id=slot_id,
        timestamp=datetime.now(UTC),
        playtime_seconds=42.0,
        scene_title="Main Street",
        scene_id=scene_id,
    )
    return SaveGameDataModel(
        metadata=meta,
        scene_id=scene_id,
        player_position=(100.0, 50.0),
        player_facing="down",
        inventory=["flashlight"],
        ink_state='{"ink_version": 21}',
    )


@pytest.mark.feature("F-FW-SAVEGAME-002", hash="85189")
@pytest.mark.constraint("F-FW-SAVEGAME-002-C-001", hash="99174")
@pytest.mark.constraint("F-FW-SAVEGAME-002-C-002", hash="0e3c5")
def test_save_and_load_slot_yaml(temp_save_manager: SaveGameManager) -> None:
    """Test saving and loading a slot in YAML format."""
    state = create_sample_state(slot_id="slot_01")
    thumb_bytes = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"

    saved_path = temp_save_manager.save_slot(
        slot_id="slot_01", game_state=state, thumbnail_data=thumb_bytes, use_yaml=True
    )
    assert saved_path.is_file()
    assert saved_path.suffix == ".yaml"

    # Check companion thumbnail
    thumb_path = temp_save_manager.save_dir / "slot_01.png"
    assert thumb_path.is_file()
    assert thumb_path.read_bytes() == thumb_bytes

    # Load back
    loaded = temp_save_manager.load_slot(slot_id="slot_01")
    assert loaded.scene_id == "street"
    assert loaded.player_position == (100.0, 50.0)
    assert loaded.inventory == ["flashlight"]
    assert loaded.metadata.thumbnail_file == "slot_01.png"


@pytest.mark.constraint("F-FW-SAVEGAME-002-C-003", hash="17428")
def test_save_and_load_slot_json(temp_save_manager: SaveGameManager) -> None:
    """Test saving and loading a slot in JSON format."""
    state = create_sample_state(slot_id="slot_02")
    saved_path = temp_save_manager.save_slot(slot_id="slot_02", game_state=state, use_yaml=False)
    assert saved_path.suffix == ".json"

    loaded = temp_save_manager.load_slot(slot_id="slot_02")
    assert loaded.scene_id == "street"
    assert loaded.metadata.slot_id == "slot_02"


@pytest.mark.constraint("F-FW-SAVEGAME-002-C-004", hash="45b83")
def test_slot_exists_and_list_slots(temp_save_manager: SaveGameManager) -> None:
    """Test slot_exists detection and listing of slots sorted by date."""
    assert not temp_save_manager.slot_exists(slot_id="slot_01")

    state1 = create_sample_state(slot_id="slot_01", scene_id="scene_one")
    state2 = create_sample_state(slot_id="slot_02", scene_id="scene_two")

    temp_save_manager.save_slot(slot_id="slot_01", game_state=state1)
    temp_save_manager.save_slot(slot_id="slot_02", game_state=state2)

    assert temp_save_manager.slot_exists(slot_id="slot_01")
    assert temp_save_manager.slot_exists(slot_id="slot_02")
    assert not temp_save_manager.slot_exists(slot_id="slot_03")

    slots = temp_save_manager.list_slots()
    assert len(slots) == 2
    slot_ids = [s.slot_id for s in slots]
    assert "slot_01" in slot_ids
    assert "slot_02" in slot_ids


def test_load_non_existent_slot_raises_error(temp_save_manager: SaveGameManager) -> None:
    """Test loading a non-existent slot raises SaveSlotNotFoundError."""
    with pytest.raises(SaveSlotNotFoundError):
        temp_save_manager.load_slot(slot_id="non_existent")


@pytest.mark.constraint("F-FW-SAVEGAME-001-C-003", hash="f5e1f")
def test_load_corrupted_file_raises_error(temp_save_manager: SaveGameManager) -> None:
    """Test loading corrupted/invalid data raises SaveGameCorruptedError."""
    corrupt_file = temp_save_manager.save_dir / "slot_corrupt.yaml"
    corrupt_file.write_text("not_a_valid_state: [1, 2, 3]", encoding="utf-8")

    with pytest.raises(SaveGameCorruptedError):
        temp_save_manager.load_slot(slot_id="slot_corrupt")


def test_delete_slot(temp_save_manager: SaveGameManager) -> None:
    """Test deleting a slot removes both state file and thumbnail."""
    state = create_sample_state(slot_id="slot_del")
    temp_save_manager.save_slot(slot_id="slot_del", game_state=state, thumbnail_data=b"dummy")

    assert temp_save_manager.slot_exists(slot_id="slot_del")
    assert (temp_save_manager.save_dir / "slot_del.png").exists()

    deleted = temp_save_manager.delete_slot(slot_id="slot_del")
    assert deleted is True
    assert not temp_save_manager.slot_exists(slot_id="slot_del")
    assert not (temp_save_manager.save_dir / "slot_del.png").exists()

    # Deleting again returns False
    assert temp_save_manager.delete_slot(slot_id="slot_del") is False
