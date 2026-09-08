"""Component system base and registries."""

from pacframework.core.registries.drawable import (
    DrawableFactory,
    drawable_registry,
    register_drawable,
)
from pacframework.core.registries.hotspot_action import (
    HotspotActionContext,
    HotspotActionHandler,
    HotspotActionRegistry,
    hotspot_action_registry,
    register_hotspot_action,
)
from pacframework.core.registries.ink_event import (
    InkEventContext,
    InkEventHandler,
    InkEventRegistry,
    ink_event_registry,
    register_ink_event,
)
from pacframework.core.registries.input import (
    InputActionContext,
    InputActionHandler,
    InputActionRegistry,
    KeyBinding,
    input_action_registry,
    register_input_action,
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
    "HotspotActionContext",
    "HotspotActionHandler",
    "HotspotActionRegistry",
    "InkEventContext",
    "InkEventHandler",
    "InkEventRegistry",
    "InputActionContext",
    "InputActionHandler",
    "InputActionRegistry",
    "KeyBinding",
    "MovementFactory",
    "drawable_registry",
    "hotspot_action_registry",
    "ink_event_registry",
    "input_action_registry",
    "movement_registry",
    "register_drawable",
    "register_hotspot_action",
    "register_ink_event",
    "register_input_action",
    "register_movement",
]
