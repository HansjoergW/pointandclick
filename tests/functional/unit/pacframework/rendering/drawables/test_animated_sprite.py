"""Unit tests for AnimatedSpriteDrawingModel and AnimatedSpriteDrawable."""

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
    assert drawable.get_ground_pivot() == 90  # 100 + default ground_offset (-10)
