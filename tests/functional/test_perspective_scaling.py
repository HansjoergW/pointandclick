import math

from pacframework.core.json.models import MovingCharacterDrawingModel, PerspectiveScalingModel
from pacframework.core.scene.entities import MovingEntity


def test_perspective_scaling_interpolation():
    ps = PerspectiveScalingModel(y_near=40.0, scale_near=1.0, y_far=80.0, scale_far=0.5)

    entity = MovingEntity(x=100.0, y=40.0, speed=10.0, scale=1.0, perspective_scaling=ps)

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

    # Non-linear test at Y=60.0
    # a = (1.0/0.5 - 1.0/1.0) / (80.0 - 40.0) = (2.0 - 1.0) / 40.0 = 1.0/40.0 = 0.025
    # b = 1.0/1.0 - a * 40.0 = 1.0 - 0.025 * 40.0 = 0.0
    # For Y=60.0, scale(60.0) = 1.0 / (0.025 * 60.0 + 0.0) = 1.0 / 1.5 = 0.6666...
    entity.y = 60.0
    assert math.isclose(entity.current_scale, 1.0 / 1.5)


def test_perspective_scaling_speed_modification():
    ps = PerspectiveScalingModel(y_near=40.0, scale_near=1.0, y_far=80.0, scale_far=0.5)

    entity = MovingEntity(x=100.0, y=80.0, speed=10.0, scale=1.0, perspective_scaling=ps)

    # At Y=80.0, scale is 0.5. Since scale=1.0, scale_ratio is 0.5.
    # A movement controller should scale the update step.
    # Let's test that DestinationMovementController uses scale_ratio.
    from pacframework.core.navigation.geometry import Point
    from pacframework.core.navigation.movement_controller import DestinationMovementController

    controller = DestinationMovementController()
    entity.movement_controller = controller
    # Set destination further away on X axis
    controller.set_destination(entity, Point(x=200, y=80))

    # Perform update of 1.0 second. Speed=10.0, scale_ratio=0.5, expected move_step = 10.0 * 0.5 = 5.0 pixels.
    entity.update(1.0)

    assert math.isclose(entity.x, 105.0)


def test_parsing_perspective_scaling_config():
    data = {
        "id": "rat",
        "type": "moving_character",
        "image": "assets/sprites/animals/rat.json",
        "scale": 1.0,
        "speed": 40.0,
        "ground_offset": 0,
        "draw_shadow": False,
        "perspective_scaling": {"y_near": 40.0, "scale_near": 1.0, "y_far": 80.0, "scale_far": 0.4},
        "movement": {"type": "patrol", "waypoints": [[70, 70], [60, 40]], "mode": "pingpong"},
    }

    model = MovingCharacterDrawingModel(**data)
    assert model.perspective_scaling is not None
    assert model.perspective_scaling.y_near == 40.0
    assert model.perspective_scaling.scale_far == 0.4
