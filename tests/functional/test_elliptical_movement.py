import math

from pacframework.core.json.models import (
    MovingCharacterDrawingModel,
)
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.movement_controller import EllipseMovementController
from pacframework.core.scene.entities import MovingEntity


def test_ellipse_movement_controller_math():
    center = Point(x=100, y=100)
    controller = EllipseMovementController(center=center, radius_x=50.0, radius_y=30.0)
    entity = MovingEntity(x=150.0, y=100.0, speed=10.0)
    entity.movement_controller = controller

    assert entity.x == 150.0
    assert entity.y == 100.0

    # Linear speed is 10.0. The perimeter of the ellipse is roughly:
    # 2 * pi * sqrt((50^2 + 30^2)/2) = 2 * pi * sqrt(1700) = 259.0 pixels.
    # In 1.0 second, it should move 10 pixels, which is about 0.038 radians.
    entity.update(1.0)

    # Position should have shifted
    assert entity.x != 150.0 or entity.y != 100.0

    # The distance from center (x-100)^2/50^2 + (y-100)^2/30^2 should equal 1 (within floating point precision)
    val = ((entity.x - 100) / 50.0) ** 2 + ((entity.y - 100) / 30.0) ** 2
    assert math.isclose(val, 1.0, rel_tol=1e-5)

    # Tangent check: at theta > 0, dy > 0 (counter-clockwise) and dx < 0
    assert entity.facing_angle > 0


def test_parsing_generalized_character_json():
    # Test Ellipse movement parsing
    data_ellipse = {
        "id": "bat",
        "type": "moving_character",
        "image": "assets/sprites/animals/bat.json",
        "scale": 1.0,
        "speed": 80.0,
        "ground_offset": 50,
        "draw_shadow": False,
        "movement": {"type": "ellipse", "center": [400, 220], "radius_x": 120, "radius_y": 40},
    }

    model = MovingCharacterDrawingModel(**data_ellipse)
    assert model.draw_type == "moving_character"
    assert model.movement.movement_type == "ellipse"
    assert model.movement.center.x == 400
    assert model.movement.radius_x == 120.0
    assert model.draw_shadow is False

    # Test Patrol movement parsing
    data_patrol = {
        "id": "old_man",
        "type": "moving_character",
        "image": "assets/sprites/old_man/old_man_sheet.png",
        "scale": 1.5,
        "speed": 50.0,
        "ground_offset": -10,
        "movement": {"type": "patrol", "waypoints": [[390, 80], [230, 80]], "mode": "pingpong"},
    }

    model_patrol = MovingCharacterDrawingModel(**data_patrol)
    assert model_patrol.draw_type == "moving_character"
    assert model_patrol.movement.movement_type == "patrol"
    assert len(model_patrol.movement.waypoints) == 2
    assert model_patrol.movement.mode == "pingpong"
