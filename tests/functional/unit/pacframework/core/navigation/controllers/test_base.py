from pacframework.core.navigation.controllers.base import StaticMovementController
from pacframework.core.navigation.geometry import Point
from pacframework.core.scene.entities import MovingEntity


def test_static_movement_controller():
    entity = MovingEntity(position=Point(x=10.0, y=20.0))
    assert isinstance(entity.movement_controller, StaticMovementController)
    assert not entity.is_moving
    assert entity.waypoints == []

    entity.update(delta_time=0.1)
    assert entity.x == 10.0
    assert entity.y == 20.0
