"""Generic component registry infrastructure for extensible framework modules."""

import logging
from collections.abc import Callable
from typing import Any, TypeVar

from pydantic import BaseModel

logger = logging.getLogger(__name__)

TConfig = TypeVar("TConfig", bound=BaseModel)
TComponent = TypeVar("TComponent")
FactoryCallable = Callable[..., TComponent]


class ComponentRegistration[TConfig: BaseModel, TComponent]:
    """Holds metadata and factory function for a registered component."""

    def __init__(
        self,
        *,
        type_name: str,
        config_model: type[TConfig],
        factory: FactoryCallable[TComponent],
    ) -> None:
        self.type_name = type_name
        self.config_model = config_model
        self.factory = factory


class ComponentRegistry[TConfig: BaseModel, TComponent]:
    """Registry managing components with their Pydantic config models and factories."""

    def __init__(self, *, name: str) -> None:
        self.name = name
        self._registry: dict[str, ComponentRegistration[Any, Any]] = {}

    def register(
        self,
        *,
        type_name: str,
        config_model: type[TConfig] | None = None,
        factory: FactoryCallable[TComponent] | None = None,
    ) -> Any:
        """Register a component type.

        Can be used as a direct method or as a class/function decorator.
        """

        def decorator(*, cls_or_func: Any) -> Any:
            nonlocal config_model, factory
            resolved_config = config_model or getattr(cls_or_func, "config_model", None)
            if resolved_config is None:
                raise ValueError(f"Cannot register '{type_name}' in '{self.name}': No config_model specified.")

            # If cls_or_func is a factory class with create_* method or is callable factory
            if factory is not None:
                resolved_factory = factory
            elif hasattr(cls_or_func, "create_component"):
                resolved_factory = cls_or_func.create_component
            elif callable(cls_or_func):
                resolved_factory = cls_or_func
            else:
                raise ValueError(
                    f"Cannot register '{type_name}' in '{self.name}': No valid factory or callable provided."
                )

            self._registry[type_name] = ComponentRegistration(
                type_name=type_name,
                config_model=resolved_config,  # type: ignore[reportArgumentType]
                factory=resolved_factory,  # type: ignore[reportArgumentType]
            )
            logger.debug("Registered component '%s' in registry '%s'", type_name, self.name)
            return cls_or_func

        if config_model is not None and factory is not None:
            self._registry[type_name] = ComponentRegistration(
                type_name=type_name,
                config_model=config_model,
                factory=factory,
            )
            logger.debug("Registered component '%s' in registry '%s'", type_name, self.name)
            return None

        # Return a callable that accepts the decorated class positionally from Python decorator syntax
        return lambda target: decorator(cls_or_func=target)

    def get_registration(self, *, type_name: str) -> ComponentRegistration[TConfig, TComponent]:
        """Retrieve component registration by type name."""
        if type_name not in self._registry:
            raise KeyError(f"Unknown component type '{type_name}' in registry '{self.name}'.")
        return self._registry[type_name]

    def has(self, *, type_name: str) -> bool:
        """Check whether a component type is registered."""
        return type_name in self._registry

    def get_config_model(self, *, type_name: str) -> type[TConfig]:
        """Get the Pydantic config model class for a registered type."""
        return self.get_registration(type_name=type_name).config_model

    def create(self, *, config: TConfig, **kwargs: Any) -> TComponent:
        """Create a runtime component instance from its configuration model."""
        # Find registration by config type or type discriminator field
        type_name = getattr(config, "movement_type", getattr(config, "draw_type", None))
        if type_name is None:
            # Match by config class
            for reg in self._registry.values():
                if isinstance(config, reg.config_model):
                    return reg.factory(config=config, **kwargs)
            raise ValueError(f"No component factory found for config model: {type(config)}")

        registration = self.get_registration(type_name=str(type_name))
        return registration.factory(config=config, **kwargs)

    def parse_config(self, *, raw_dict: dict[str, Any], discriminator_key: str = "type") -> TConfig:
        """Parse raw dict data into the appropriate registered Pydantic config model."""
        type_name = raw_dict.get(discriminator_key) or raw_dict.get(f"{self.name.lower()}_type")
        if not type_name or str(type_name) not in self._registry:
            available = list(self._registry.keys())
            raise ValueError(
                f"Cannot parse config in '{self.name}': Missing or invalid type key '{type_name}' "
                f"(available: {available})"
            )
        model_cls = self.get_config_model(type_name=str(type_name))
        return model_cls.model_validate(raw_dict)

    def list_types(self) -> list[str]:
        """List all registered type names."""
        return list(self._registry.keys())
