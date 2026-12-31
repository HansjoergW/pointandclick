"""Unit tests for AnimatedSpriteDrawingModel and AnimatedSpriteDrawable."""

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
        scale=2.0,
        speed=120.0,
        movement={"type": "stationary", "position": [100.0, 50.0]},
    )

    assert model.draw_type == "animated_sprite"
    assert model.scale == 2.0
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
def test_animated_sprite_draw_shadow_default_false_and_override() -> None:
    """AnimatedSpriteDrawingModel defaults draw_shadow to False and propagates explicit True."""
    default_model = AnimatedSpriteDrawingModel(
        id="npc_default",
        image="sprites/player/hero.png",
        movement={"type": "stationary", "position": [100.0, 50.0]},
    )
    assert default_model.draw_shadow is False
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
