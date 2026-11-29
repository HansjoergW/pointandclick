"""Headless tests for the ManifestSpriteSheet loader and parser."""

import arcade
import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.core.navigation.geometry import Direction
from pacframework.exceptions import ActionNotAvailableError
from pacframework.rendering.animation import (
    AnimationAction,
    SpriteSheetAnimationProvider,
)
from pacframework.rendering.animation.manifest import ManifestSpriteSheet

MANIFEST_PATH = SUPPORT_RESOURCES_DIR / "sprites" / "animated" / "patrol_sprite.json"


@pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-002", hash="2e53a")
def test_manifest_spritesheet_parsing() -> None:
    """Verifies that ManifestSpriteSheet correctly parses custom JSON-defined sprite sheets."""
    # We need a headless arcade window context to load textures
    win = arcade.Window(width=800, height=600, visible=False)
    assert win is not None

    sheet = ManifestSpriteSheet(manifest_path=MANIFEST_PATH)

    # Verify Protocol compliance
    assert isinstance(sheet, SpriteSheetAnimationProvider)

    # 1. Test WALK animation (3 frames from patrol_sprite.json)
    walk_up = sheet.get_animation_textures(action=AnimationAction.WALK, direction=Direction.NORTH)
    assert len(walk_up) == 3
    assert all(isinstance(tex, arcade.Texture) for tex in walk_up)

    walk_east = sheet.get_animation_textures(action=AnimationAction.WALK, direction=Direction.EAST)
    assert len(walk_east) == 3

    # 2. Test WAIT animation (which is not explicitly defined in manifest, should fall back to first frame of walk)
    wait_north = sheet.get_animation_textures(action=AnimationAction.WAIT, direction=Direction.NORTH)
    assert len(wait_north) == 1
    assert wait_north[0] == walk_up[0]

    # 3. Test get_idle_texture (first frame of WAIT or WALK)
    idle_north = sheet.get_idle_texture(direction=Direction.NORTH)
    assert isinstance(idle_north, arcade.Texture)
    assert idle_north == walk_up[0]

    idle_east = sheet.get_idle_texture(direction=Direction.EAST)
    assert idle_east == walk_east[0]


def test_manifest_spritesheet_invalid_action() -> None:
    """Verifies that unsupported actions raise ActionNotAvailableError."""
    win = arcade.Window(width=800, height=600, visible=False)
    assert win is not None

    sheet = ManifestSpriteSheet(manifest_path=MANIFEST_PATH)

    with pytest.raises(ActionNotAvailableError, match="does not support action"):
        sheet.get_animation_textures(action=AnimationAction.CAST, direction=Direction.NORTH)


def test_manifest_spritesheet_not_found() -> None:
    """Verifies that ManifestSpriteSheet raises FileNotFoundError if path is invalid."""
    sheet = ManifestSpriteSheet(manifest_path=SUPPORT_RESOURCES_DIR / "sprites" / "animated" / "non_existent.json")
    with pytest.raises(FileNotFoundError):
        sheet.get_animation_textures(action=AnimationAction.WALK, direction=Direction.NORTH)
