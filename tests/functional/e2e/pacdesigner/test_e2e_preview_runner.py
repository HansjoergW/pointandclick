"""End-to-End tests for DSN-PREVIEW-RUNNER: RunConfigurationDialog, state injection, and runtime verification."""

import json
from pathlib import Path
from unittest.mock import patch

import pytest
import yaml
from PIL import Image
from PySide6.QtCore import QProcess
from tests.functional.e2e.pacdesigner.support.designer_driver import DesignerAppDriver

from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.models import EntranceModel


def _prepare_preview_sandbox(*, driver: DesignerAppDriver, designer_sandbox: Path) -> None:
    """Populate sandbox with entrance, items.json, player sprite, and valid PACGameConfig assets."""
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

    sprites_dir = designer_sandbox / "assets" / "sprites"
    sprites_dir.mkdir(parents=True, exist_ok=True)
    Image.new("RGBA", (64, 64), (80, 140, 220, 255)).save(sprites_dir / "player_sheet.png")
    player_manifest = {
        "sprite_id": "player",
        "image": "player_sheet.png",
        "frame_size": {"width": 64, "height": 64},
        "animations": {
            "idle_south": {"frames": [[0, 0]], "fps": 1.0, "loop": True},
            "idle_north": {"frames": [[0, 0]], "fps": 1.0, "loop": True},
            "idle_east": {"frames": [[0, 0]], "fps": 1.0, "loop": True},
            "idle_west": {"frames": [[0, 0]], "fps": 1.0, "loop": True},
            "walk_south": {"frames": [[0, 0]], "fps": 6.0, "loop": True},
            "walk_north": {"frames": [[0, 0]], "fps": 6.0, "loop": True},
            "walk_east": {"frames": [[0, 0]], "fps": 6.0, "loop": True},
            "walk_west": {"frames": [[0, 0]], "fps": 6.0, "loop": True},
        },
    }
    (sprites_dir / "player.yaml").write_text(
        yaml.safe_dump(player_manifest, sort_keys=False), encoding="utf-8", newline="\n"
    )

    cfg_path = designer_sandbox / "assets" / "config" / "game_config.yaml"
    if cfg_path.exists():
        cfg_data = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
        cfg_data["assets"] = {
            "assets_dir": "assets",
            "scenes_dir": "data/scenes",
            "items_file": "data/items.json",
            "player_sprite": "sprites/player.yaml",
        }
        cfg_path.write_text(yaml.safe_dump(cfg_data, sort_keys=False), encoding="utf-8", newline="\n")


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-009")
def test_preview_run_configuration_dialog_and_persistence(
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
) -> None:
    """UC-DSN-009 Scenario A: Live RunConfigurationDialog custom coords, inventory, vars, and cross-session restore."""
    driver = designer_driver
    _prepare_preview_sandbox(driver=driver, designer_sandbox=designer_sandbox)

    driver.step(
        "Step 1: Open RunConfigurationDialog via live Run menu and configure custom coords, item, and story var"
    )
    result = driver.configure_preview_via_dialog(
        custom_position=(245, 135),
        check_items=["item.key"],
        story_variables={"door_unlocked": True},
        isolate_scene=True,
        disable_menu=True,
    )
    assert any("door_in" in item for item in result.entrance_items)
    assert any("Custom Coordinates" in item for item in result.entrance_items)
    assert "item.key" in result.inventory_items
    assert result.config.spawn_position == (245.0, 135.0)
    assert result.config.narrative_variables.get("door_unlocked") is True

    scene_cfg = json.loads((designer_sandbox / ".pac" / "scenes" / "room_test.json").read_text(encoding="utf-8"))
    assert scene_cfg["preview_config"]["spawn_position"] == [245.0, 135.0]
    assert "item.key" in scene_cfg["preview_config"]["inventory"]
    assert scene_cfg["preview_config"]["narrative_variables"]["door_unlocked"] is True

    driver.step("Step 2: Close window, reopen project, and verify RunConfigurationDialog restores UI widgets")
    driver.close_window()
    reopened = driver.create_window_for_project(project_root=designer_sandbox)
    try:
        restored = reopened.configure_preview_via_dialog(accept=False)
        assert restored.selected_entrance_data == "__custom__"
        assert restored.custom_position == (245, 135)
        assert "item.key" in restored.checked_items
        assert restored.config.narrative_variables.get("door_unlocked") is True
    finally:
        reopened.close_window()


@pytest.mark.e2e
@pytest.mark.usecase("UC-DSN-009")
def test_preview_runner_state_injection_runtime_isolation_and_lifecycle(
    designer_driver: DesignerAppDriver,
    designer_sandbox: Path,
) -> None:
    """UC-DSN-009 Scenario B: State JSON, headless Arcade runtime isolation/menu suppression, and lifecycle cleanup."""
    driver = designer_driver
    _prepare_preview_sandbox(driver=driver, designer_sandbox=designer_sandbox)

    driver.step("Step 1: Configure entrance, inventory, story var, and launch preview via live Run action")
    driver.configure_preview_via_dialog(
        entrance_id="door_in",
        check_items=["item.key"],
        story_variables={"met_guard": True},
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
    assert state_payload["custom_data"]["narrative_variables"]["met_guard"] is True

    driver.step("Step 2: Feed generated CLI args and state JSON into headless PACGameplayView runtime")
    runtime = driver.verify_preview_runtime_from_cli_args(
        project_root=designer_sandbox,
        args=args,
        exit_scene_target="room_other",
    )
    assert runtime.scene_id == "room_test"
    assert runtime.player_position == pytest.approx((120.0, 80.0), abs=1.0)
    assert "item.key" in runtime.inventory_items
    assert not runtime.allow_menu
    assert not runtime.menu_ui_instantiated
    assert not runtime.menu_visible_after_esc
    assert runtime.scene_id_after_exit_attempt == "room_test"

    driver.step("Step 3: Simulate child crash/exit and verify editor recovers cleanly and deletes temp state")
    driver.simulate_preview_exit(exit_code=1)
    assert driver.is_run_preview_enabled()
    assert not driver.is_stop_preview_enabled()
    assert not state_file.exists()

    driver.step("Step 4: Closing designer window terminates active preview process cleanly")
    driver.launch_preview_mocked()
    assert driver.is_stop_preview_enabled()
    proc_states = iter([QProcess.ProcessState.Running, QProcess.ProcessState.NotRunning])
    with (
        patch.object(QProcess, "state", side_effect=lambda: next(proc_states, QProcess.ProcessState.NotRunning)),
        patch.object(QProcess, "terminate") as mock_terminate,
        patch.object(QProcess, "waitForFinished", return_value=True),
    ):
        driver.close_window()
        mock_terminate.assert_called_once()
    assert not driver.is_stop_preview_enabled()
