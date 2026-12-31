import math

import pytest

from pacframework.core.navigation.controllers.ellipse import (
    EllipseMovementController,
)
from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.entities import MovingEntity
from pacframework.rendering.drawables.animated_sprite import (
    AnimatedSpriteDrawingModel,
)


@pytest.mark.constraint("F-FW-NAVIGATION-MOVEMENT-004-C-002", hash="c563a")
def test_ellipse_movement_controller_math():
    center = Point(x=100, y=100)
    controller = EllipseMovementController(center=center, radius_x=50.0, radius_y=30.0)
    entity = MovingEntity(position=Point(x=150.0, y=100.0), speed=10.0)
    entity.movement_controller = controller

    assert entity.x == 150.0
    assert entity.y == 100.0

    # Linear speed is 10.0. The perimeter of the ellipse is roughly:
    # 2 * pi * sqrt((50^2 + 30^2)/2) = 2 * pi * sqrt(1700) = 259.0 pixels.
    # In 1.0 second, it should move 10 pixels, which is about 0.038 radians.
    entity.update(delta_time=1.0)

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
        "type": "animated_sprite",
        "image": "assets/sprites/animals/bat.json",
        "scale": 1.0,
        "speed": 80.0,
        "anchor_offset_y": 5,
        "elevation": 110,
        "draw_shadow": False,
        "movement": {
            "type": "ellipse",
            "center": [400, 220],
            "radius_x": 120,
            "radius_y": 40,
            "elevation_drift": 25,
        },
    }

    model = AnimatedSpriteDrawingModel(**data_ellipse)
    assert model.draw_type == "animated_sprite"
    assert model.anchor_offset_y == 5
    assert model.elevation == 110
    assert model.movement.movement_type == "ellipse"
    assert model.movement.center.x == 400
    assert model.movement.radius_x == 120.0
    assert model.movement.elevation_drift == 25
    assert model.draw_shadow is False

    # Test Patrol movement parsing
    data_patrol = {
        "id": "old_man",
        "type": "animated_sprite",
        "image": "assets/sprites/old_man/old_man_sheet.png",
        "scale": 1.5,
        "speed": 50.0,
        "anchor_offset_y": 10,
        "movement": {"type": "patrol", "waypoints": [[390, 80], [230, 80]], "mode": "pingpong"},
    }

    model_patrol = AnimatedSpriteDrawingModel(**data_patrol)
    assert model_patrol.draw_type == "animated_sprite"
    assert model_patrol.anchor_offset_y == 10
    assert model_patrol.movement.movement_type == "patrol"
    assert len(model_patrol.movement.waypoints) == 2
    assert model_patrol.movement.mode == "pingpong"


def test_ellipse_movement_controller_with_elevation_drift():
    center = Point(x=200, y=200)
    drift_max = 15.0
    controller = EllipseMovementController(
        center=center,
        radius_x=50.0,
        radius_y=30.0,
        elevation_drift=drift_max,
    )
    entity = MovingEntity(position=Point(x=250.0, y=200.0), speed=20.0, elevation=100.0)
    entity.movement_controller = controller

    # Simulate multiple frames
    min_seen_drift = float("inf")
    max_seen_drift = float("-inf")

    for _ in range(200):
        entity.update(delta_time=0.05)

        # Ground Y must be EXACTLY on the mathematical ellipse (100% stable Z-order sorting!)
        expected_base_y = float(center.y) + 30.0 * math.sin(controller.theta)
        assert math.isclose(entity.y, expected_base_y, rel_tol=1e-5)

        # Dynamic drift written to entity.render_y_offset must stay strictly bounded within [-drift_max, +drift_max]
        assert -drift_max - 1e-5 <= entity.render_y_offset <= drift_max + 1e-5
        assert entity.elevation == 100.0
        min_seen_drift = min(min_seen_drift, entity.render_y_offset)
        max_seen_drift = max(max_seen_drift, entity.render_y_offset)

    # Over 200 steps with random decisions, dynamic drift should exhibit variation
    assert max_seen_drift > min_seen_drift or controller._current_y_offset != 0.0
