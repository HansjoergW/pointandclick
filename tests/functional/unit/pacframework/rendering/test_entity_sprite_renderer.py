import math

import pytest

from pacframework.core.navigation.geometry import Direction, Point
from pacframework.core.scene.entities import MovingEntity
from pacframework.rendering.entity_sprite_renderer import EntitySpriteRenderer


def test_get_current_direction_angles():
    entity = MovingEntity(position=Point(x=0.0, y=0.0))

    # East (0 deg)
    entity.facing_angle = 0.0
    assert EntitySpriteRenderer.get_current_direction(entity=entity) == Direction.EAST

    # North (90 deg)
    entity.facing_angle = math.radians(90.0)
    assert EntitySpriteRenderer.get_current_direction(entity=entity) == Direction.NORTH

    # West (180 deg)
    entity.facing_angle = math.radians(180.0)
    assert EntitySpriteRenderer.get_current_direction(entity=entity) == Direction.WEST

    # South (270 deg)
    entity.facing_angle = math.radians(270.0)
    assert EntitySpriteRenderer.get_current_direction(entity=entity) == Direction.SOUTH


def test_draw_entity_vector_fallback():
    entity = MovingEntity(position=Point(x=100.0, y=150.0))
    entity.draw_shadow = True
    # Should execute vector fallback without raising
    EntitySpriteRenderer.draw_entity(entity=entity)


@pytest.mark.constraint("F-FW-SCENE-RENDERING-004-C-003", hash="23281")
def test_draw_entity_with_animator():
    from unittest.mock import MagicMock, patch

    entity = MovingEntity(position=Point(x=100.0, y=150.0))
    mock_animator = MagicMock()
    mock_animator.frame_width = 32
    mock_animator.frame_height = 32
    mock_texture = MagicMock()
    mock_animator.get_animation_textures.return_value = [mock_texture]
    mock_animator.get_idle_texture.return_value = mock_texture
    entity.animator = mock_animator

    with (
        patch("arcade.draw_rect_filled"),
        patch("arcade.draw_texture_rect") as mock_draw,
    ):
        # 1. Custom action
        entity.current_action = "attack"
        EntitySpriteRenderer.draw_entity(entity=entity)
        assert mock_draw.called

        # 2. Moving
        entity.current_action = None
        mock_controller = MagicMock()
        mock_controller.is_moving = True
        entity.movement_controller = mock_controller
        EntitySpriteRenderer.draw_entity(entity=entity)

        # 3. Idle / Wait
        mock_controller.is_moving = False
        EntitySpriteRenderer.draw_entity(entity=entity)


def test_draw_entity_non_uniform_base_size_with_perspective() -> None:
    """Verify EntitySpriteRenderer renders non-uniform base_width/base_height scaled uniformly by perspective."""
    from unittest.mock import MagicMock, patch

    from pacframework.core.scene.drawings import PerspectiveScalingModel

    entity = MovingEntity(
        position=Point(x=200.0, y=150.0),
        scale=1.0,
        base_width=128,
        base_height=64,
        perspective_scaling=PerspectiveScalingModel(y_near=100, scale_near=1.0, y_far=200, scale_far=0.5),
    )
    mock_animator = MagicMock()
    mock_animator.frame_width = 64
    mock_animator.frame_height = 64
    mock_texture = MagicMock()
    mock_animator.get_animation_textures.return_value = [mock_texture]
    mock_animator.get_idle_texture.return_value = mock_texture
    entity.animator = mock_animator

    with (
        patch("arcade.draw_rect_filled"),
        patch("arcade.draw_texture_rect") as mock_draw,
    ):
        EntitySpriteRenderer.draw_entity(entity=entity)
        mock_draw.assert_called_once()
        _, rect = mock_draw.call_args[0]
        # At y=150 (midpoint), perspective_factor = 0.75 -> width=128*0.75=96, height=64*0.75=48
        assert rect.width == pytest.approx(96.0)
        assert rect.height == pytest.approx(48.0)
        assert rect.left == pytest.approx(200.0 - 48.0)
        assert rect.bottom == pytest.approx(150.0)
