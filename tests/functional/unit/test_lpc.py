"""Headless tests for the LPCSpriteSheet loader and parser."""

from pathlib import Path

import arcade
import pytest

from pacframework.animation import LPCAction, LPCSpriteSheet, SpriteSheetAnimationProvider
from pacframework.exceptions import ActionNotAvailable

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
TEST_SHEET_PATH = PROJECT_ROOT / "tests" / "resources" / "player_sheet.png"


def test_lpc_spritesheet_parsing() -> None:
    """Verifies that LPCSpriteSheet correctly parses the standard LPC actions and directions."""
    # We need a headless arcade window context to load textures
    win = arcade.Window(800, 600, visible=False)
    assert win is not None

    sheet = LPCSpriteSheet(TEST_SHEET_PATH)

    # Verify Protocol compliance
    assert isinstance(sheet, SpriteSheetAnimationProvider)

    # 1. Test WALK animation (9 frames) - using Enum and String action
    walk_up = sheet.get_animation_textures(LPCAction.WALK, "north")
    assert len(walk_up) == 9
    assert all(isinstance(tex, arcade.Texture) for tex in walk_up)

    walk_up_str = sheet.get_animation_textures("walk", "north")
    assert len(walk_up_str) == 9

    walk_left = sheet.get_animation_textures(LPCAction.WALK, "left")  # test synonym
    assert len(walk_left) == 9

    # 2. Test CAST animation (7 frames)
    cast_down = sheet.get_animation_textures(LPCAction.CAST, "south")
    assert len(cast_down) == 7

    # 3. Test THRUST animation (8 frames)
    thrust_right = sheet.get_animation_textures(LPCAction.THRUST, "east")
    assert len(thrust_right) == 8

    # 4. Test SLASH animation (6 frames)
    slash_up = sheet.get_animation_textures(LPCAction.SLASH, "up")
    assert len(slash_up) == 6

    # 5. Test SHOOT animation (13 frames)
    shoot_down = sheet.get_animation_textures(LPCAction.SHOOT, "down")
    assert len(shoot_down) == 13

    # 6. Test HURT/DIE animation (6 frames, direction ignored/optional)
    die = sheet.get_animation_textures(LPCAction.DIE)
    assert len(die) == 6

    hurt = sheet.get_animation_textures(LPCAction.HURT, "west")  # passing direction is fine
    assert len(hurt) == 6

    # 7. Test get_idle_texture (first column of WALK action)
    walk_south = sheet.get_animation_textures(LPCAction.WALK, "south")
    idle_south = sheet.get_idle_texture("south")
    assert isinstance(idle_south, arcade.Texture)
    assert idle_south == walk_south[0]

    # Compare to walk_left[0]
    idle_left = sheet.get_idle_texture("left")
    assert idle_left == walk_left[0]


def test_lpc_spritesheet_invalid_arguments() -> None:
    """Verifies that invalid actions or directions raise appropriate errors."""
    win = arcade.Window(800, 600, visible=False)
    assert win is not None

    sheet = LPCSpriteSheet(TEST_SHEET_PATH)

    # Missing direction for walk
    with pytest.raises(ValueError, match="Direction is required"):
        sheet.get_animation_textures(LPCAction.WALK)

    # Invalid direction
    with pytest.raises(ValueError, match="Invalid direction"):
        sheet.get_animation_textures(LPCAction.WALK, "invalid_direction")

    # Unsupported string action raises ActionNotAvailable
    with pytest.raises(ActionNotAvailable, match="does not support action"):
        sheet.get_animation_textures("ROLL", "north")

    # Unsupported Enum action raises ActionNotAvailable
    from pacframework.animation import AnimationAction

    with pytest.raises(ActionNotAvailable, match="does not support action"):
        sheet.get_animation_textures(AnimationAction.ROLL, "north")


def test_lpc_spritesheet_not_found() -> None:
    """Verifies that LPCSpriteSheet raises FileNotFoundError if path is invalid."""
    sheet = LPCSpriteSheet(PROJECT_ROOT / "tests" / "resources" / "non_existent.png")
    with pytest.raises(FileNotFoundError):
        sheet.get_animation_textures(LPCAction.WALK, "north")
