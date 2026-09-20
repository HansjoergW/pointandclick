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

        Args:
            type_name: The string identifier for this component type.
            config_model: Optional Pydantic config model class.
            factory: Optional factory callable to instantiate the component.

        Returns:
            None if registered directly, or decorator function if wrapping a class.

        Raises:
            ValueError: If neither config_model nor factory can be resolved.
        """

        def decorator(*, cls_or_func: Any) -> Any:
            """Inner decorator to register the target class or factory callable.

            Raises:
                ValueError: If config model or factory cannot be resolved.
            """
            resolved_config = config_model
            if resolved_config is None and isinstance(cls_or_func, type):
                for base in cls_or_func.__mro__:
                    if "config_model" in base.__dict__:
                        resolved_config = base.__dict__["config_model"]
                        break
            if resolved_config is None:
                raise ValueError(f"Cannot register '{type_name}' in '{self.name}': No config_model specified.")

            # If cls_or_func is a factory class with create_component method or is callable factory
            if factory is not None:
                resolved_factory = factory
            elif isinstance(cls_or_func, type) and "create_component" in cls_or_func.__dict__:
                resolved_factory = cls_or_func.__dict__["create_component"]
                if isinstance(resolved_factory, classmethod):
                    resolved_factory = cls_or_func.create_component
            elif callable(cls_or_func):
                resolved_factory = cls_or_func
            else:
                raise ValueError(f"Cannot register '{type_name}' in '{self.name}': No valid factory callable found.")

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
        """Retrieve component registration by type name.

        Args:
            type_name: The component identifier.

        Returns:
            The component registration metadata.

        Raises:
            KeyError: If the type is not registered.
        """
        if type_name not in self._registry:
            raise KeyError(f"Unknown component type '{type_name}' in registry '{self.name}'.")
        return self._registry[type_name]

    def has(self, *, type_name: str) -> bool:
        """Check whether a component type is registered.

        Args:
            type_name: The component identifier.

        Returns:
            True if type is registered, False otherwise.
        """
        return type_name in self._registry

    def get_config_model(self, *, type_name: str) -> type[TConfig]:
        """Get the Pydantic config model class for a registered type.

        Args:
            type_name: The component identifier.

        Returns:
            The Pydantic configuration model class.
        """
        return self.get_registration(type_name=type_name).config_model

    def create(self, *, config: TConfig, **kwargs: Any) -> TComponent:
        """Create a runtime component instance from its configuration model.

        Args:
            config: The validated Pydantic component configuration instance.
            **kwargs: Additional runtime arguments forwarded to the component factory.

        Returns:
            The created runtime component instance.

        Raises:
            ValueError: If no suitable component factory or registration exists for config.
        """
        # Match by registered config class
        for reg in self._registry.values():
            if isinstance(config, reg.config_model):
                return reg.factory(config=config, **kwargs)

        # Check model fields if present
        if isinstance(config, BaseModel):
            model_dump = config.model_dump()
            for key in ("movement_type", "draw_type", "type"):
                if key in model_dump and model_dump[key] in self._registry:
                    return self._registry[model_dump[key]].factory(config=config, **kwargs)

        raise ValueError(f"No component factory found for config model: {type(config)}")

    def parse_config(self, *, raw_dict: dict[str, Any], discriminator_key: str = "type") -> TConfig:
        """Parse raw dict data into the appropriate registered Pydantic config model.

        Args:
            raw_dict: Raw dictionary data.
            discriminator_key: Key name used to look up the registered type.

        Returns:
            The validated Pydantic model instance.

        Raises:
            ValueError: If the type identifier is missing or unknown.
        """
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
        """List all registered type names.

        Returns:
            A list of all registered string type names.
        """
        return list(self._registry.keys())
