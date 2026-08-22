"""Tests verifying the extensible ComponentRegistry and custom plug-in capabilities."""

from typing import Literal

from pydantic import BaseModel, Field

from pacframework.core.components.drawable import drawable_registry
from pacframework.core.components.movement import movement_registry
from pacframework.core.components.registry import ComponentRegistry
from pacframework.core.navigation.controllers.base import MovementController
from pacframework.core.navigation.geometry import Drawable, Point
from pacframework.core.scene.drawings import DrawingBaseModel
from pacframework.core.scene.entities import MovingEntity

# --- 1. Custom Movement Plugin Simulation ---


class CustomBounceMovementConfig(BaseModel):
    """Custom movement configuration model created outside the framework."""

    movement_type: Literal["custom_bounce"] = Field(default="custom_bounce", alias="type")
    bounce_height: float = Field(default=50.0)
    model_config = {"populate_by_name": True}


@movement_registry.register("custom_bounce", config_model=CustomBounceMovementConfig)
class CustomBounceMovementController(MovementController):
    """Custom movement controller implemented without modifying framework internals."""

    config_model = CustomBounceMovementConfig

    def __init__(self, bounce_height: float) -> None:
        self.bounce_height = bounce_height
        self._waypoints: list[Point] = []

    @classmethod
    def create_component(cls, config: CustomBounceMovementConfig, **kwargs: object) -> "CustomBounceMovementController":
        return cls(bounce_height=config.bounce_height)

    def update(self, delta_time: float, entity: MovingEntity) -> None:
        entity.y += 5.0

    @property
    def is_moving(self) -> bool:
        return True

    @property
    def waypoints(self) -> list[Point]:
        return self._waypoints

    @waypoints.setter
    def waypoints(self, value: list[Point]) -> None:
        self._waypoints = value


# --- 2. Custom Drawable Plugin Simulation ---


class CustomParticleDrawingModel(DrawingBaseModel):
    """Custom drawing model created outside the framework."""

    draw_type: Literal["custom_particles"] = Field(default="custom_particles", alias="type")
    particle_count: int = Field(default=100)


@drawable_registry.register("custom_particles", config_model=CustomParticleDrawingModel)
class CustomParticleRenderer(Drawable):
    """Custom renderer created without modifying framework internals."""

    config_model = CustomParticleDrawingModel

    def __init__(self, model: CustomParticleDrawingModel) -> None:
        self.model = model
        self.drawn = False

    @classmethod
    def create_component(cls, config: CustomParticleDrawingModel, **kwargs: object) -> "CustomParticleRenderer":
        return cls(model=config)

    def get_ground_pivot(self) -> int:
        return 0

    def draw(self) -> None:
        self.drawn = True


# --- 3. Tests ---


def test_movement_registry_dynamic_registration():
    """Verify custom movement type can be registered and parsed dynamically."""
    assert "custom_bounce" in movement_registry.list_types()

    raw_json = {"type": "custom_bounce", "bounce_height": 75.0}
    parsed = movement_registry.parse_config(raw_json)
    assert isinstance(parsed, CustomBounceMovementConfig)
    assert parsed.bounce_height == 75.0

    controller = movement_registry.create(parsed)
    assert isinstance(controller, CustomBounceMovementController)
    assert controller.bounce_height == 75.0


def test_drawable_registry_dynamic_registration():
    """Verify custom drawable type can be registered and instantiated dynamically."""
    assert "custom_particles" in drawable_registry.list_types()

    raw_json = {"type": "custom_particles", "particle_count": 250}
    parsed = drawable_registry.parse_config(raw_json)
    assert isinstance(parsed, CustomParticleDrawingModel)
    assert parsed.particle_count == 250

    renderer = drawable_registry.create(parsed)
    assert isinstance(renderer, CustomParticleRenderer)
    assert renderer.model.particle_count == 250
    assert renderer.get_ground_pivot() == 0
    renderer.draw()
    assert renderer.drawn is True


def test_component_registry_generic():
    """Verify ComponentRegistry generic instantiation and registration."""
    reg: ComponentRegistry[BaseModel, object] = ComponentRegistry(name="test_registry")
    assert reg.name == "test_registry"
    assert reg.list_types() == []
