"""Drawable registry and protocol definitions."""

from collections.abc import Callable
from typing import Any

from pydantic import BaseModel

from pacframework.core.components.registry import ComponentRegistry
from pacframework.core.navigation.geometry import Drawable

DrawableFactory = Callable[..., Drawable]

# Global registry for scenery drawings / renderers
drawable_registry: ComponentRegistry[BaseModel, Drawable] = ComponentRegistry(name="drawable")


def register_drawable(
    *,
    type_name: str,
    config_model: type[BaseModel] | None = None,
    factory: DrawableFactory | None = None,
) -> Any:
    """Register a drawable type in the global drawable_registry."""
    return drawable_registry.register(type_name=type_name, config_model=config_model, factory=factory)
