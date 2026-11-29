"""Synthetic game sandbox fixture cloning tests/functional/support/resources into tmp_path."""

from __future__ import annotations

import shutil
from pathlib import Path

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
