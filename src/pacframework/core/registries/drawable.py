"""Drawable registry and protocol definitions."""

from collections.abc import Callable
from typing import Any

from pydantic import BaseModel

from pacframework.core.navigation.geometry import Drawable
from pacframework.core.registries.registry import ComponentRegistry

DrawableFactory = Callable[..., Drawable]

# Global registry for scenery drawings / renderers
drawable_registry: ComponentRegistry[BaseModel, Drawable] = ComponentRegistry(name="drawable")


def register_drawable(
    *,
    type_name: str,
    config_model: type[BaseModel] | None = None,
    factory: DrawableFactory | None = None,
) -> Any:
    """Register a drawable type in the global drawable_registry.

    Args:
        type_name: Unique identifier string for the drawable component type.
        config_model: Pydantic configuration model class.
        factory: Optional factory callable to instantiate the drawable.

    Returns:
        The registered component or decorator function.
    """
    return drawable_registry.register(type_name=type_name, config_model=config_model, factory=factory)
