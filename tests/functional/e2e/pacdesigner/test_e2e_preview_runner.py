"""End-to-End tests for DSN-PREVIEW-RUNNER: RunConfigurationDialog, state injection, and runner lifecycle."""

import json
from pathlib import Path
from unittest.mock import patch

import pytest
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.models import EntranceModel


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-009")
def test_preview_run_configuration_dialog_and_persistence(
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
) -> None:
    """UC-DSN-009 Scenario A: RunConfigurationDialog lists entrances & items.json and persists per scene."""
    driver = designer_driver

    driver.step("Step 1: Add entrance & item database to sandbox and configure via RunConfigurationDialog")
    assert driver.context.scene.player is not None
    if driver.context.scene.player.entrances is None:
        driver.context.scene.player.entrances = {}
    driver.context.scene.player.entrances["door_in"] = EntranceModel(
        position=PixelPoint(x=120, y=80),
        direction="left",
    )
    items_path = designer_sandbox / "assets" / "data" / "items.json"
    items_path.parent.mkdir(parents=True, exist_ok=True)
    items_path.write_text(
        json.dumps({"items": [{"id": "item.key", "name": "Rusty Key"}]}),
        encoding="utf-8",
        newline="\n",
    )

    result = driver.configure_preview_via_dialog(
        entrance_id="door_in",
        check_items=["item.key"],
        isolate_scene=True,
        disable_menu=True,
    )
    assert any("door_in" in item for item in result.entrance_items)
    assert "item.key" in result.inventory_items

    scene_cfg = json.loads((designer_sandbox / ".pac" / "scenes" / "room_test.json").read_text(encoding="utf-8"))
    assert scene_cfg["preview_config"]["entrance_id"] == "door_in"
    assert "item.key" in scene_cfg["preview_config"]["inventory"]

    driver.step("Step 2: Reopen window on project and verify persisted preview configuration restores")
    reopened = driver.create_window_for_project(project_root=designer_sandbox)
    try:
        restored_cfg = reopened.window._preview_coordinator._load_persisted_preview_config()
        assert restored_cfg is not None
        assert restored_cfg.entrance_id == "door_in"
        assert "item.key" in restored_cfg.inventory
    finally:
        reopened.close_window()


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-009")
def test_preview_runner_state_injection_flags_and_lifecycle(
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
) -> None:
    """UC-DSN-009 Scenario B: Asynchronous launch, state JSON injection, isolation flags, and crash recovery."""
    driver = designer_driver

    driver.step("Step 1: Configure preview state and launch mocked QProcess")
    assert driver.context.scene.player is not None
    if driver.context.scene.player.entrances is None:
        driver.context.scene.player.entrances = {}
    driver.context.scene.player.entrances["door_in"] = EntranceModel(
        position=PixelPoint(x=120, y=80),
        direction="left",
    )
    items_path = designer_sandbox / "assets" / "data" / "items.json"
    items_path.parent.mkdir(parents=True, exist_ok=True)
    items_path.write_text(
        json.dumps({"items": [{"id": "item.key", "name": "Rusty Key"}]}),
        encoding="utf-8",
        newline="\n",
    )
    driver.configure_preview_via_dialog(
        entrance_id="door_in",
        check_items=["item.key"],
        isolate_scene=True,
        disable_menu=True,
    )

    _program, args = driver.launch_preview_mocked()
    assert "--isolate-scene" in args
    assert "--disable-menu" in args
    assert "--state-file" in args
    assert not driver.is_run_preview_enabled()
    assert driver.is_stop_preview_enabled()

    state_file = Path(args[args.index("--state-file") + 1])
    assert state_file.exists()
    state_payload = json.loads(state_file.read_text(encoding="utf-8"))
    assert state_payload["custom_data"]["entrance_id"] == "door_in"
    assert state_payload["player_position"] == [120.0, 80.0]
    assert "item.key" in state_payload["inventory"]

    driver.step("Step 2: Simulate child crash/exit and verify editor recovers cleanly")
    driver.simulate_preview_exit(exit_code=1)
    assert driver.is_run_preview_enabled()
    assert not driver.is_stop_preview_enabled()
    assert not state_file.exists()

    driver.step("Step 3: Closing designer window stops any active preview process")
    with patch.object(driver.window._preview_coordinator, "action_stop_preview") as mock_stop:
        driver.close_window()
        mock_stop.assert_called_once()
