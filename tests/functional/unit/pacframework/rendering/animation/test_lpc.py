"""Headless tests for the LPCSpriteSheet loader and parser."""

from pathlib import Path

import arcade
import pytest

from pacframework.exceptions import ActionNotAvailableError
from pacframework.rendering.animation import (
    AnimationAction,
    AnimationDirection,
    SpriteSheetAnimationProvider,
)
from pacframework.rendering.animation.lpc import LPCSpriteSheet

TEST_RESOURCES_DIR = Path(__file__).resolve().parents[5] / "resources"
TEST_SHEET_PATH = TEST_RESOURCES_DIR / "sprites" / "player" / "player_sheet.png"


def test_lpc_spritesheet_parsing() -> None:
    """Verifies that LPCSpriteSheet correctly parses the standard LPC actions and directions."""
    # We need a headless arcade window context to load textures
    win = arcade.Window(width=800, height=600, visible=False)
    assert win is not None

    sheet = LPCSpriteSheet(sheet_path=TEST_SHEET_PATH)

    # Verify Protocol compliance
    assert isinstance(sheet, SpriteSheetAnimationProvider)

    # 1. Test WALK animation (9 frames)
    walk_up = sheet.get_animation_textures(action=AnimationAction.WALK, direction=AnimationDirection.NORTH)
    assert len(walk_up) == 9
    assert all(isinstance(tex, arcade.Texture) for tex in walk_up)

    walk_left = sheet.get_animation_textures(action=AnimationAction.WALK, direction=AnimationDirection.WEST)
    assert len(walk_left) == 9

    # 2. Test CAST animation (7 frames)
    cast_down = sheet.get_animation_textures(action=AnimationAction.CAST, direction=AnimationDirection.SOUTH)
    assert len(cast_down) == 7

    # 3. Test THRUST animation (8 frames)
    thrust_right = sheet.get_animation_textures(action=AnimationAction.THRUST, direction=AnimationDirection.EAST)
    assert len(thrust_right) == 8

    # 4. Test SLASH animation (6 frames)
    slash_up = sheet.get_animation_textures(action=AnimationAction.SLASH, direction=AnimationDirection.NORTH)
    assert len(slash_up) == 6

    # 5. Test SHOOT animation (13 frames)
    shoot_down = sheet.get_animation_textures(action=AnimationAction.SHOOT, direction=AnimationDirection.SOUTH)
    assert len(shoot_down) == 13

    # 6. Test HURT/DIE animation (6 frames, direction ignored/optional)
    die = sheet.get_animation_textures(action=AnimationAction.DIE)
    assert len(die) == 6

    hurt = sheet.get_animation_textures(action=AnimationAction.HURT, direction=AnimationDirection.WEST)
    assert len(hurt) == 6

    # 6b. Test WAIT animation (4 frames, derived from CAST with frame 0 repeated)
    wait_south = sheet.get_animation_textures(action=AnimationAction.WAIT, direction=AnimationDirection.SOUTH)
    assert len(wait_south) == 4
    assert wait_south[0] == cast_down[0]
    assert wait_south[1] == cast_down[0]
    assert wait_south[2] == cast_down[0]
    assert wait_south[3] == cast_down[1]

    # 7. Test get_idle_texture (first column of WALK action)
    walk_south = sheet.get_animation_textures(action=AnimationAction.WALK, direction=AnimationDirection.SOUTH)
    idle_south = sheet.get_idle_texture(direction=AnimationDirection.SOUTH)
    assert isinstance(idle_south, arcade.Texture)
    assert idle_south == walk_south[0]

    # Compare to walk_left[0]
    idle_left = sheet.get_idle_texture(direction=AnimationDirection.WEST)
    assert idle_left == walk_left[0]


def test_lpc_spritesheet_invalid_arguments() -> None:
    """Verifies that invalid actions or directions raise appropriate errors."""
    win = arcade.Window(width=800, height=600, visible=False)
    assert win is not None

    sheet = LPCSpriteSheet(sheet_path=TEST_SHEET_PATH)

    # Missing direction for walk
    with pytest.raises(ValueError, match="Direction is required"):
        sheet.get_animation_textures(action=AnimationAction.WALK)

    # Unsupported Enum action raises ActionNotAvailableError
    with pytest.raises(ActionNotAvailableError, match="does not support action"):
        sheet.get_animation_textures(action=AnimationAction.ROLL, direction=AnimationDirection.NORTH)


def test_lpc_spritesheet_not_found() -> None:
    """Verifies that LPCSpriteSheet raises FileNotFoundError if path is invalid."""
    sheet = LPCSpriteSheet(sheet_path=TEST_RESOURCES_DIR / "sprites" / "player" / "non_existent.png")
    with pytest.raises(FileNotFoundError):
        sheet.get_animation_textures(action=AnimationAction.WALK, direction=AnimationDirection.NORTH)
