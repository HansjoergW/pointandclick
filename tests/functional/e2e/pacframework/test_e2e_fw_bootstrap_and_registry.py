"""End-to-End tests for UC-FW-003: Declarative Config, Asset Conventions & Custom Component Registry."""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml
from pydantic import ValidationError
from tests.functional.e2e.pacframework.support.bootstrap_driver import BootstrapAppDriver


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-003")
def test_declarative_config_conventions_and_registry(
    bootstrap_driver: BootstrapAppDriver,
    tmp_path: Path,
) -> None:
    """UC-FW-003: Convention defaults, non-default custom scenes_dir boot, fluent builder, and validation errors."""
    driver = bootstrap_driver

    driver.step("Step 1: Write declarative game_config.yaml with convention defaults and load it")
    config_path = driver.write_config_file(filename="game_config.yaml", fmt="yaml", starting_scene="scene_primary")
    synth_assets = tmp_path / "synthetic_assets"
    (synth_assets / "shared" / "inventory").mkdir(parents=True, exist_ok=True)
    shutil.copy2(synth_assets / "data" / "items.json", synth_assets / "shared" / "inventory" / "items.json")
    (synth_assets / "shared" / "sprites" / "player").mkdir(parents=True, exist_ok=True)
    shutil.copytree(
        synth_assets / "sprites" / "player", synth_assets / "shared" / "sprites" / "player", dirs_exist_ok=True
    )
    (synth_assets / "shared" / "story").mkdir(parents=True, exist_ok=True)
    shutil.copy2(synth_assets / "story" / "main_story.json", synth_assets / "shared" / "story" / "main_story.json")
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

    driver.step("Step 3: Copy scenes to genuinely non-default custom_rooms/ dir, boot via fluent builder & registry")
    custom_scenes_dir = tmp_path / "custom_rooms"
    shutil.copytree(tmp_path / "synthetic_assets" / "scenes", custom_scenes_dir)
    override_path = driver.write_config_file(
        filename="override_config.json",
        fmt="json",
        overrides={"assets": {"scenes_dir": str(custom_scenes_dir)}},
    )
    overridden = driver.load_config_from_file(path=override_path)
    assert overridden.assets.scenes_dir == custom_scenes_dir
    driver.boot_runtime(use_fluent_builder=True)
    assert driver.current_scene_id == "scene_primary"

    dispatched_args: list[str] = []

    def _custom_handler(*, action_arg: str, full_payload: str, context: Any, speaker_name: str | None = None) -> None:
        del full_payload, context, speaker_name
        dispatched_args.append(action_arg)

    driver.register_custom_component(registry="hotspot_action", prefix="custom:", handler=_custom_handler)
    assert driver.dispatch_hotspot_action(action_payload="custom:ping") is True
    assert dispatched_args == ["ping"]

    driver.step("Step 4: Verify missing, malformed, and schema-invalid config files raise descriptive errors")
    with pytest.raises(FileNotFoundError):
        driver.load_config_from_file(path=tmp_path / "nonexistent_config.yaml")

    bad_yaml_path = driver.write_config_file(
        filename="malformed.yaml",
        raw_content="assets:\n  assets_dir: [unclosed\n",
    )
    with pytest.raises((yaml.YAMLError, ValueError)):
        driver.load_config_from_file(path=bad_yaml_path)

    invalid_types_path = driver.write_config_file(
        filename="invalid_types.yaml",
        raw_content="window:\n  width: not_an_integer\n",
    )
    with pytest.raises(ValidationError):
        driver.load_config_from_file(path=invalid_types_path)


@pytest.mark.e2e
@pytest.mark.usecase("UC-FW-003")
def test_two_button_interaction_and_cursor_config_loading(bootstrap_driver: BootstrapAppDriver) -> None:
    """UC-FW-003 (Scenario C): Declarative GameplayConfig two-button fields and CursorConfig loading."""
    driver = bootstrap_driver

    driver.step("Step 1: Write game_config.yaml with two_button gameplay and CursorConfig assets and load it")
    two_btn_path = driver.write_config_file(
        filename="two_button_cursor.yaml",
        fmt="yaml",
        overrides={
            "gameplay": {
                "interaction_mode": "two_button",
                "walk_to_on_look": True,
                "fallback_look_payload": "ink:nothing_here",
            },
            "cursor": {
                "enabled": True,
                "show_hover_tooltip": True,
                "show_verb_hints": False,
                "assets": {"look": {"image": "objects/static_box.png", "pivot_offset": [4, 6]}},
            },
        },
    )
    two_btn_cfg = driver.load_config_from_file(path=two_btn_path)
    assert two_btn_cfg.gameplay.interaction_mode == "two_button"
    assert two_btn_cfg.gameplay.walk_to_on_look is True
    assert two_btn_cfg.fallback_look_payload == "ink:nothing_here"
    assert two_btn_cfg.cursor.show_verb_hints is False
    assert two_btn_cfg.cursor.assets["look"].pivot_offset == (4, 6)
