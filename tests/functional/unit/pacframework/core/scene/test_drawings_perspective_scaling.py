import math

import pytest

from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.drawings import PerspectiveScalingModel
from pacframework.core.scene.entities import MovingEntity
from pacframework.rendering.drawables.animated_sprite import (
    AnimatedSpriteDrawingModel,
)


@pytest.mark.constraint("F-FW-SCENE-RENDERING-003-C-002", hash="753ec")
def test_perspective_scaling_interpolation():
    ps = PerspectiveScalingModel(y_near=40, scale_near=1.0, y_far=80, scale_far=0.5)

    entity = MovingEntity(position=Point(x=100.0, y=40.0), speed=10.0, scale=1.0, perspective_scaling=ps)

    # At y_near = 40.0, scale must be exactly scale_near = 1.0
    assert math.isclose(entity.current_scale, 1.0)

    # At y_far = 80.0, scale must be exactly scale_far = 0.5
    entity.y = 80.0
    assert math.isclose(entity.current_scale, 0.5)

    # Clamping tests
    entity.y = 30.0
    assert math.isclose(entity.current_scale, 1.0)

    entity.y = 90.0
    assert math.isclose(entity.current_scale, 0.5)

    # Linear interpolation test at Y=60.0 (halfway between 40 and 80 should be 0.75)
    entity.y = 60.0
    assert math.isclose(entity.current_scale, 0.75)


def test_perspective_scaling_speed_modification():
    ps = PerspectiveScalingModel(y_near=40, scale_near=1.0, y_far=80, scale_far=0.5)

    entity = MovingEntity(position=Point(x=100.0, y=80.0), speed=10.0, scale=1.0, perspective_scaling=ps)

    # At Y=80.0, scale is 0.5. Since scale=1.0, scale_ratio is 0.5.
    # A movement controller should scale the update step.
    from pacframework.core.navigation.controllers.destination import (
        DestinationMovementController,
    )

    controller = DestinationMovementController()
    entity.movement_controller = controller
    # Set destination further away on X axis
    controller.set_destination(entity=entity, target=Point(x=200, y=80))

    # Perform update of 1.0 second. Speed=10.0, scale_ratio=0.5, expected move_step = 10.0 * 0.5 = 5.0 pixels.
    entity.update(delta_time=1.0)

    assert math.isclose(entity.x, 105.0)


def test_parsing_perspective_scaling_config():
    data = {
        "id": "rat",
        "type": "animated_sprite",
        "image": "assets/sprites/animals/rat.json",
        "scale": 1.0,
        "speed": 40.0,
        "ground_offset": 0,
        "draw_shadow": False,
        "perspective_scaling": {"y_near": 40.0, "scale_near": 1.0, "y_far": 80.0, "scale_far": 0.4},
        "movement": {"type": "patrol", "waypoints": [[70, 70], [60, 40]], "mode": "pingpong"},
    }

    model = AnimatedSpriteDrawingModel(**data)
    assert model.perspective_scaling is not None
    assert model.perspective_scaling.y_near == 40.0
    assert model.perspective_scaling.scale_far == 0.4
