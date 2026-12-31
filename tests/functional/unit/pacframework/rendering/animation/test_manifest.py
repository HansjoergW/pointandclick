"""Headless tests for the ManifestSpriteSheet loader and parser."""

from pathlib import Path

import arcade
import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.core.navigation.geometry import Direction
from pacframework.exceptions import ActionNotAvailableError, InvalidAssetManifestError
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
    try:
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
    finally:
        win.close()


def test_manifest_spritesheet_invalid_action() -> None:
    """Verifies that unsupported actions raise ActionNotAvailableError."""
    win = arcade.Window(width=800, height=600, visible=False)
    try:
        assert win is not None

        sheet = ManifestSpriteSheet(manifest_path=MANIFEST_PATH)

        with pytest.raises(ActionNotAvailableError, match="does not support action"):
            sheet.get_animation_textures(action=AnimationAction.CAST, direction=Direction.NORTH)
    finally:
        win.close()


def test_manifest_spritesheet_not_found() -> None:
    """Verifies that ManifestSpriteSheet raises FileNotFoundError if path is invalid."""
    sheet = ManifestSpriteSheet(manifest_path=SUPPORT_RESOURCES_DIR / "sprites" / "animated" / "non_existent.json")
    with pytest.raises(FileNotFoundError):
        sheet.get_animation_textures(action=AnimationAction.WALK, direction=Direction.NORTH)


def test_manifest_spritesheet_resolves_companion_manifest_for_png(tmp_path: Path) -> None:
    """Verify ManifestSpriteSheet resolves companion .yaml when an existing .png path is passed."""
    png_path = tmp_path / "hero.png"
    png_path.write_bytes(b"\x89PNG\r\n\x1a\n")
    yaml_path = tmp_path / "hero.yaml"
    yaml_path.write_text("image: hero.png\n", encoding="utf-8", newline="\n")

    sheet = ManifestSpriteSheet(manifest_path=png_path)
    assert sheet.manifest_path == yaml_path


def test_manifest_spritesheet_raises_invalid_manifest_for_orphan_png(tmp_path: Path) -> None:
    """Verify orphan .png without companion manifest raises InvalidAssetManifestError instead of UnicodeDecodeError."""
    png_path = tmp_path / "orphan.png"
    png_path.write_bytes(b"\x89PNG\r\n\x1a\n")

    sheet = ManifestSpriteSheet(manifest_path=png_path)
    with pytest.raises(InvalidAssetManifestError):
        sheet.get_animation_textures(action=AnimationAction.WALK, direction=Direction.NORTH)


@pytest.mark.constraint("F-FW-PROJECT-LAYOUT-004-C-002", hash="6b9c2")
def test_manifest_spritesheet_falls_back_to_assets_path_for_image(tmp_path: Path) -> None:
    """Verify ManifestSpriteSheet resolves image relative to manifest dir first, then assets_path."""
    from PIL import Image

    assets_dir = tmp_path / "assets"
    shared_img = assets_dir / "shared" / "sprites" / "shared_sheet.png"
    shared_img.parent.mkdir(parents=True)
    Image.new("RGBA", (32, 32), (255, 255, 255, 255)).save(shared_img)

    bundle_sprites = assets_dir / "scenes" / "room_a" / "sprites"
    bundle_sprites.mkdir(parents=True)
    manifest_file = bundle_sprites / "npc.yaml"
    manifest_file.write_text(
        "sprite_id: npc\nimage: shared/sprites/shared_sheet.png\n"
        "frame_size:\n  width: 16\n  height: 16\n"
        "animations:\n  loop:\n    fps: 4\n    frames: [0]\n",
        encoding="utf-8",
    )

    win = arcade.Window(width=200, height=200, visible=False)
    try:
        sheet = ManifestSpriteSheet(manifest_path=manifest_file, assets_path=assets_dir)
        frames = sheet.get_animation_textures(action="loop")
        assert len(frames) == 1
    finally:
        win.close()


@pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-005", hash="7590d")
def test_manifest_spritesheet_eagerly_parses_defaults_without_gpu(tmp_path: Path) -> None:
    """ManifestSpriteSheet parses manifest_defaults in __init__ without loading textures or requiring OpenGL."""
    manifest_file = tmp_path / "bat.yaml"
    manifest_file.write_text(
        "sprite_id: bat\n"
        "image: bat.png\n"
        "frame_size:\n  width: 32\n  height: 32\n"
        "defaults:\n  draw_shadow: true\n  anchor_offset_y: 6\n  elevation: 95\n"
        "animations:\n  loop:\n    fps: 8\n    frames: [0]\n",
        encoding="utf-8",
        newline="\n",
    )

    sheet = ManifestSpriteSheet(manifest_path=manifest_file)
    assert sheet.manifest_defaults.draw_shadow is True
    assert sheet.manifest_defaults.anchor_offset_y == 6
    assert sheet.manifest_defaults.elevation == 95
    assert sheet._textures_loaded is False
