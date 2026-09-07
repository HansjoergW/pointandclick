"""Dynamic deserializer for polymorphic models registered in ComponentRegistry."""

from typing import Any

from pydantic import BaseModel, BeforeValidator

from pacframework.core.registries.registry import ComponentRegistry


def create_registry_validator(*, registry: ComponentRegistry[Any, Any], discriminator_key: str = "type") -> Any:
    """Create a Pydantic BeforeValidator that dispatches parsing to a ComponentRegistry.

    Args:
        registry: The ComponentRegistry to dispatch parsing to.
        discriminator_key: Key name used to look up the registered type.

    Returns:
        Pydantic BeforeValidator instance for field parsing.
    """

    def validator(*, v: Any) -> Any:
        if isinstance(v, BaseModel):
            return v
        if isinstance(v, dict):
            # Check for discriminator keys
            raw_type = v.get(discriminator_key) or v.get(f"{registry.name.lower()}_type") or v.get("draw_type")
            if raw_type and str(raw_type) in registry.list_types():
                return registry.parse_config(raw_dict=v, discriminator_key=discriminator_key)
        return v

    return BeforeValidator(lambda val: validator(v=val))
