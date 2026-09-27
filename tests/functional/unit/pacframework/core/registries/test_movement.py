from pydantic import BaseModel

from pacframework.core.navigation.controllers.base import MovementController
from pacframework.core.navigation.geometry import Point
from pacframework.core.navigation.protocols import NavigableEntity
from pacframework.core.registries.movement import movement_registry, register_movement


class DummyMovementConfig(BaseModel):
    speed: float = 10.0


class DummyMovementController(MovementController):
    def update(self, *, delta_time: float, entity: NavigableEntity) -> None:
        pass

    @property
    def is_moving(self) -> bool:
        return False

    @property
    def waypoints(self) -> list[Point]:
        return []

    @waypoints.setter
    def waypoints(self, value: list[Point]) -> None:
        pass


def test_register_movement():
    @register_movement(type_name="test_dummy_move", config_model=DummyMovementConfig)
    class DummyMove(DummyMovementController):
        pass

    assert movement_registry.has(type_name="test_dummy_move")
    assert movement_registry.get_config_model(type_name="test_dummy_move") == DummyMovementConfig
