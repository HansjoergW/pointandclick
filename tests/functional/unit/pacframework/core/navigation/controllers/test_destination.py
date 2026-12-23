import pytest

from pacframework.core.navigation.controllers.base import StaticMovementController
from pacframework.core.navigation.controllers.destination import DestinationMovementController
from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.scene.entities import PlayerCharacterEntity


@pytest.mark.feature("F-FW-NAVIGATION-MOVEMENT-003", hash="96e3d")
@pytest.mark.constraint("F-FW-NAVIGATION-MOVEMENT-003-C-001", hash="faca4")
def test_destination_movement_controller():
    player = PlayerCharacterEntity(position=Point(x=10.0, y=10.0), speed=100.0)
    assert isinstance(player.movement_controller, DestinationMovementController)

    arrival_called = False

    def on_arrival():
        nonlocal arrival_called
        arrival_called = True

    walkbox = Polygon(vertices=[Point(x=0, y=0), Point(x=200, y=0), Point(x=200, y=200), Point(x=0, y=200)])
    player.set_destination(target=Point(x=110, y=10), walkboxes=[walkbox], on_arrival=on_arrival)

    assert player.is_moving
    assert len(player.waypoints) > 0

    # Distance is 100, speed is 100, so 1.0 seconds is needed
    player.update(delta_time=0.5)
    assert player.x == 60.0
    assert not arrival_called

    player.update(delta_time=0.5)
    assert player.x == 110.0
    assert arrival_called
    assert not player.is_moving


@pytest.mark.constraint("F-FW-NAVIGATION-MOVEMENT-003-C-003", hash="0e17b")
def test_swapping_controllers():
    player = PlayerCharacterEntity(position=Point(x=10.0, y=10.0), speed=100.0)
    assert isinstance(player.movement_controller, DestinationMovementController)

    # Move player
    walkbox = Polygon(vertices=[Point(x=0, y=0), Point(x=200, y=0), Point(x=200, y=200), Point(x=0, y=200)])
    player.set_destination(target=Point(x=110, y=10), walkboxes=[walkbox])
    assert player.is_moving

    # Temporarily freeze player by swapping controller
    player.movement_controller = StaticMovementController()
    assert not player.is_moving
    player.update(delta_time=1.0)
    assert player.x == 10.0

    # Swap back
    dest_controller = DestinationMovementController()
    player.movement_controller = dest_controller
    dest_controller.set_destination(entity=player, target=Point(x=110, y=10), walkboxes=[walkbox])
    assert player.is_moving
    player.update(delta_time=1.0)
    assert player.x == 110.0
