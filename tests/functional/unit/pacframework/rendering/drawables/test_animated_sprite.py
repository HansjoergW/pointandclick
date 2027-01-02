"""Unit tests for AnimatedSpriteDrawingModel and AnimatedSpriteDrawable."""

from pathlib import Path

import pytest

from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.rendering.drawables.animated_sprite import (
    AnimatedSpriteDrawable,
    AnimatedSpriteDrawingModel,
)


def test_animated_sprite_drawing_model_validation() -> None:
    """Verifies fields and movement dictionary parsing in AnimatedSpriteDrawingModel."""
    model = AnimatedSpriteDrawingModel(
        image="sprites/player/hero.png",
        width=128,
        height=96,
        speed=120.0,
        movement={"type": "stationary", "position": [100.0, 50.0]},
    )

    assert model.draw_type == "animated_sprite"
    assert model.width == 128
    assert model.height == 96
    assert model.speed == 120.0
    assert isinstance(model.movement, StationaryMovementConfig)
    assert model.movement.position == PixelPoint(x=100, y=50)


def test_animated_sprite_drawable_creation() -> None:
    """Verifies factory creation and entity spawning in AnimatedSpriteDrawable."""
    model = AnimatedSpriteDrawingModel(
        id="npc_guard",
        image="sprites/player/hero.png",
        movement={"type": "stationary", "position": [200.0, 100.0]},
    )

    drawable = AnimatedSpriteDrawable.create_component(config=model)
    assert drawable.model == model
    assert drawable.entity is None

    drawable.ensure_entity()
    assert drawable.entity is not None
    assert drawable.position == Point(x=200.0, y=100.0)
    assert drawable.get_ground_pivot() == 100
    assert drawable.entity.anchor_offset_y == 0.0
    assert drawable.entity.elevation == 0.0


@pytest.mark.constraint("F-FW-SCENE-RENDERING-004-C-006", hash="76ca5")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-006", hash="a0db0")
def test_animated_sprite_draw_shadow_default_false_and_override() -> None:
    """AnimatedSpriteDrawingModel defaults draw_shadow to None (resolving False) and propagates explicit True."""
    default_model = AnimatedSpriteDrawingModel(
        id="npc_default",
        image="sprites/player/hero.png",
        movement={"type": "stationary", "position": [100.0, 50.0]},
    )
    assert default_model.draw_shadow is None
    default_drawable = AnimatedSpriteDrawable.create_component(config=default_model)
    default_drawable.ensure_entity()
    assert default_drawable.entity is not None
    assert default_drawable.entity.draw_shadow is False

    shadow_model = AnimatedSpriteDrawingModel(
        id="npc_shadow",
        image="sprites/player/hero.png",
        movement={"type": "stationary", "position": [100.0, 50.0]},
        draw_shadow=True,
    )
    assert shadow_model.draw_shadow is True
    shadow_drawable = AnimatedSpriteDrawable.create_component(config=shadow_model)
    shadow_drawable.ensure_entity()
    assert shadow_drawable.entity is not None
    assert shadow_drawable.entity.draw_shadow is True


@pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-005", hash="7590d")
@pytest.mark.constraint("F-FW-SCENE-RENDERING-005-C-006", hash="a0db0")
def test_animated_sprite_inherits_manifest_defaults_and_respects_scene_overrides(tmp_path: Path) -> None:
    """AnimatedSpriteDrawable inherits defaults from ManifestSpriteSheet and applies explicit overrides."""
    manifest_file = tmp_path / "bat.yaml"
    manifest_file.write_text(
        "sprite_id: bat\n"
        "image: bat.png\n"
        "frame_size:\n  width: 32\n  height: 32\n"
        "defaults:\n  draw_shadow: true\n  anchor_offset_y: 8\n  elevation: 110\n"
        "animations:\n  loop:\n    fps: 6\n    frames: [0]\n",
        encoding="utf-8",
        newline="\n",
    )

    inherited_model = AnimatedSpriteDrawingModel(
        id="bat_inherited",
        image=str(manifest_file),
        movement={"type": "stationary", "position": [150.0, 90.0]},
    )
    inherited_drawable = AnimatedSpriteDrawable.create_component(config=inherited_model)
    inherited_drawable.ensure_entity()
    assert inherited_drawable.entity is not None
    assert inherited_drawable.entity.draw_shadow is True
    assert inherited_drawable.entity.anchor_offset_y == 8.0
    assert inherited_drawable.entity.elevation == 110.0

    override_model = AnimatedSpriteDrawingModel(
        id="bat_override",
        image=str(manifest_file),
        movement={"type": "stationary", "position": [150.0, 90.0]},
        draw_shadow=False,
        anchor_offset_y=0,
        elevation=0,
    )
    override_drawable = AnimatedSpriteDrawable.create_component(config=override_model)
    override_drawable.ensure_entity()
    assert override_drawable.entity is not None
    assert override_drawable.entity.draw_shadow is False
    assert override_drawable.entity.anchor_offset_y == 0.0
    assert override_drawable.entity.elevation == 0.0
