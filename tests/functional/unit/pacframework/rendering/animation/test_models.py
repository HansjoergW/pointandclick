"""Unit tests for rendering.animation.models sprite manifest structures."""

from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from pacframework.rendering.animation.models import (
    AnimationConfigModel,
    FrameSizeModel,
    ResolvedSpriteVisuals,
    SpriteDefaultsModel,
    SpriteManifestModel,
    dump_sprite_manifest_yaml,
    load_sprite_manifest_defaults,
    resolve_sprite_visuals,
)


def test_frame_size_model_bounds() -> None:
    """Verifies FrameSizeModel constraints."""
    fs = FrameSizeModel(width=64, height=64)
    assert fs.width == 64
    assert fs.height == 64

    with pytest.raises(ValidationError):
        FrameSizeModel(width=0, height=64)


def test_animation_config_model_fields() -> None:
    """Verifies AnimationConfigModel frames and triggers."""
    cfg = AnimationConfigModel(
        frames=[0, 1, 2, 3],
        fps=8.0,
        loop=True,
        sound_triggers={"2": "audio/step.ogg"},
    )
    assert cfg.frames == [0, 1, 2, 3]
    assert cfg.fps == 8.0
    assert cfg.sound_triggers["2"] == "audio/step.ogg"


@pytest.mark.feature("F-FW-SCENE-RENDERING-005", hash="e1b0e")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-001", hash="01796")
def test_sprite_manifest_model_validation() -> None:
    """Verifies SpriteManifestModel parsing and nesting."""
    manifest = SpriteManifestModel(
        sprite_id="player",
        image="sprites/player/hero.png",
        frame_size=FrameSizeModel(width=64, height=64),
        animations={
            "walk_down": AnimationConfigModel(frames=[0, 1, 2], fps=6.0),
        },
    )
    assert manifest.sprite_id == "player"
    assert "walk_down" in manifest.animations
    assert manifest.animations["walk_down"].fps == 6.0


def test_dump_sprite_manifest_yaml_formats_inline_coord_pairs_and_round_trips() -> None:
    """Verifies dump_sprite_manifest_yaml emits inline [col, row] pairs and round-trips cleanly."""
    manifest_data = {
        "sprite_id": "player",
        "image": "player_sheet.png",
        "frame_size": {"width": 64, "height": 64},
        "animations": {
            "idle_north": {"frames": [[0, 8]], "fps": 1.0, "loop": True},
            "walk_south": {
                "frames": [[0, 10], [1, 10], [2, 10]],
                "fps": 10.0,
                "loop": True,
            },
        },
    }

    rendered = dump_sprite_manifest_yaml(manifest_data=manifest_data)

    assert "sprite_id: player\n" in rendered
    assert "frame_size:\n  width: 64\n  height: 64\n" in rendered
    assert "    frames:\n    - [0, 8]\n" in rendered
    assert "    - [0, 10]\n    - [1, 10]\n    - [2, 10]\n" in rendered
    assert "- - 0" not in rendered

    parsed = yaml.safe_load(rendered)
    assert parsed == manifest_data
    validated = SpriteManifestModel.model_validate(parsed)
    assert validated.sprite_id == "player"
    assert validated.animations["walk_south"].frames == [[0, 10], [1, 10], [2, 10]]


@pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-005", hash="7590d")
def test_sprite_manifest_defaults_model_and_gpu_free_loader(tmp_path: Path) -> None:
    """Verifies SpriteDefaultsModel parsing, omission defaults, and GPU-free manifest loading."""
    # Omitted defaults block falls back to (False, 0, 0)
    omitted = SpriteManifestModel(
        sprite_id="hero",
        image="hero.png",
        frame_size=FrameSizeModel(width=64, height=64),
    )
    assert omitted.defaults == SpriteDefaultsModel(draw_shadow=False, anchor_offset_y=0, elevation=0)

    # Explicit defaults block in YAML manifest
    manifest_yaml = tmp_path / "npc.yaml"
    manifest_yaml.write_text(
        "sprite_id: npc\n"
        "image: npc.png\n"
        "frame_size:\n  width: 64\n  height: 64\n"
        "defaults:\n  draw_shadow: true\n  anchor_offset_y: 12\n  elevation: 40\n",
        encoding="utf-8",
        newline="\n",
    )
    png_companion = tmp_path / "npc.png"
    png_companion.write_bytes(b"\x89PNG\r\n\x1a\n")

    assert load_sprite_manifest_defaults(manifest_path=manifest_yaml) == SpriteDefaultsModel(
        draw_shadow=True, anchor_offset_y=12, elevation=40
    )
    # Companion image path probes .yaml cleanly
    assert load_sprite_manifest_defaults(manifest_path=png_companion) == SpriteDefaultsModel(
        draw_shadow=True, anchor_offset_y=12, elevation=40
    )
    # Missing or unreadable file returns engine defaults safely
    assert load_sprite_manifest_defaults(manifest_path=tmp_path / "missing.yaml") == SpriteDefaultsModel()


@pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-006", hash="a0db0")
def test_resolve_sprite_visuals_three_tier_precedence() -> None:
    """Verifies Scene override -> Manifest default -> Engine fallback precedence, including False and 0."""
    manifest_defaults = SpriteDefaultsModel(draw_shadow=True, anchor_offset_y=10, elevation=80)

    # 1. All None -> inherit from manifest defaults
    assert resolve_sprite_visuals(
        draw_shadow=None,
        anchor_offset_y=None,
        elevation=None,
        manifest_defaults=manifest_defaults,
    ) == ResolvedSpriteVisuals(draw_shadow=True, anchor_offset_y=10, elevation=80)

    # 2. Explicit False / 0 overrides non-default manifest values
    assert resolve_sprite_visuals(
        draw_shadow=False,
        anchor_offset_y=0,
        elevation=0,
        manifest_defaults=manifest_defaults,
    ) == ResolvedSpriteVisuals(draw_shadow=False, anchor_offset_y=0, elevation=0)

    # 3. Partial override mixes scene and manifest values
    assert resolve_sprite_visuals(
        draw_shadow=None,
        anchor_offset_y=4,
        elevation=None,
        manifest_defaults=manifest_defaults,
    ) == ResolvedSpriteVisuals(draw_shadow=True, anchor_offset_y=4, elevation=80)

    # 4. No manifest defaults -> engine fallbacks (False, 0, 0)
    assert resolve_sprite_visuals(
        draw_shadow=None,
        anchor_offset_y=None,
        elevation=None,
        manifest_defaults=None,
    ) == ResolvedSpriteVisuals(draw_shadow=False, anchor_offset_y=0, elevation=0)
