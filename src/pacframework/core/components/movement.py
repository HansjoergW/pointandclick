from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel

from pacframework.core.components.registry import ComponentRegistry

if TYPE_CHECKING:
    from pacframework.core.navigation.controllers.base import MovementController

MovementFactory = Callable[..., "MovementController"]

# Global registry for movement patterns
movement_registry: ComponentRegistry[BaseModel, "MovementController"] = ComponentRegistry(name="movement")


def register_movement(
    *,
    type_name: str,
    config_model: type[BaseModel] | None = None,
    factory: MovementFactory | None = None,
) -> Any:
    """Register a movement type in the global movement_registry.

    Args:
        type_name: Unique identifier string for the movement controller type.
        config_model: Pydantic configuration model class.
        factory: Optional factory callable to instantiate the controller.

    Returns:
        The registered component or decorator function.
    """
    return movement_registry.register(type_name=type_name, config_model=config_model, factory=factory)
