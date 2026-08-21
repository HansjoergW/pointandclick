"""Component system base and registries."""

from pacframework.core.components.drawable import (
    DrawableFactory,
    drawable_registry,
    register_drawable,
)
from pacframework.core.components.movement import (
    MovementFactory,
    movement_registry,
    register_movement,
)
from pacframework.core.components.registry import ComponentRegistration, ComponentRegistry

__all__ = [
    "ComponentRegistration",
    "ComponentRegistry",
    "DrawableFactory",
    "MovementFactory",
    "drawable_registry",
    "movement_registry",
    "register_drawable",
    "register_movement",
]
