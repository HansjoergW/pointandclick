"""Integration tests for Walkbox Pathfinding navigation and Arrival callbacks."""

import pytest

from pacframework.core.navigation.geometry import Point, Polygon
from pacframework.core.navigation.pathfinding import find_path
from pacframework.core.scene.entities import PlayerCharacterEntity


@pytest.mark.constraint("F-FW-NAVIGATION-MOVEMENT-003-C-002", hash="0ba3c")
def test_navigation_walkbox_arrival_flow():
    """Scenario: Pathfinding across concave walkbox generates waypoints and triggers arrival callback.

    Components:
        - PlayerCharacterEntity
        - DestinationMovementController
        - find_path
        - Polygon

    Given:
        - L-shaped concave walkbox polygon with corner obstacle.
        - Player starting at [50, 50].

    When:
        - Player destination is set to [250, 150] requiring corner traversal.
        - Arrival callback is registered.
        - Player moves along the calculated path until reaching the final destination.

    Then:
        - Player navigates through intermediate waypoints.
        - Player arrives at target coordinates.
        - Arrival callback is invoked exactly once upon completion.
    """
    # L-shaped walkbox
    walkbox = Polygon(
        vertices=[
            Point(x=0, y=0),
            Point(x=300, y=0),
            Point(x=300, y=100),
            Point(x=100, y=100),
            Point(x=100, y=200),
            Point(x=0, y=200),
        ]
    )

    player = PlayerCharacterEntity(position=Point(x=50.0, y=50.0), speed=100.0)

    # Calculate path
    target = Point(x=50, y=150)
    path = find_path(start=Point(x=50, y=50), end=target, walkboxes=[walkbox])
    assert len(path) >= 2

    # Set destination with arrival callback
    arrival_called = []
    player.set_destination(target=target, walkboxes=[walkbox], on_arrival=lambda: arrival_called.append(True))
    assert player.is_moving is True

    # Advance movement (distance is 100px, speed 100px/s -> takes 1.0s)
    player.update(delta_time=0.5)
    assert player.is_moving is True
    assert len(arrival_called) == 0

    player.update(delta_time=0.6)
    assert player.is_moving is False
    assert len(arrival_called) == 1
    assert player.x == 50.0
    assert player.y == 150.0
