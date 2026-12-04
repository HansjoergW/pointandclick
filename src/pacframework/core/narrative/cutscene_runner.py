"""Cutscene Runner — State machine and interpreter for declarative cutscene sequences."""

import logging
from collections.abc import Callable

from pacframework.core.events import CutsceneStartRequestedEvent, EventBus
from pacframework.core.narrative.cutscenes.models import CutsceneStepModel
from pacframework.core.navigation.geometry import Point
from pacframework.core.registries.cutscene import (
    CameraResolver,
    CutsceneContext,
    CutsceneState,
    CutsceneStepRegistry,
    EntityResolver,
    StepExecutionResultModel,
    cutscene_step_registry,
)

logger = logging.getLogger(__name__)


class _CutsceneContextImpl:
    """Internal implementation of CutsceneContext protocol."""

    def __init__(
        self,
        *,
        runner: "CutsceneRunner",
        entity_resolver: EntityResolver,
        camera_resolver: CameraResolver | None = None,
        dialog_trigger_fn: Callable[..., None] | None = None,
        is_dialog_active_fn: Callable[[], bool] | None = None,
    ) -> None:
        """Initialize _CutsceneContextImpl.

        Args:
            runner: The owner CutsceneRunner instance.
            entity_resolver: Resolver providing entity lookups and scene walkbox.
            camera_resolver: Optional camera controller resolver.
            dialog_trigger_fn: Callback to launch dialogue or evaluate Ink knots.
            is_dialog_active_fn: Callback checking if dialogue UI is active.
        """
        self._runner: CutsceneRunner = runner
        self._entity_resolver: EntityResolver = entity_resolver
        self._camera_resolver: CameraResolver | None = camera_resolver
        self._dialog_trigger_fn: Callable[..., None] | None = dialog_trigger_fn
        self._is_dialog_active_fn: Callable[[], bool] | None = is_dialog_active_fn
        self._entity_origins: dict[str, Point] = {}

    @property
    def entity_resolver(self) -> EntityResolver:
        """Entity and walkbox resolver."""
        return self._entity_resolver

    @property
    def camera_resolver(self) -> CameraResolver | None:
        """Optional camera controller resolver."""
        return self._camera_resolver

    @property
    def entity_origins(self) -> dict[str, Point]:
        """Stored origin positions for entities prior to cutscene disruption."""
        return self._entity_origins

    @property
    def elapsed_time(self) -> float:
        """Total simulated cutscene playback time elapsed in seconds."""
        return self._runner.elapsed_time

    def trigger_dialog(self, *, dialog_payload: str, speaker_name: str | None = None) -> None:
        """Trigger narrative dialogue or Ink knot.

        Args:
            dialog_payload: Text or 'ink:knot' string.
            speaker_name: Optional speaker identifier string.
        """
        if self._dialog_trigger_fn:
            self._dialog_trigger_fn(dialog_payload=dialog_payload, speaker_name=speaker_name)

    def is_dialog_active(self) -> bool:
        """Check if dialogue UI is currently open.

        Returns:
            True if dialogue is currently active, False otherwise.
        """
        if self._is_dialog_active_fn:
            return self._is_dialog_active_fn()
        return False

    def notify_step_finished(self) -> None:
        """Notify the cutscene runner that an asynchronous step has finished."""
        self._runner._on_step_notified()


class CutsceneRunner:
    """State machine and interpreter executing a sequence of cutscene steps."""

    def __init__(
        self,
        *,
        entity_resolver: EntityResolver,
        event_bus: EventBus,
        camera_resolver: CameraResolver | None = None,
        dialog_trigger_fn: Callable[..., None] | None = None,
        is_dialog_active_fn: Callable[[], bool] | None = None,
        registry: CutsceneStepRegistry | None = None,
    ) -> None:
        """Initialize CutsceneRunner.

        Args:
            entity_resolver: EntityResolver protocol instance.
            event_bus: EventBus instance for decoupled pub/sub event handling.
            camera_resolver: Optional CameraResolver protocol instance.
            dialog_trigger_fn: Callback to launch a dialogue (or evaluate Ink knot).
            is_dialog_active_fn: Callback to check if dialogue UI is currently open.
            registry: Optional CutsceneStepRegistry instance (defaults to global singleton).
        """
        self.entity_resolver: EntityResolver = entity_resolver
        self.event_bus: EventBus = event_bus
        self.camera_resolver: CameraResolver | None = camera_resolver
        self.dialog_trigger_fn: Callable[..., None] | None = dialog_trigger_fn
        self.is_dialog_active_fn: Callable[[], bool] | None = is_dialog_active_fn
        self.registry: CutsceneStepRegistry = registry or cutscene_step_registry

        self.current_cutscene_id: str | None = None
        self.steps: list[CutsceneStepModel] = []
        self.current_step_index: int = -1
        self.state: CutsceneState = CutsceneState.IDLE
        self.elapsed_time: float = 0.0
        self._current_step_result: StepExecutionResultModel | None = None
        self._context: _CutsceneContextImpl = _CutsceneContextImpl(
            runner=self,
            entity_resolver=self.entity_resolver,
            camera_resolver=self.camera_resolver,
            dialog_trigger_fn=self.dialog_trigger_fn,
            is_dialog_active_fn=self.is_dialog_active_fn,
        )

        self.event_bus.subscribe(
            event_type=CutsceneStartRequestedEvent,
            handler=self._handle_cutscene_start_requested,
        )

    def _handle_cutscene_start_requested(self, event: CutsceneStartRequestedEvent) -> None:  # ruff: ignore[too-many-positional-arguments]
        """Handle incoming CutsceneStartRequestedEvent from EventBus.

        Args:
            event: CutsceneStartRequestedEvent instance.
        """
        self.start_cutscene(cutscene_id=event.cutscene_id, steps=event.steps)

    @property
    def waiting_for_dialog(self) -> bool:
        """Compatibility property checking if cutscene is waiting for dialogue close."""
        return self.state == CutsceneState.WAITING_FOR_ASYNC and self.is_dialog_active()

    def is_dialog_active(self) -> bool:
        """Check if dialogue is active.

        Returns:
            True if dialogue is open, False otherwise.
        """
        if self.is_dialog_active_fn:
            return self.is_dialog_active_fn()
        return False

    def is_active(self) -> bool:
        """Check if a cutscene is currently playing.

        Returns:
            True if a cutscene sequence is active, False otherwise.
        """
        return self.state in (CutsceneState.RUNNING_STEPS, CutsceneState.WAITING_FOR_ASYNC)

    def start_cutscene(self, *, cutscene_id: str, steps: list[CutsceneStepModel]) -> None:
        """Start playing a named cutscene sequence.

        Args:
            cutscene_id: The identifier of the cutscene.
            steps: List of cutscene steps to execute.
        """
        if not steps:
            logger.warning("Attempted to start empty cutscene: %s", cutscene_id)
            return

        logger.info("Starting cutscene: %s (%d steps)", cutscene_id, len(steps))
        self.current_cutscene_id = cutscene_id
        self.steps = steps
        self.current_step_index = 0
        self.state = CutsceneState.RUNNING_STEPS
        self.elapsed_time = 0.0
        self._current_step_result = None
        self._context = _CutsceneContextImpl(
            runner=self,
            entity_resolver=self.entity_resolver,
            camera_resolver=self.camera_resolver,
            dialog_trigger_fn=self.dialog_trigger_fn,
            is_dialog_active_fn=self.is_dialog_active_fn,
        )

        self._execute_current_step()

    def stop_cutscene(self) -> None:
        """Stop/reset the current cutscene playback."""
        logger.info("Cutscene finished or stopped: %s", self.current_cutscene_id)
        self.current_cutscene_id = None
        self.steps = []
        self.current_step_index = -1
        self.state = CutsceneState.IDLE
        self.elapsed_time = 0.0
        self._current_step_result = None

    def skip_cutscene(self) -> None:
        """Skip remaining cutscene steps and restore entities."""
        if not self.is_active():
            return
        logger.info("Skipping active cutscene: %s", self.current_cutscene_id)
        self.stop_cutscene()

    def _execute_current_step(self) -> None:
        """Execute the logic for the current step at self.current_step_index."""
        if not self.is_active():
            return

        step = self.steps[self.current_step_index]
        logger.info("Executing cutscene step %d/%d: %s", self.current_step_index + 1, len(self.steps), step.action)

        result = self.registry.execute_step(step=step, context=self._context)
        self._current_step_result = result

        if result.check_finished():
            self._advance_step()
        else:
            self.state = CutsceneState.WAITING_FOR_ASYNC

    def _advance_step(self) -> None:
        """Move pointer to next step and trigger it."""
        self.current_step_index += 1
        if self.current_step_index < len(self.steps):
            self.state = CutsceneState.RUNNING_STEPS
            self._execute_current_step()
        else:
            self.state = CutsceneState.COMPLETED
            self.stop_cutscene()

    def _on_step_notified(self) -> None:
        """Callback invoked immediately when an async step notifies completion."""
        if (
            self.state == CutsceneState.WAITING_FOR_ASYNC
            and self._current_step_result
            and self._current_step_result.check_finished()
        ):
            logger.debug("Cutscene step completed via direct notification, advancing.")
            self._current_step_result = None
            self._advance_step()

    def update(self, *, delta_time: float) -> None:
        """Tick cutscene runner wait conditions and state transitions.

        Args:
            delta_time: Elapsed frame time in seconds.
        """
        if not self.is_active():
            return

        if delta_time > 0.0:
            self.elapsed_time += delta_time

        if (
            self.state == CutsceneState.WAITING_FOR_ASYNC
            and self._current_step_result
            and self._current_step_result.check_finished()
        ):
            logger.debug("Cutscene step async wait condition completed, advancing.")
            self._current_step_result = None
            self._advance_step()


__all__ = [
    "CameraResolver",
    "CutsceneContext",
    "CutsceneRunner",
    "CutsceneState",
    "EntityResolver",
]
