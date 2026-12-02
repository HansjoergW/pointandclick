"""Synthetic game sandbox fixture cloning tests/functional/support/resources into tmp_path."""

from __future__ import annotations

import json
import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any

from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.core.engine import AssetConfig, GameplayConfig, PACGameConfig, ResolutionConfig, WindowConfig


def create_synthetic_game_sandbox(*, tmp_path: Path) -> Path:
    """Copy the self-contained synthetic game resources into an isolated tmp_path directory.

    Args:
        tmp_path: Pytest temporary directory for the current test.

    Returns:
        Path to the isolated synthetic assets root directory.
    """
    sandbox_assets = tmp_path / "synthetic_assets"
    shutil.copytree(
        src=SUPPORT_RESOURCES_DIR,
        dst=sandbox_assets,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "generator.py", "test_constants.py"),
    )
    return sandbox_assets


def build_synthetic_game_config(
    *,
    assets_dir: Path,
    starting_scene: str = "scene_primary",
    initial_items: list[str] | None = None,
    virtual_width: int = 640,
    virtual_height: int = 360,
) -> PACGameConfig:
    """Construct a PACGameConfig pointing to an isolated synthetic assets directory.

    Args:
        assets_dir: Root directory of the synthetic assets sandbox.
        starting_scene: Scene ID to load at startup.
        initial_items: Optional list of item IDs pre-populated in inventory.
        virtual_width: Virtual canvas width.
        virtual_height: Virtual canvas height.

    Returns:
        Configured PACGameConfig instance.
    """
    return PACGameConfig(
        assets=AssetConfig(
            assets_dir=assets_dir,
            scenes_dir=assets_dir / "data" / "scenes",
            items_file=assets_dir / "data" / "items.json",
            player_sprite=assets_dir / "sprites" / "player" / "player.yaml",
            ink_story_file=assets_dir / "story" / "main_story.json",
        ),
        window=WindowConfig(width=virtual_width, height=virtual_height),
        resolution=ResolutionConfig(virtual_width=virtual_width, virtual_height=virtual_height),
        gameplay=GameplayConfig(
            starting_scene=starting_scene,
            initial_items=list(initial_items) if initial_items is not None else [],
        ),
    )


def patch_scene_in_sandbox(
    *,
    assets_dir: Path,
    scene_id: str,
    patcher: Callable[[dict[str, Any]], None],
) -> None:
    """Mutate a sandboxed scene JSON in-place via a patcher callback without touching shared resources.

    Args:
        assets_dir: Root directory of the isolated synthetic assets sandbox.
        scene_id: Scene identifier matching ``<scene_id>.json``.
        patcher: Callback receiving the parsed scene dictionary to mutate in-place.
    """
    scene_path = assets_dir / "data" / "scenes" / f"{scene_id}.json"
    data: dict[str, Any] = json.loads(scene_path.read_text(encoding="utf-8"))
    patcher(data)
    scene_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")


def write_ink_story_in_sandbox(
    *,
    assets_dir: Path,
    story_payload: dict[str, Any],
    filename: str = "main_story.json",
) -> Path:
    """Write or overwrite a compiled Ink story JSON file in the isolated sandbox.

    Args:
        assets_dir: Root directory of the isolated synthetic assets sandbox.
        story_payload: Compiled Ink JSON dictionary payload.
        filename: Target story filename under ``story/`` (default ``main_story.json``).

    Returns:
        Path to the written Ink story JSON file.
    """
    story_path = assets_dir / "story" / filename
    story_path.parent.mkdir(parents=True, exist_ok=True)
    story_path.write_text(json.dumps(story_payload), encoding="utf-8", newline="\n")
    return story_path
