import math

from pacframework.core.scene.entities import MovingEntity
from pacframework.rendering.animation import AnimationDirection
from pacframework.rendering.entity_sprite_renderer import EntitySpriteRenderer


def test_get_current_direction_angles():
    entity = MovingEntity(x=0.0, y=0.0)

    # East (0 deg)

    entity.facing_angle = 0.0
    assert EntitySpriteRenderer.get_current_direction(entity) == AnimationDirection.EAST

    # North (90 deg)
    entity.facing_angle = math.radians(90.0)
    assert EntitySpriteRenderer.get_current_direction(entity) == AnimationDirection.NORTH

    # West (180 deg)
    entity.facing_angle = math.radians(180.0)
    assert EntitySpriteRenderer.get_current_direction(entity) == AnimationDirection.WEST

    # South (270 deg)
    entity.facing_angle = math.radians(270.0)
    assert EntitySpriteRenderer.get_current_direction(entity) == AnimationDirection.SOUTH
