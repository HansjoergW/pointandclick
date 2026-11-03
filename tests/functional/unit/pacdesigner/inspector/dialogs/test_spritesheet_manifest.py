"""Unit tests for spritesheet manifest parser."""

from pathlib import Path

import pytest

from pacdesigner.inspector.dialogs.spritesheet_manifest import (
    AnimationClipData,
    SpriteSheetManifestData,
    parse_spritesheet_manifest,
)


@pytest.mark.constraint("F-DSN-INSPECTOR-007-C-004", hash="e1091")
def test_parse_spritesheet_manifest_valid(tmp_path: Path) -> None:
    """Test parsing a well-formed spritesheet YAML manifest."""
    manifest_file = tmp_path / "hero.yaml"
    manifest_file.write_text(
        """
sprite_id: hero_sprite
image: hero.png
frame_size:
  width: 64
  height: 64
animations:
  walk_south:
    frames:
      - [0, 0]
      - [1, 0]
    fps: 10.0
    loop: true
  walk_north:
    frames:
      - [0, 1]
    fps: 5.0
    loop: false
""",
        encoding="utf-8",
    )

    data = parse_spritesheet_manifest(manifest_path=manifest_file)
    assert data is not None
    assert data.sprite_id == "hero_sprite"
    assert data.image_rel_path == "hero.png"
    assert data.image_abs_path == (tmp_path / "hero.png").resolve()
    assert data.frame_width == 64
    assert data.frame_height == 64
    assert len(data.animations) == 2
    assert data.primary_animation_name == "walk_south"
    assert data.primary_clip is not None
    assert data.primary_clip.frames == [(0, 0), (1, 0)]
    assert data.primary_clip.fps == 10.0
    assert data.primary_clip.loop is True


def test_parse_spritesheet_manifest_missing_file(tmp_path: Path) -> None:
    """Test parsing a nonexistent file returns None."""
    missing = tmp_path / "missing.yaml"
    assert parse_spritesheet_manifest(manifest_path=missing) is None


def test_parse_spritesheet_manifest_invalid_yaml(tmp_path: Path) -> None:
    """Test parsing an invalid YAML file returns None."""
    bad_file = tmp_path / "bad.yaml"
    bad_file.write_text("invalid: [unclosed list", encoding="utf-8")
    assert parse_spritesheet_manifest(manifest_path=bad_file) is None


def test_parse_spritesheet_manifest_missing_dimensions(tmp_path: Path) -> None:
    """Test manifest without valid dimensions returns None."""
    manifest_file = tmp_path / "no_dim.yaml"
    manifest_file.write_text(
        """
sprite_id: bad_sprite
image: test.png
""",
        encoding="utf-8",
    )
    assert parse_spritesheet_manifest(manifest_path=manifest_file) is None


def test_primary_animation_priority(tmp_path: Path) -> None:
    """Test priority selection: loop -> *south -> first defined."""
    # Case 1: Has loop
    m1 = SpriteSheetManifestData(
        sprite_id="s1",
        image_rel_path="a.png",
        image_abs_path=tmp_path / "a.png",
        frame_width=16,
        frame_height=16,
        animations={
            "walk_south": AnimationClipData(name="walk_south", frames=[(0, 0)], fps=5.0, loop=True),
            "LOOP": AnimationClipData(name="LOOP", frames=[(0, 0)], fps=5.0, loop=True),
        },
    )
    assert m1.primary_animation_name == "LOOP"

    # Case 2: No loop, has south
    m2 = SpriteSheetManifestData(
        sprite_id="s2",
        image_rel_path="a.png",
        image_abs_path=tmp_path / "a.png",
        frame_width=16,
        frame_height=16,
        animations={
            "walk_north": AnimationClipData(name="walk_north", frames=[(0, 0)], fps=5.0, loop=True),
            "Idle_South": AnimationClipData(name="Idle_South", frames=[(0, 0)], fps=5.0, loop=True),
        },
    )
    assert m2.primary_animation_name == "Idle_South"

    # Case 3: Neither loop nor south -> first defined
    m3 = SpriteSheetManifestData(
        sprite_id="s3",
        image_rel_path="a.png",
        image_abs_path=tmp_path / "a.png",
        frame_width=16,
        frame_height=16,
        animations={
            "stand": AnimationClipData(name="stand", frames=[(0, 0)], fps=5.0, loop=True),
            "jump": AnimationClipData(name="jump", frames=[(0, 0)], fps=5.0, loop=True),
        },
    )
    assert m3.primary_animation_name == "stand"
