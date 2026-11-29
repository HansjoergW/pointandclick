"""Functional unit tests for stationary movement controller and animated scenery rendering."""

import pytest

from pacframework.core.navigation.controllers.stationary import (
    StationaryMovementConfig,
    StationaryMovementController,
)
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.entities import MovingEntity
from pacframework.rendering.drawables.animated_sprite import (
    AnimatedSpriteDrawable,
    AnimatedSpriteDrawingModel,
)


def test_stationary_movement_config_model_parsing():
    """Verify StationaryMovementConfig schema parsing and defaults."""
    default_model = StationaryMovementConfig(
        type="stationary",
        position=PixelPoint(x=100, y=100),
    )
    assert default_model.action == "loop"

    model = StationaryMovementConfig(
        type="stationary",
        position=PixelPoint(x=410, y=360),
        action="loop",
    )
    assert model.movement_type == "stationary"
    assert model.position == PixelPoint(x=410, y=360)
    assert model.action == "loop"
    assert model.fps is None

    drawing_model = AnimatedSpriteDrawingModel(
        id="smoke",
        type="animated_sprite",
        image="assets/sprites/objects/smoke.json",
        scale=1.0,
        draw_shadow=False,
        movement=model,
    )
    assert drawing_model.id == "smoke"
    assert drawing_model.draw_shadow is False
    assert drawing_model.movement.movement_type == "stationary"


@pytest.mark.constraint("F-FW-NAVIGATION-MOVEMENT-004-C-003", hash="c345e")
def test_stationary_movement_controller_behavior():
    """Verify StationaryMovementController maintains position and sets action."""
    controller = StationaryMovementController(
        position=Point(x=150, y=250),
        action="smoke_loop",
        fps=12.0,
    )
    entity = MovingEntity(position=Point(x=0.0, y=0.0))
    entity.movement_controller = controller

    assert controller.is_moving is False
    assert controller.waypoints == [Point(x=150, y=250)]

    # Update advances anim_time and aligns coordinates
    entity.update(delta_time=0.5)
    assert entity.x == 150.0
    assert entity.y == 250.0
    assert entity.anim_time == 0.5
    assert entity.walk_fps == 12.0
    assert entity.current_action == "smoke_loop"
    assert entity.is_moving is False


def test_animated_sprite_drawable_with_stationary_movement():
    """Verify AnimatedSpriteDrawable initializes StationaryMovementController and scenery entity."""
    drawing_model = AnimatedSpriteDrawingModel(
        id="chimney_smoke",
        type="animated_sprite",
        image="assets/sprites/objects/smoke.json",
        scale=1.0,
        draw_shadow=False,
        movement=StationaryMovementConfig(
            type="stationary",
            position=PixelPoint(x=410, y=360),
            action="loop",
        ),
    )
    drawable = AnimatedSpriteDrawable(model=drawing_model)
    drawable._ensure_entity()

    assert drawable.entity is not None
    assert isinstance(drawable.entity, MovingEntity)
    assert drawable.entity.x == 410.0
    assert drawable.entity.y == 360.0
    assert drawable.entity.draw_shadow is False
    assert isinstance(drawable.entity.movement_controller, StationaryMovementController)

    drawable.update(delta_time=0.2)
    assert drawable.entity.anim_time == 0.2
    assert drawable.entity.current_action == "loop"
