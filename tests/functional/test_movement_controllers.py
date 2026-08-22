from pacframework.core.navigation.controllers.base import StaticMovementController
from pacframework.core.navigation.controllers.destination import (
    DestinationMovementController,
)
from pacframework.core.navigation.controllers.patrol import (
    PatrolMovementController,
)
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.entities import MovingEntity, PlayerCharacterEntity


def test_static_movement_controller():
    entity = MovingEntity(x=10.0, y=20.0)
    assert isinstance(entity.movement_controller, StaticMovementController)
    assert not entity.is_moving
    assert entity.waypoints == []

    entity.update(0.1)
    assert entity.x == 10.0
    assert entity.y == 20.0


def test_destination_movement_controller():
    player = PlayerCharacterEntity(x=10.0, y=10.0, speed=100.0)
    assert isinstance(player.movement_controller, DestinationMovementController)

    arrival_called = False

    def on_arrival():
        nonlocal arrival_called
        arrival_called = True

    walkbox = Polygon(vertices=[Point(x=0, y=0), Point(x=200, y=0), Point(x=200, y=200), Point(x=0, y=200)])
    player.set_destination(Point(x=110, y=10), walkbox, on_arrival)

    assert player.is_moving
    assert len(player.waypoints) > 0

    # Distance is 100, speed is 100, so 1.0 seconds is needed
    player.update(0.5)
    assert player.x == 60.0
    assert not arrival_called

    player.update(0.5)
    assert player.x == 110.0
    assert arrival_called
    assert not player.is_moving


def test_patrol_movement_controller():
    waypoints = [Point(x=10.0, y=10.0), Point(x=110.0, y=10.0)]
    controller = PatrolMovementController(waypoints, patrol_mode="pingpong")
    npc = MovingEntity(x=10.0, y=10.0, speed=100.0, movement_controller=controller)
    assert isinstance(npc.movement_controller, PatrolMovementController)

    assert npc.is_moving
    assert npc.waypoints == [Point(x=10.0, y=10.0)]

    # Initial update reaches first waypoint (since it spawns there)
    npc.update(0.1)
    assert npc.waypoints == [Point(x=110.0, y=10.0)]

    # Update moves towards (110, 10)
    npc.update(0.5)
    assert npc.x == 60.0

    npc.update(0.5)
    assert npc.x == 110.0
    # Reaches waypoint, switches to pingpong next waypoint (10, 10)
    assert npc.waypoints == [Point(x=10.0, y=10.0)]


def test_swapping_controllers():
    player = PlayerCharacterEntity(x=10.0, y=10.0, speed=100.0)
    assert isinstance(player.movement_controller, DestinationMovementController)

    # Move player
    walkbox = Polygon(vertices=[Point(x=0, y=0), Point(x=200, y=0), Point(x=200, y=200), Point(x=0, y=200)])
    player.set_destination(Point(x=110, y=10), walkbox)
    assert player.is_moving

    # Temporarily freeze player by swapping controller
    player.movement_controller = StaticMovementController()
    assert not player.is_moving
    player.update(1.0)
    assert player.x == 10.0

    # Swap back
    dest_controller = DestinationMovementController()
    player.movement_controller = dest_controller
    dest_controller.set_destination(player, Point(x=110, y=10), walkbox)
    assert player.is_moving
    player.update(1.0)
    assert player.x == 110.0
