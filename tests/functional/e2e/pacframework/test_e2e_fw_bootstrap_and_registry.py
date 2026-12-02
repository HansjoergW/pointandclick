"""End-to-End test for UC-FW-003: Declarative Config, Asset Conventions & Custom Component Registry."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml
from tests.functional.e2e.pacframework.support.bootstrap_driver import BootstrapAppDriver


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-003")
def test_declarative_config_conventions_and_registry(
    bootstrap_driver: BootstrapAppDriver,
    tmp_path: Path,
) -> None:
    """UC-FW-003: Game Developer loads YAML config via conventions, overrides paths, and registers a custom action.

    Steps:
    1. Write declarative game_config.yaml using convention defaults and load via PACGameConfig.from_file.
    2. Boot runtime and verify scene_primary loads cleanly with convention-resolved asset paths.
    3. Load a config with an explicit scenes_dir override and register a custom hotspot_action prefix.
    4. Boot runtime and dispatch the custom action prefix, verifying execution.
    5. Verify missing/malformed config files raise explicit configuration errors.
    """
    driver = bootstrap_driver

    driver.step("Step 1: Write declarative game_config.yaml with convention defaults and load it")
    config_path = driver.write_config_file(filename="game_config.yaml", fmt="yaml", starting_scene="scene_primary")
    loaded = driver.load_config_from_file(path=config_path)
    assert loaded.assets.scenes_dir is not None
    assert loaded.assets.scenes_dir.name == "scenes"
    assert loaded.assets.items_file is not None
    assert loaded.assets.items_file.name == "items.json"
    assert loaded.assets.player_sprite is not None
    assert loaded.assets.player_sprite.name == "player.yaml"
    assert loaded.assets.ink_story_file is not None
    assert loaded.assets.ink_story_file.name == "main_story.json"

    driver.step("Step 2: Boot runtime from convention-resolved PACGameConfig")
    driver.boot_runtime()
    assert driver.current_scene_id == "scene_primary"

    driver.step("Step 3: Load config with explicit scenes_dir override and register custom hotspot_action")
    custom_scenes_dir = tmp_path / "synthetic_assets" / "data" / "scenes"
    override_path = driver.write_config_file(
        filename="override_config.json",
        fmt="json",
        overrides={"assets": {"scenes_dir": str(custom_scenes_dir)}},
    )
    overridden = driver.load_config_from_file(path=override_path)
    assert overridden.assets.scenes_dir == custom_scenes_dir

    dispatched_args: list[str] = []

    def _custom_handler(*, action_arg: str, full_payload: str, context: Any, speaker_name: str | None = None) -> None:
        del full_payload, context, speaker_name
        dispatched_args.append(action_arg)

    driver.register_custom_component(registry="hotspot_action", prefix="custom:", handler=_custom_handler)
    assert driver.dispatch_hotspot_action(action_payload="custom:ping") is True
    assert dispatched_args == ["ping"]

    driver.step("Step 4: Verify missing and malformed config files raise descriptive errors")
    with pytest.raises(FileNotFoundError):
        driver.load_config_from_file(path=tmp_path / "nonexistent_config.yaml")

    bad_yaml_path = driver.write_config_file(
        filename="malformed.yaml",
        raw_content="assets:\n  assets_dir: [unclosed\n",
    )
    with pytest.raises((yaml.YAMLError, ValueError)):
        driver.load_config_from_file(path=bad_yaml_path)
