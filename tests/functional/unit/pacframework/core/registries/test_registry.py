"""Tests verifying the extensible ComponentRegistry and custom plug-in capabilities."""

from typing import Literal

import pytest
from pydantic import BaseModel, Field

from pacframework.core.navigation.controllers.base import MovementController
from pacframework.core.navigation.geometry import Drawable, Point
from pacframework.core.navigation.protocols import NavigableEntity
from pacframework.core.registries.drawable import drawable_registry
from pacframework.core.registries.movement import movement_registry
from pacframework.core.registries.registry import ComponentRegistry
from pacframework.core.scene.drawings import DrawingBaseModel

# --- 1. Custom Movement Plugin Simulation ---


class CustomBounceMovementConfig(BaseModel):
    """Custom movement configuration model created outside the framework."""

    movement_type: Literal["custom_bounce"] = Field(default="custom_bounce", alias="type")
    bounce_height: float = Field(default=50.0)
    model_config = {"populate_by_name": True}


@movement_registry.register(type_name="custom_bounce", config_model=CustomBounceMovementConfig)
class CustomBounceMovementController(MovementController):
    """Custom movement controller implemented without modifying framework internals."""

    config_model = CustomBounceMovementConfig

    def __init__(self, *, bounce_height: float = 50.0) -> None:
        self.bounce_height = bounce_height
        self._waypoints: list[Point] = []

    @classmethod
    def create_component(
        cls, *, config: CustomBounceMovementConfig, **kwargs: object
    ) -> "CustomBounceMovementController":
        return cls(bounce_height=config.bounce_height)

    def update(self, *, delta_time: float, entity: NavigableEntity) -> None:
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


@drawable_registry.register(type_name="custom_particles", config_model=CustomParticleDrawingModel)
class CustomParticleRenderer(Drawable):
    """Custom renderer created without modifying framework internals."""

    config_model = CustomParticleDrawingModel

    def __init__(self, *, model: CustomParticleDrawingModel) -> None:
        self.model = model
        self.drawn = False

    @classmethod
    def create_component(cls, *, config: CustomParticleDrawingModel, **kwargs: object) -> "CustomParticleRenderer":
        return cls(model=config)

    def get_ground_pivot(self) -> int:
        return 0

    def draw(self) -> None:
        self.drawn = True


# --- 3. Tests ---


@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-005-C-002", hash="77884")
def test_movement_registry_dynamic_registration():
    """Verify custom movement type can be registered and parsed dynamically."""
    assert "custom_bounce" in movement_registry.list_types()

    raw_json = {"type": "custom_bounce", "bounce_height": 75.0}
    parsed = movement_registry.parse_config(raw_dict=raw_json)
    assert isinstance(parsed, CustomBounceMovementConfig)
    assert parsed.bounce_height == 75.0

    controller = movement_registry.create(config=parsed)
    assert isinstance(controller, CustomBounceMovementController)
    assert controller.bounce_height == 75.0


def test_drawable_registry_dynamic_registration():
    """Verify custom drawable type can be registered and instantiated dynamically."""
    assert "custom_particles" in drawable_registry.list_types()

    raw_json = {"type": "custom_particles", "particle_count": 250}
    parsed = drawable_registry.parse_config(raw_dict=raw_json)
    assert isinstance(parsed, CustomParticleDrawingModel)
    assert parsed.particle_count == 250

    renderer = drawable_registry.create(config=parsed)
    assert isinstance(renderer, CustomParticleRenderer)
    assert renderer.model.particle_count == 250
    assert renderer.get_ground_pivot() == 0
    renderer.draw()
    assert renderer.drawn is True


@pytest.mark.feature("F-FW-ENGINE-BOOTSTRAP-005", hash="362a7")
@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-005-C-001", hash="e332e")
@pytest.mark.constraint("F-FW-ENGINE-BOOTSTRAP-005-C-003", hash="a8eb6")
def test_component_registry_generic():
    """Verify ComponentRegistry generic instantiation and registration."""
    reg: ComponentRegistry[BaseModel, object] = ComponentRegistry(name="test_registry")
    assert reg.name == "test_registry"
    assert reg.list_types() == []

    # 1. Direct call registration without decorator
    reg.register(
        type_name="direct_type",
        config_model=CustomBounceMovementConfig,
        factory=lambda *, config, **kw: "direct_instance",
    )
    assert reg.has(type_name="direct_type")
    assert reg.get_config_model(type_name="direct_type") is CustomBounceMovementConfig

    # 2. Unknown registration lookup raises KeyError
    import pytest

    with pytest.raises(KeyError, match="Unknown component type 'non_existent'"):
        reg.get_registration(type_name="non_existent")

    # 3. Decorator without config_model raises ValueError
    with pytest.raises(ValueError, match="No config_model specified"):

        @reg.register(type_name="bad_type")
        class BadComponent:
            pass

    # 4. Decorator with invalid factory callable raises ValueError
    with pytest.raises(ValueError, match="No valid factory"):
        reg.register(type_name="bad_obj", config_model=CustomBounceMovementConfig)(12345)  # type: ignore[reportArgumentType]

    # 5. create matching by config class instance when type attribute is absent
    class BareConfig(BaseModel):
        num: int

    reg.register(type_name="bare", config_model=BareConfig, factory=lambda *, config, **kw: f"val_{config.num}")
    created = reg.create(config=BareConfig(num=42))
    assert created == "val_42"

    # 6. create with unknown config raises ValueError
    class UnregisteredConfig(BaseModel):
        pass

    with pytest.raises(ValueError, match="No component factory found"):
        reg.create(config=UnregisteredConfig())

    # 7. parse_config with missing or invalid type key raises ValueError
    with pytest.raises(ValueError, match="Missing or invalid type key"):
        reg.parse_config(raw_dict={"invalid_key": "val"})
