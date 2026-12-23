"""Cutscene Step Registry, Protocols, and Handlers.

Provides an extensible registry for cutscene step execution handlers,
supporting decoupled handler registration and composite flow orchestration.
"""

import logging
from collections.abc import Callable
from enum import Enum, auto
from typing import TYPE_CHECKING, Any, Protocol, TypeVar, runtime_checkable

from pacframework.core.narrative.cutscenes.models import CutsceneStepModel
from pacframework.core.navigation.geometry import Point, Polygon

if TYPE_CHECKING:
    from pacframework.core.scene.entities import Entity

logger = logging.getLogger(__name__)


class CutsceneState(Enum):
    """Lifecycle states of the CutsceneRunner state machine."""

    IDLE = auto()
    RUNNING_STEPS = auto()
    WAITING_FOR_ASYNC = auto()
    PAUSED = auto()
    COMPLETED = auto()


@runtime_checkable
class EntityResolver(Protocol):
    """Protocol for resolving entities and scene walkboxes."""

    def get_entity(self, *, entity_id: str) -> Entity | None:
        """Retrieve registered entity by ID.

        Args:
            entity_id: Identifier of the target entity.

        Returns:
            The resolved entity instance or None if not found.
        """
        ...

    def get_active_walkboxes(self) -> list[Polygon] | None:
        """Retrieve active scene walkbox polygons.

        Returns:
            List of active scene walkbox polygons, or None if unconstrained.
        """
        ...


@runtime_checkable
class CameraResolver(Protocol):
    """Protocol for interacting with the camera controller."""

    def zoom_to(self, *, target_zoom: float, duration: float = 0.0) -> None:
        """Interpolate camera zoom factor.

        Args:
            target_zoom: Target magnification zoom level.
            duration: Time in seconds for the zoom transition.
        """
        ...

    def reset_zoom(self, *, duration: float = 0.0) -> None:
        """Reset camera zoom to default 1.0.

        Args:
            duration: Time in seconds for the zoom reset transition.
        """
        ...

    def set_target(self, *, target: Any | tuple[float, float] | None) -> None:
        """Set camera tracking focus target.

        Args:
            target: Focus target entity or coordinates or None.
        """
        ...


@runtime_checkable
class CutsceneContext(Protocol):
    """Context passed to cutscene step handlers during execution."""

    @property
    def entity_resolver(self) -> EntityResolver:
        """Entity and walkbox resolver."""
        ...

    @property
    def camera_resolver(self) -> CameraResolver | None:
        """Optional camera controller resolver."""
        ...

    @property
    def entity_origins(self) -> dict[str, Point]:
        """Stored origin positions for entities prior to cutscene disruption."""
        ...

    @property
    def elapsed_time(self) -> float:
        """Total simulated cutscene playback time elapsed in seconds."""
        ...

    def trigger_dialog(self, *, dialog_payload: str, speaker_name: str | None = None) -> None:
        """Trigger narrative dialogue or Ink knot.

        Args:
            dialog_payload: Text or 'ink:knot' string.
            speaker_name: Optional speaker identifier string.
        """
        ...

    def is_dialog_active(self) -> bool:
        """Check if dialogue UI or story runner is currently presenting.

        Returns:
            True if dialogue is currently active, False otherwise.
        """
        ...

    def notify_step_finished(self) -> None:
        """Notify the cutscene runner that an asynchronous step has finished."""
        ...


class StepExecutionResultModel:
    """Status handle returned by step execution."""

    def __init__(self, *, is_complete: bool = True, wait_condition: Callable[[], bool] | None = None) -> None:
        """Initialize StepExecutionResultModel.

        Args:
            is_complete: Whether the step completed immediately.
            wait_condition: Optional callable returning True when the async step finishes.
        """
        self.is_complete: bool = is_complete
        self.wait_condition: Callable[[], bool] | None = wait_condition

    def check_finished(self) -> bool:
        """Check if the step has completed execution.

        Returns:
            True if execution has completed, False otherwise.
        """
        if self.is_complete:
            return True
        if self.wait_condition and self.wait_condition():
            self.is_complete = True
            return True
        return False


TStep = TypeVar("TStep", bound=CutsceneStepModel, contravariant=True)


class StepHandlerProtocol(Protocol[TStep]):
    """Protocol for cutscene step execution handlers."""

    def execute(self, *, step: TStep, context: CutsceneContext) -> StepExecutionResultModel:
        """Execute the step within the given cutscene context.

        Args:
            step: The strongly-typed cutscene step model.
            context: The execution context providing access to world subsystems.

        Returns:
            StepExecutionResultModel indicating immediate completion or an async wait condition.
        """
        ...


StepHandlerFn = Callable[..., StepExecutionResultModel]


class CutsceneStepRegistry:
    """Registry managing cutscene action step handlers."""

    def __init__(self, *, name: str = "cutscene_step") -> None:
        """Initialize CutsceneStepRegistry.

        Args:
            name: Registry identifier name.
        """
        self.name: str = name
        self._handlers: dict[str, StepHandlerFn] = {}

    def register(
        self,
        *,
        action: str,
        handler: StepHandlerFn | None = None,
    ) -> Callable[..., Any]:
        """Register a handler function for a cutscene action discriminator.

        Can be used as a decorator or direct registration call.

        Args:
            action: The step action discriminator string (e.g. 'walk_to', 'pause_entity').
            handler: Optional callable handler.

        Returns:
            The registered handler function or a decorator closure.
        """

        def decorator(*, target: StepHandlerFn) -> StepHandlerFn:
            self._handlers[action] = target
            return target

        if handler is not None:
            return decorator(target=handler)
        return lambda target: decorator(target=target)

    def has_handler(self, *, action: str) -> bool:
        """Check if a handler is registered for an action.

        Args:
            action: The step action discriminator string.

        Returns:
            True if registered, False otherwise.
        """
        return action in self._handlers

    def execute_step(self, *, step: CutsceneStepModel, context: CutsceneContext) -> StepExecutionResultModel:
        """Dispatch step execution to registered handler.

        Args:
            step: The cutscene step model.
            context: The cutscene execution context.

        Returns:
            StepExecutionResultModel handle.
        """
        action = step.action
        handler = self._handlers.get(action)
        if not handler:
            logger.warning("No handler registered for cutscene action '%s'. Skipping step.", action)
            return StepExecutionResultModel(is_complete=True)

        return handler(step=step, context=context)


# Global singleton instance
cutscene_step_registry: CutsceneStepRegistry = CutsceneStepRegistry()


def register_cutscene_step(
    *,
    action: str,
    handler: StepHandlerFn | None = None,
) -> Callable[..., Any]:
    """Register a cutscene action step handler on the global singleton registry.

    Args:
        action: Action discriminator identifier string.
        handler: Optional callable handler.

    Returns:
        The registered handler or decorator.
    """
    return cutscene_step_registry.register(action=action, handler=handler)


# Register built-in step handlers to populate the default registry
from pacframework.core.registries.cutscene_handlers import (  # ruff: ignore[module-import-not-at-top-of-file]
    register_default_cutscene_handlers,
)

register_default_cutscene_handlers(registry=cutscene_step_registry)

__all__ = [
    "CameraResolver",
    "CutsceneContext",
    "CutsceneState",
    "CutsceneStepRegistry",
    "EntityResolver",
    "StepExecutionResultModel",
    "StepHandlerFn",
    "StepHandlerProtocol",
    "cutscene_step_registry",
    "register_cutscene_step",
]
