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


@pytest.mark.constraint("F-FW-NAVIGATION-MOVEMENT-004-C-002", hash="faf5d")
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
        "ground_offset": 50,
        "draw_shadow": False,
        "movement": {
            "type": "ellipse",
            "center": [400, 220],
            "radius_x": 120,
            "radius_y": 40,
            "render_y_offset": 110.0,
            "render_y_offset_random": 25.0,
        },
    }

    model = AnimatedSpriteDrawingModel(**data_ellipse)
    assert model.draw_type == "animated_sprite"
    assert model.movement.movement_type == "ellipse"
    assert model.movement.center.x == 400
    assert model.movement.radius_x == 120.0
    assert model.effective_render_y_offset == 110.0
    assert getattr(model.movement, "render_y_offset_random", 0.0) == 25.0
    assert model.draw_shadow is False

    # Test Patrol movement parsing
    data_patrol = {
        "id": "old_man",
        "type": "animated_sprite",
        "image": "assets/sprites/old_man/old_man_sheet.png",
        "scale": 1.5,
        "speed": 50.0,
        "ground_offset": -10,
        "movement": {"type": "patrol", "waypoints": [[390, 80], [230, 80]], "mode": "pingpong"},
    }

    model_patrol = AnimatedSpriteDrawingModel(**data_patrol)
    assert model_patrol.draw_type == "animated_sprite"
    assert model_patrol.movement.movement_type == "patrol"
    assert len(model_patrol.movement.waypoints) == 2
    assert model_patrol.movement.mode == "pingpong"


def test_ellipse_movement_controller_with_render_y_offset_random():
    center = Point(x=200, y=200)
    base_render_y = 100.0
    random_max = 15.0
    controller = EllipseMovementController(
        center=center,
        radius_x=50.0,
        radius_y=30.0,
        render_y_offset=base_render_y,
        render_y_offset_random=random_max,
    )
    entity = MovingEntity(position=Point(x=250.0, y=200.0), speed=20.0, render_y_offset=base_render_y)
    entity.movement_controller = controller

    # Simulate multiple frames
    min_seen_render_y = float("inf")
    max_seen_render_y = float("-inf")

    for _ in range(200):
        entity.update(delta_time=0.05)

        # Ground Y must be EXACTLY on the mathematical ellipse (100% stable Z-order sorting!)
        expected_base_y = float(center.y) + 30.0 * math.sin(controller.theta)
        assert math.isclose(entity.y, expected_base_y, rel_tol=1e-5)

        # Render Y offset must stay strictly bounded within [base - random_max, base + random_max]
        assert base_render_y - random_max - 1e-5 <= entity.render_y_offset <= base_render_y + random_max + 1e-5
        min_seen_render_y = min(min_seen_render_y, entity.render_y_offset)
        max_seen_render_y = max(max_seen_render_y, entity.render_y_offset)

    # Over 200 steps with random decisions, render_y_offset should exhibit variation
    assert max_seen_render_y > min_seen_render_y or controller._current_y_offset != 0.0
