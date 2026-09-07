"""Component system base and registries."""

from pacframework.core.registries.drawable import (
    DrawableFactory,
    drawable_registry,
    register_drawable,
)
from pacframework.core.registries.ink_event import (
    InkEventContext,
    InkEventHandler,
    InkEventRegistry,
    ink_event_registry,
    register_ink_event,
)
from pacframework.core.registries.movement import (
    MovementFactory,
    movement_registry,
    register_movement,
)
from pacframework.core.registries.registry import ComponentRegistration, ComponentRegistry

__all__ = [
    "ComponentRegistration",
    "ComponentRegistry",
    "DrawableFactory",
    "InkEventContext",
    "InkEventHandler",
    "InkEventRegistry",
    "MovementFactory",
    "drawable_registry",
    "ink_event_registry",
    "movement_registry",
    "register_drawable",
    "register_ink_event",
    "register_movement",
]
