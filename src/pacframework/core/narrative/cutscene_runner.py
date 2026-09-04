"""Cutscene Runner — State machine and interpreter for declarative cutscene sequences."""

import logging
from collections.abc import Callable
from typing import Any, Protocol

from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepCameraReset,
    CutsceneStepCameraZoom,
    CutsceneStepFaceEntity,
    CutsceneStepModel,
    CutsceneStepPauseEntity,
    CutsceneStepResumeEntity,
    CutsceneStepStartDialog,
    CutsceneStepWalkTo,
)
from pacframework.core.navigation.geometry import (
    Point,
    Polygon,
)

logger = logging.getLogger(__name__)


class EntityResolver(Protocol):
    """Protocol for resolving entities and walkboxes without importing scene_manager."""

    def get_entity(self, *, entity_id: str) -> Any | None:
        """Retrieve registered entity by ID.

        Args:
            entity_id: The unique identifier string of the entity.

        Returns:
            The resolved entity instance or None if not found.
        """
        ...

    def get_walkbox(self) -> Polygon | None:
        """Retrieve active scene walkbox.

        Returns:
            The active scene walkbox polygon or None.
        """
        ...


class CameraResolver(Protocol):
    """Protocol for interacting with camera controller from cutscenes."""

    def zoom_to(self, *, target_zoom: float, duration: float = 0.0) -> None:
        """Interpolate camera zoom.

        Args:
            target_zoom: Target zoom magnification factor.
            duration: Time in seconds for the zoom transition.
        """
        ...

    def reset_zoom(self, *, duration: float = 0.0) -> None:
        """Reset camera zoom to 1.0.

        Args:
            duration: Time in seconds for the zoom reset transition.
        """
        ...

    def set_target(self, *, target: Any | tuple[float, float] | None) -> None:
        """Set camera tracking focus target.

        Args:
            target: Focus target entity or (x, y) coordinate tuple or None.
        """
        ...


class CutsceneRunner:
    """State machine and interpreter executing a sequence of cutscene steps."""

    def __init__(
        self,
        *,
        entity_resolver: EntityResolver,
        camera_resolver: CameraResolver | None = None,
        dialog_trigger_fn: Callable[..., None] | None = None,
        is_dialog_active_fn: Callable[[], bool] | None = None,
    ) -> None:
        """Initialize CutsceneRunner.

        Args:
            entity_resolver: EntityResolver protocol instance.
            camera_resolver: Optional CameraResolver protocol instance.
            dialog_trigger_fn: Callback to launch a dialogue (or evaluate Ink knot).
            is_dialog_active_fn: Callback to check if dialogue UI is currently open.
        """
        self.entity_resolver: EntityResolver = entity_resolver
        self.camera_resolver: CameraResolver | None = camera_resolver
        self.dialog_trigger_fn: Callable[..., None] | None = dialog_trigger_fn
        self.is_dialog_active_fn: Callable[[], bool] | None = is_dialog_active_fn

        self.current_cutscene_id: str | None = None
        self.steps: list[CutsceneStepModel] = []
        self.current_step_index: int = -1
        self.waiting_for_arrival_entity_id: str | None = None
        self.waiting_for_dialog: bool = False

    def is_active(self) -> bool:
        """Check if a cutscene is currently playing.

        Returns:
            True if a cutscene sequence is active, False otherwise.
        """
        return self.current_cutscene_id is not None and 0 <= self.current_step_index < len(self.steps)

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
        self.waiting_for_arrival_entity_id = None
        self.waiting_for_dialog = False

        self._execute_current_step()

    def stop_cutscene(self) -> None:
        """Stop/reset the current cutscene playback."""
        logger.info("Cutscene finished or stopped: %s", self.current_cutscene_id)
        self.current_cutscene_id = None
        self.steps = []
        self.current_step_index = -1
        self.waiting_for_arrival_entity_id = None
        self.waiting_for_dialog = False

    def _handle_pause(self, *, step: CutsceneStepPauseEntity) -> None:
        entity = self.entity_resolver.get_entity(entity_id=step.entity_id)
        if entity and hasattr(entity, "paused"):
            entity.paused = True
        self._advance_step()

    def _handle_resume(self, *, step: CutsceneStepResumeEntity) -> None:
        entity = self.entity_resolver.get_entity(entity_id=step.entity_id)
        if entity and hasattr(entity, "paused"):
            entity.paused = False
        self._advance_step()

    def _handle_face(self, *, step: CutsceneStepFaceEntity) -> None:
        entity = self.entity_resolver.get_entity(entity_id=step.entity_id)
        if entity and hasattr(entity, "current_direction"):
            entity.current_direction = step.direction
        elif entity and hasattr(entity, "direction"):
            entity.direction = step.direction
        self._advance_step()

    def _resolve_walk_target(self, *, step: CutsceneStepWalkTo) -> Point | None:
        if step.target == "absolute":
            return step.position
        if step.target == "relative_entity" and step.target_entity_id:
            rel_entity = self.entity_resolver.get_entity(entity_id=step.target_entity_id)
            if rel_entity:
                offset_x = step.offset.x if step.offset else 0
                offset_y = step.offset.y if step.offset else 0
                return Point(x=int(rel_entity.x + offset_x), y=int(rel_entity.y + offset_y))
        return None

    def _handle_walk_to(self, *, step: CutsceneStepWalkTo) -> None:
        entity = self.entity_resolver.get_entity(entity_id=step.entity_id)
        if not entity:
            logger.warning("Cutscene walk_to step target entity '%s' not found.", step.entity_id)
            self._advance_step()
            return

        target_pos = self._resolve_walk_target(step=step)
        if target_pos and hasattr(entity, "set_destination"):
            walkbox = self.entity_resolver.get_walkbox()

            def on_arrival() -> None:
                self.waiting_for_arrival_entity_id = None
                self._advance_step()

            self.waiting_for_arrival_entity_id = step.entity_id
            entity.set_destination(target=target_pos, walkbox=walkbox, on_arrival=on_arrival)
        else:
            self._advance_step()

    def _handle_dialog(self, *, step: CutsceneStepStartDialog) -> None:
        if self.dialog_trigger_fn:
            self.waiting_for_dialog = True
            self.dialog_trigger_fn(dialog_payload=step.dialog, speaker_name=step.speaker)
        else:
            self._advance_step()

    def _handle_zoom(self, *, step: CutsceneStepCameraZoom) -> None:
        if self.camera_resolver:
            if step.target_entity_id:
                target_ent = self.entity_resolver.get_entity(entity_id=step.target_entity_id)
                if target_ent:
                    self.camera_resolver.set_target(target=target_ent)
            self.camera_resolver.zoom_to(target_zoom=step.zoom, duration=step.duration)
        self._advance_step()

    def _handle_reset_zoom(self, *, step: CutsceneStepCameraReset) -> None:
        if self.camera_resolver:
            self.camera_resolver.reset_zoom(duration=step.duration)
        self._advance_step()

    def _execute_current_step(self) -> None:
        """Execute the logic for the current step at self.current_step_index."""
        if not self.is_active():
            return

        step = self.steps[self.current_step_index]
        logger.info("Executing cutscene step %d/%d: %s", self.current_step_index + 1, len(self.steps), step.action)

        match step:
            case CutsceneStepPauseEntity():
                self._handle_pause(step=step)
            case CutsceneStepResumeEntity():
                self._handle_resume(step=step)
            case CutsceneStepFaceEntity():
                self._handle_face(step=step)
            case CutsceneStepWalkTo():
                self._handle_walk_to(step=step)
            case CutsceneStepStartDialog():
                self._handle_dialog(step=step)
            case CutsceneStepCameraZoom():
                self._handle_zoom(step=step)
            case CutsceneStepCameraReset():
                self._handle_reset_zoom(step=step)
            case _:
                self._advance_step()

    def _advance_step(self) -> None:
        """Move pointer to next step and trigger it."""
        self.current_step_index += 1
        if self.current_step_index < len(self.steps):
            self._execute_current_step()
        else:
            self.stop_cutscene()

    def update(self, *, delta_time: float) -> None:
        """Tick cutscene runner wait conditions.

        Args:
            delta_time: Elapsed frame time in seconds.
        """
        if not self.is_active():
            return

        # Check dialogue close condition
        if self.waiting_for_dialog:
            dialog_active = self.is_dialog_active_fn() if self.is_dialog_active_fn else False
            if not dialog_active:
                logger.debug("Dialogue closed, advancing cutscene.")
                self.waiting_for_dialog = False
                self._advance_step()
