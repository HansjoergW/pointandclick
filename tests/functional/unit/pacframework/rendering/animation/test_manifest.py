"""Headless tests for the ManifestSpriteSheet loader and parser."""

from pathlib import Path

import arcade
import pytest

from pacframework.exceptions import ActionNotAvailableError
from pacframework.rendering.animation import (
    AnimationAction,
    AnimationDirection,
    SpriteSheetAnimationProvider,
)
from pacframework.rendering.animation.manifest import ManifestSpriteSheet

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[5] / "resources"
MANIFEST_PATH = TEST_RESOURCES_DIR / "sprites" / "animated" / "patrol_sprite.json"


def test_manifest_spritesheet_parsing() -> None:
    """Verifies that ManifestSpriteSheet correctly parses custom JSON-defined sprite sheets."""
    # We need a headless arcade window context to load textures
    win = arcade.Window(width=800, height=600, visible=False)
    assert win is not None

    sheet = ManifestSpriteSheet(manifest_path=MANIFEST_PATH)

    # Verify Protocol compliance
    assert isinstance(sheet, SpriteSheetAnimationProvider)

    # 1. Test WALK animation (3 frames from patrol_sprite.json)
    walk_up = sheet.get_animation_textures(action=AnimationAction.WALK, direction=AnimationDirection.NORTH)
    assert len(walk_up) == 3
    assert all(isinstance(tex, arcade.Texture) for tex in walk_up)

    walk_east = sheet.get_animation_textures(action=AnimationAction.WALK, direction=AnimationDirection.EAST)
    assert len(walk_east) == 3

    # 2. Test WAIT animation (which is not explicitly defined in manifest, should fall back to first frame of walk)
    wait_north = sheet.get_animation_textures(action=AnimationAction.WAIT, direction=AnimationDirection.NORTH)
    assert len(wait_north) == 1
    assert wait_north[0] == walk_up[0]

    # 3. Test get_idle_texture (first frame of WAIT or WALK)
    idle_north = sheet.get_idle_texture(direction=AnimationDirection.NORTH)
    assert isinstance(idle_north, arcade.Texture)
    assert idle_north == walk_up[0]

    idle_east = sheet.get_idle_texture(direction=AnimationDirection.EAST)
    assert idle_east == walk_east[0]


def test_manifest_spritesheet_invalid_action() -> None:
    """Verifies that unsupported actions raise ActionNotAvailableError."""
    win = arcade.Window(width=800, height=600, visible=False)
    assert win is not None

    sheet = ManifestSpriteSheet(manifest_path=MANIFEST_PATH)

    with pytest.raises(ActionNotAvailableError, match="does not support action"):
        sheet.get_animation_textures(action=AnimationAction.CAST, direction=AnimationDirection.NORTH)


def test_manifest_spritesheet_not_found() -> None:
    """Verifies that ManifestSpriteSheet raises FileNotFoundError if path is invalid."""
    sheet = ManifestSpriteSheet(manifest_path=TEST_RESOURCES_DIR / "sprites" / "animated" / "non_existent.json")
    with pytest.raises(FileNotFoundError):
        sheet.get_animation_textures(action=AnimationAction.WALK, direction=AnimationDirection.NORTH)
