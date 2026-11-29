"""Unit tests for rendering.animation.models sprite manifest structures."""

import pytest
from pydantic import ValidationError

from pacframework.rendering.animation.models import (
    AnimationConfigModel,
    FrameSizeModel,
    SpriteManifestModel,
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
