"""Functional tests for SaveLoadModalUI overlay."""

from pathlib import Path

import pytest

from pacframework.core.savegame.models import SaveGameDataModel, SaveMetadataModel
from pacframework.core.savegame.save_manager import SaveGameManager
from pacframework.presentation.ui.save_load_dialog import SaveLoadModalUI, SaveLoadMode


def test_modal_open_close_and_mode(tmp_path: Path) -> None:
    """Test opening, closing, and mode switching on SaveLoadModalUI."""
    mgr = SaveGameManager(save_dir=tmp_path / "saves")
    closed = False

    def on_close() -> None:
        nonlocal closed
        closed = True

    modal = SaveLoadModalUI(save_manager=mgr, on_close=on_close)
    assert not modal.is_open
    assert modal.is_modal is True
    assert modal.pauses_gameplay is True

    modal.open(mode=SaveLoadMode.SAVE)
    assert modal.is_open
    assert modal.mode == SaveLoadMode.SAVE

    modal.open(mode=SaveLoadMode.LOAD)
    assert modal.mode == SaveLoadMode.LOAD

    modal.close()
    assert not modal.is_open
    assert closed is True


def test_modal_save_slot_selection_and_overwrite(tmp_path: Path) -> None:
    """Test selecting free slot vs occupied slot triggering overwrite confirmation."""
    mgr = SaveGameManager(save_dir=tmp_path / "saves")
    saved_slot = ""

    def on_save(slot_id: str) -> None:
        nonlocal saved_slot
        saved_slot = slot_id

    modal = SaveLoadModalUI(save_manager=mgr, on_save_slot=on_save)
    modal.open(mode=SaveLoadMode.SAVE)

    # 1. Click empty slot (slot_01) -> direct save
    modal._handle_slot_selection(slot_id="slot_01")
    assert saved_slot == "slot_01"
    assert modal.confirm_overwrite_slot_id is None

    # Now create real save in slot_01
    meta = SaveMetadataModel(slot_id="slot_01", scene_id="street")
    mgr.save_slot(
        slot_id="slot_01",
        game_state=SaveGameDataModel(
            metadata=meta, scene_id="street", player_position=(0, 0), player_facing="down", ink_state=""
        ),
    )

    modal.open(mode=SaveLoadMode.SAVE)
    assert "slot_01" in modal.cached_slots

    # 2. Click occupied slot_01 -> requires confirmation
    saved_slot = ""
    modal._handle_slot_selection(slot_id="slot_01")
    assert saved_slot == ""
    assert modal.confirm_overwrite_slot_id == "slot_01"

    # Confirm overwrite
    modal._confirm_save(slot_id="slot_01")
    assert saved_slot == "slot_01"
    assert not modal.is_open


def test_modal_load_slot_selection(tmp_path: Path) -> None:
    """Test loading from occupied vs empty slot in LOAD mode."""
    mgr = SaveGameManager(save_dir=tmp_path / "saves")
    loaded_slot = ""

    def on_load(slot_id: str) -> None:
        nonlocal loaded_slot
        loaded_slot = slot_id

    meta = SaveMetadataModel(slot_id="slot_03", scene_id="street")
    mgr.save_slot(
        slot_id="slot_03",
        game_state=SaveGameDataModel(
            metadata=meta, scene_id="street", player_position=(0, 0), player_facing="down", ink_state=""
        ),
    )

    modal = SaveLoadModalUI(save_manager=mgr, on_load_slot=on_load)
    modal.open(mode=SaveLoadMode.LOAD)

    # Click empty slot_02 -> ignored
    modal._handle_slot_selection(slot_id="slot_02")
    assert loaded_slot == ""

    # Click occupied slot_03 -> load confirmed
    modal._handle_slot_selection(slot_id="slot_03")
    assert loaded_slot == "slot_03"
    assert not modal.is_open


def test_modal_draw_and_input_handling(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test on_draw, on_key_press, and on_mouse_press handling."""
    import arcade

    mgr = SaveGameManager(save_dir=tmp_path / "saves")
    saved_slot = ""

    def on_save(slot_id: str) -> None:
        nonlocal saved_slot
        saved_slot = slot_id

    meta = SaveMetadataModel(slot_id="slot_01", scene_id="street", playtime_seconds=125.0)
    mgr.save_slot(
        slot_id="slot_01",
        game_state=SaveGameDataModel(
            metadata=meta, scene_id="street", player_position=(0, 0), player_facing="down", ink_state=""
        ),
        thumbnail_data=b"fake-png",
    )

    modal = SaveLoadModalUI(save_manager=mgr, on_save_slot=on_save)
    # Disabled state - draw and keys do nothing
    modal.on_draw()
    modal.on_key_press(symbol=arcade.key.ESCAPE, modifiers=0)
    modal.on_mouse_press(x=100, y=100, button=arcade.MOUSE_BUTTON_LEFT, modifiers=0)

    # Open dialog
    modal.open(mode=SaveLoadMode.SAVE)
    assert modal.enabled

    # Mock texture loading and draw primitives to avoid headless PIL/gl texture failures
    monkeypatch.setattr(arcade, "load_texture", lambda path: None)
    monkeypatch.setattr(arcade, "draw_texture_rect", lambda *args, **kwargs: None)
    monkeypatch.setattr(arcade, "draw_rect_filled", lambda *args, **kwargs: None)
    monkeypatch.setattr(arcade, "draw_rect_outline", lambda *args, **kwargs: None)
    monkeypatch.setattr(arcade, "draw_text", lambda *args, **kwargs: None)

    # Test on_draw with normal modal and with overwrite prompt
    modal.on_draw()
    modal.confirm_overwrite_slot_id = "slot_01"
    modal.on_draw()

    # Test key navigation when prompt is active
    # Press 'N' -> cancel prompt
    modal.on_key_press(symbol=arcade.key.N, modifiers=0)
    assert modal.confirm_overwrite_slot_id is None

    # Trigger overwrite prompt again and confirm via 'Y'
    modal.confirm_overwrite_slot_id = "slot_01"
    modal.on_key_press(symbol=arcade.key.Y, modifiers=0)
    assert saved_slot == "slot_01"
    assert not modal.is_open

    # Reopen and test ESC closing
    modal.open(mode=SaveLoadMode.SAVE)
    modal.on_key_press(symbol=arcade.key.ESCAPE, modifiers=0)
    assert not modal.is_open

    # Reopen and test mouse clicks
    modal.open(mode=SaveLoadMode.SAVE)
    # Click slot 0 tile
    tile_rect = modal._get_tile_rect(index=0)
    modal.on_mouse_press(
        x=float(tile_rect.left + 5), y=float(tile_rect.bottom + 5), button=arcade.MOUSE_BUTTON_LEFT, modifiers=0
    )
    assert modal.confirm_overwrite_slot_id == "slot_01"

    # Click with prompt active
    modal.on_mouse_press(
        x=float(tile_rect.left + 5), y=float(tile_rect.bottom + 5), button=arcade.MOUSE_BUTTON_LEFT, modifiers=0
    )
    assert modal.confirm_overwrite_slot_id == "slot_01"
