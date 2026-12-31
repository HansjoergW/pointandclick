import pytest

from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig, PatrolMovementController
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.entities import MovingEntity
from pacframework.rendering.drawables.animated_sprite import (
    AnimatedSpriteDrawingModel,
)


def test_patrol_path_parsing():
    waypoints = [PixelPoint(x=100, y=50), PixelPoint(x=200, y=50)]
    movement = PatrolMovementConfig(type="patrol", waypoints=waypoints, mode="pingpong")
    drawing = AnimatedSpriteDrawingModel(
        type="animated_sprite",
        image="assets/sprites/old_man/old_man_sheet.png",
        movement=movement,
        speed=100.0,
    )
    assert isinstance(drawing.movement, PatrolMovementConfig)
    assert drawing.movement.mode == "pingpong"
    assert len(drawing.movement.waypoints) == 2
    assert drawing.speed == 100.0
    assert drawing.draw_shadow is False

    # Test drawing shadow explicit opt-in
    drawing_with_shadow = AnimatedSpriteDrawingModel(
        type="animated_sprite",
        image="assets/sprites/old_man/old_man_sheet.png",
        movement=movement,
        speed=100.0,
        draw_shadow=True,
    )
    assert drawing_with_shadow.draw_shadow is True


@pytest.mark.feature("F-FW-NAVIGATION-MOVEMENT-004", hash="4738d")
@pytest.mark.constraint("F-FW-NAVIGATION-MOVEMENT-004-C-001", hash="3f563")
def test_moving_entity_patrol_pingpong():
    patrol_path = [Point(x=100, y=50), Point(x=200, y=50)]
    controller = PatrolMovementController(patrol_path=patrol_path, patrol_mode="pingpong")
    char = MovingEntity(
        position=Point(x=100.0, y=50.0),
        speed=100.0,
        movement_controller=controller,
    )

    # Initial state: moving towards first waypoint
    assert char.x == 100.0
    assert char.waypoints == [Point(x=100, y=50)]

    # Update 0.1 seconds -> reached target since start point matches
    char.update(delta_time=0.1)
    # Reaches 100, 50, then selects next waypoint based on index transition (forward to 200, 50)
    assert char.waypoints == [Point(x=200, y=50)]

    # Move to (200, 50)
    char.update(delta_time=1.0)  # speed is 100, distance is 100. Should reach it.
    assert char.x == 200.0
    # On reach (200, 50), n=2, index is 1. Pingpong direction reverses: next index = 1 - 1 = 0 (100, 50)
    assert char.waypoints == [Point(x=100, y=50)]


def test_moving_entity_patrol_loop():
    patrol_path = [Point(x=100, y=50), Point(x=200, y=50)]
    controller = PatrolMovementController(patrol_path=patrol_path, patrol_mode="loop")
    char = MovingEntity(
        position=Point(x=100.0, y=50.0),
        speed=100.0,
        movement_controller=controller,
    )
    assert char.waypoints == [Point(x=100, y=50)]
    char.update(delta_time=0.1)
    assert char.waypoints == [Point(x=200, y=50)]
    char.update(delta_time=1.0)
    assert char.x == 200.0
    # On reach (200, 50) in loop mode: (1 + 1) % 2 = 0 -> (100, 50)
    assert char.waypoints == [Point(x=100, y=50)]
