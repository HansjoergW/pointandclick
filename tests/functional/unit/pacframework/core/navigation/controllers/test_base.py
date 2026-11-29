import pytest

from pacframework.core.navigation.controllers.base import BaseMovementConfig, StaticMovementController
from pacframework.core.navigation.controllers.destination import DestinationMovementConfig
from pacframework.core.navigation.controllers.ellipse import EllipseMovementConfig
from pacframework.core.navigation.controllers.patrol import PatrolMovementConfig
from pacframework.core.navigation.controllers.stationary import StationaryMovementConfig
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.entities import MovingEntity


def test_static_movement_controller():
    entity = MovingEntity(position=Point(x=10.0, y=20.0))
    assert isinstance(entity.movement_controller, StaticMovementController)
    assert not entity.is_moving
    assert entity.waypoints == []

    entity.update(delta_time=0.1)
    assert entity.x == 10.0
    assert entity.y == 20.0


@pytest.mark.constraint("F-FW-NAVIGATION-MOVEMENT-004-C-004", hash="ea013")
def test_base_movement_config_polymorphic_spawn():
    base_cfg = BaseMovementConfig(render_y_offset=5)
    assert base_cfg.render_y_offset == 5
    assert base_cfg.get_initial_spawn_position() == Point(x=0.0, y=0.0)

    patrol_cfg = PatrolMovementConfig(waypoints=[PixelPoint(x=12, y=34), PixelPoint(x=56, y=78)])
    assert patrol_cfg.render_y_offset == 0
    assert patrol_cfg.get_initial_spawn_position() == Point(x=12.0, y=34.0)

    empty_patrol = PatrolMovementConfig(waypoints=[])
    assert empty_patrol.get_initial_spawn_position() == Point(x=0.0, y=0.0)

    ellipse_cfg = EllipseMovementConfig(center=PixelPoint(x=100, y=200), radius_x=50, radius_y=25)
    assert ellipse_cfg.get_initial_spawn_position() == Point(x=150.0, y=200.0)

    stationary_cfg = StationaryMovementConfig(position=PixelPoint(x=42, y=84))
    assert stationary_cfg.get_initial_spawn_position() == Point(x=42.0, y=84.0)

    dest_cfg_with_target = DestinationMovementConfig(target=PixelPoint(x=77, y=99))
    assert dest_cfg_with_target.get_initial_spawn_position() == Point(x=77.0, y=99.0)

    dest_cfg_empty = DestinationMovementConfig(target=None)
    assert dest_cfg_empty.get_initial_spawn_position() == Point(x=0.0, y=0.0)
