"""Unit tests for rendering.animation.models sprite manifest structures."""

import pytest
import yaml
from pydantic import ValidationError

from pacframework.rendering.animation.models import (
    AnimationConfigModel,
    FrameSizeModel,
    SpriteManifestModel,
    dump_sprite_manifest_yaml,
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
