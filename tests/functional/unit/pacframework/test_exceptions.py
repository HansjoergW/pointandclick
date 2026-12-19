"""Tests for custom engine exceptions hierarchy and messages."""

import pytest

from pacframework.exceptions import (
    ActionNotAvailableError,
    AssetNotFoundError,
    EngineError,
    HotspotError,
    InkEvaluationError,
    InventoryError,
    SceneNotFoundError,
    SchemaValidationError,
)


@pytest.mark.feature("F-FW-ENGINE-BOOTSTRAP-008", hash="1c918")
@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-008-C-001", hash="3c548")
@pytest.mark.constraint("F-FW-UI-HUD-005-C-003", hash="189c0")
@pytest.mark.constraint("F-FW-SAVEGAME-002-C-005", hash="952a4")
def test_engine_error_hierarchy():
    """Verify all exceptions inherit from EngineError and Exception."""
    exc = EngineError("Generic error")
    assert isinstance(exc, Exception)
    assert str(exc) == "Generic error"


@pytest.mark.constraint("F-FW-SCENE-RENDERING-001-C-005", hash="7a283")
def test_scene_not_found_error():
    exc = SceneNotFoundError(scene_id="room_street")
    assert isinstance(exc, EngineError)
    assert exc.scene_id == "room_street"
    assert "Scene not found: 'room_street'" in str(exc)


@pytest.mark.constraint("F-FW-INTERACTION-INVENTORY-001-C-004", hash="d3bcd")
def test_hotspot_error():
    exc1 = HotspotError(hotspot_id="door_1")
    assert exc1.hotspot_id == "door_1"
    assert str(exc1) == "Hotspot error for 'door_1'"

    exc2 = HotspotError(hotspot_id="door_2", message="Missing walk target")
    assert "Missing walk target" in str(exc2)


def test_ink_evaluation_error():
    exc1 = InkEvaluationError(knot_name="start_dialog")
    assert exc1.knot_name == "start_dialog"
    assert str(exc1) == "Ink evaluation error at knot 'start_dialog'"

    exc2 = InkEvaluationError(knot_name="start_dialog", message="Variable not found")
    assert "Variable not found" in str(exc2)


def test_inventory_error():
    exc1 = InventoryError(item_id="key_brass")
    assert exc1.item_id == "key_brass"
    assert str(exc1) == "Inventory error for item 'key_brass'"

    exc2 = InventoryError(item_id="key_brass", message="Item capacity exceeded")
    assert "Item capacity exceeded" in str(exc2)


def test_asset_not_found_error():
    exc = AssetNotFoundError(asset_path="sprites/player.png")
    assert exc.asset_path == "sprites/player.png"
    assert str(exc) == "Asset not found: 'sprites/player.png'"


def test_schema_validation_error():
    exc1 = SchemaValidationError(file_path="scenes/street.json")
    assert exc1.file_path == "scenes/street.json"
    assert str(exc1) == "Schema validation failed for 'scenes/street.json'"

    exc2 = SchemaValidationError(file_path="scenes/street.json", message="Field required: title")
    assert "Field required: title" in str(exc2)


def test_action_not_available_error():
    exc1 = ActionNotAvailableError(action="cast_spell")
    assert exc1.action == "cast_spell"
    assert str(exc1) == "Action 'cast_spell' is not available"

    exc2 = ActionNotAvailableError(action="cast_spell", message="Character has no wand")
    assert "Character has no wand" in str(exc2)


def test_savegame_errors():
    from pacframework.exceptions import (
        SaveGameCorruptedError,
        SaveGameError,
        SaveSlotNotFoundError,
    )

    base_err = SaveGameError(message="disk full")
    assert isinstance(base_err, EngineError)
    assert "disk full" in str(base_err)

    corrupt_err = SaveGameCorruptedError(path="saves/slot_01.yaml", message="invalid yaml")
    assert isinstance(corrupt_err, SaveGameError)
    assert corrupt_err.path == "saves/slot_01.yaml"
    assert "Corrupted savegame 'saves/slot_01.yaml': invalid yaml" in str(corrupt_err)

    not_found_err = SaveSlotNotFoundError(slot_id="slot_99")
    assert isinstance(not_found_err, SaveGameError)
    assert not_found_err.slot_id == "slot_99"
    assert "Save slot 'slot_99' not found" in str(not_found_err)
