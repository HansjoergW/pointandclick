"""Built-in cutscene step handlers registered with CutsceneStepRegistry."""

import logging
from typing import TYPE_CHECKING

from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepCameraReset,
    CutsceneStepCameraZoom,
    CutsceneStepFaceEntity,
    CutsceneStepParallel,
    CutsceneStepPauseEntity,
    CutsceneStepResumeEntity,
    CutsceneStepReturnToOrigin,
    CutsceneStepSequential,
    CutsceneStepStartDialog,
    CutsceneStepWalkTo,
)
from pacframework.core.navigation.geometry import Point

if TYPE_CHECKING:
    from pacframework.core.registries.cutscene import (
        CutsceneContext,
        CutsceneStepRegistry,
        StepExecutionResultModel,
    )

logger = logging.getLogger(__name__)


def handle_pause_entity(*, step: CutsceneStepPauseEntity, context: "CutsceneContext") -> "StepExecutionResultModel":
    """Pause an entity's movement and updates by pushing a static controller.

    Args:
        step: The pause entity cutscene step model.
        context: Cutscene execution context.

    Returns:
        StepExecutionResultModel indicating immediate completion.
    """
    from pacframework.core.registries.cutscene import StepExecutionResultModel
    from pacframework.core.scene.entities import MovingEntity

    entity = context.entity_resolver.get_entity(entity_id=step.entity_id)
    if isinstance(entity, MovingEntity):
        from pacframework.core.navigation.controllers.base import StaticMovementController

        entity.push_movement_controller(controller=StaticMovementController())
        entity.paused = True
    return StepExecutionResultModel(is_complete=True)


def handle_resume_entity(*, step: CutsceneStepResumeEntity, context: "CutsceneContext") -> "StepExecutionResultModel":
    """Resume an entity's previous movement controller from stack.

    Args:
        step: The resume entity cutscene step model.
        context: Cutscene execution context.

    Returns:
        StepExecutionResultModel indicating immediate completion.
    """
    from pacframework.core.registries.cutscene import StepExecutionResultModel
    from pacframework.core.scene.entities import MovingEntity

    entity = context.entity_resolver.get_entity(entity_id=step.entity_id)
    if isinstance(entity, MovingEntity):
        if entity._controller_stack:
            entity.pop_movement_controller()
        entity.paused = False

        # If the entity had a destination or patrol interrupted, resume movement
        entity.movement_controller.resume_movement()
    return StepExecutionResultModel(is_complete=True)


def handle_face_entity(*, step: CutsceneStepFaceEntity, context: "CutsceneContext") -> "StepExecutionResultModel":
    """Turn an entity to face a given cardinal direction.

    Args:
        step: The face entity cutscene step model.
        context: Cutscene execution context.

    Returns:
        StepExecutionResultModel indicating immediate completion.
    """
    from pacframework.core.registries.cutscene import StepExecutionResultModel
    from pacframework.core.scene.entities import MovingEntity

    entity = context.entity_resolver.get_entity(entity_id=step.entity_id)
    if isinstance(entity, MovingEntity):
        entity.current_direction = step.direction
    return StepExecutionResultModel(is_complete=True)


def _resolve_walk_target(*, step: CutsceneStepWalkTo, context: "CutsceneContext") -> Point | None:
    """Resolve target destination coordinates for a walk_to step."""
    if step.target == "absolute":
        return step.position
    if step.target == "relative_entity" and step.target_entity_id:
        rel_entity = context.entity_resolver.get_entity(entity_id=step.target_entity_id)
        if rel_entity:
            offset_x = step.offset.x if step.offset else 0
            offset_y = step.offset.y if step.offset else 0
            return Point(x=int(rel_entity.x + offset_x), y=int(rel_entity.y + offset_y))
    return None


def handle_walk_to(*, step: CutsceneStepWalkTo, context: "CutsceneContext") -> "StepExecutionResultModel":
    """Order an entity to navigate to a coordinate or relative entity position.

    Args:
        step: The walk_to cutscene step model.
        context: Cutscene execution context.

    Returns:
        StepExecutionResultModel tracking entity arrival at target coordinates.
    """
    from pacframework.core.registries.cutscene import StepExecutionResultModel
    from pacframework.core.scene.entities import MovingEntity

    entity = context.entity_resolver.get_entity(entity_id=step.entity_id)
    if not entity:
        logger.warning("Cutscene walk_to step target entity '%s' not found.", step.entity_id)
        return StepExecutionResultModel(is_complete=True)

    # Store pre-cutscene origin position if requested or not yet recorded
    if step.is_origin_stored or step.entity_id not in context.entity_origins:
        context.entity_origins[step.entity_id] = Point(x=int(entity.x), y=int(entity.y))

    target_pos = _resolve_walk_target(step=step, context=context)
    if not target_pos:
        logger.warning("Could not resolve walk_to target for entity '%s'.", step.entity_id)
        return StepExecutionResultModel(is_complete=True)

    walkbox = context.entity_resolver.get_walkbox()
    arrived = False

    def on_arrival() -> None:
        nonlocal arrived
        arrived = True
        context.notify_step_finished()

    if isinstance(entity, MovingEntity):
        from pacframework.core.navigation.controllers.base import NavigableMovementController
        from pacframework.core.navigation.controllers.destination import DestinationMovementController

        if not isinstance(entity.movement_controller, NavigableMovementController):
            entity.push_movement_controller(controller=DestinationMovementController())

        entity.set_destination(target=target_pos, walkbox=walkbox, on_arrival=on_arrival)
        return StepExecutionResultModel(is_complete=False, wait_condition=lambda: arrived)

    return StepExecutionResultModel(is_complete=True)


def handle_return_to_origin(
    *, step: CutsceneStepReturnToOrigin, context: "CutsceneContext"
) -> "StepExecutionResultModel":
    """Move an entity back to its recorded pre-cutscene origin coordinate.

    Args:
        step: The return to origin cutscene step model.
        context: Cutscene execution context.

    Returns:
        StepExecutionResultModel tracking entity arrival at origin coordinates.
    """
    from pacframework.core.registries.cutscene import StepExecutionResultModel
    from pacframework.core.scene.entities import MovingEntity

    entity = context.entity_resolver.get_entity(entity_id=step.entity_id)
    if not entity:
        logger.warning("Cutscene return_to_origin entity '%s' not found.", step.entity_id)
        return StepExecutionResultModel(is_complete=True)

    origin = context.entity_origins.get(step.entity_id)
    if not origin:
        logger.warning("No origin recorded for entity '%s' in cutscene context.", step.entity_id)
        return StepExecutionResultModel(is_complete=True)

    walkbox = context.entity_resolver.get_walkbox()
    arrived = False

    def on_arrival() -> None:
        nonlocal arrived
        arrived = True
        # If entity has stacked controllers, pop back to restored controller
        if isinstance(entity, MovingEntity) and entity._controller_stack:
            entity.pop_movement_controller()
        context.notify_step_finished()

    if isinstance(entity, MovingEntity):
        from pacframework.core.navigation.controllers.base import NavigableMovementController
        from pacframework.core.navigation.controllers.destination import DestinationMovementController

        if not isinstance(entity.movement_controller, NavigableMovementController):
            entity.push_movement_controller(controller=DestinationMovementController())

        entity.set_destination(target=origin, walkbox=walkbox, on_arrival=on_arrival)
        return StepExecutionResultModel(is_complete=False, wait_condition=lambda: arrived)

    return StepExecutionResultModel(is_complete=True)


def handle_start_dialog(*, step: CutsceneStepStartDialog, context: "CutsceneContext") -> "StepExecutionResultModel":
    """Trigger dialogue line or Ink narrative knot.

    Args:
        step: The start dialogue cutscene step model.
        context: Cutscene execution context.

    Returns:
        StepExecutionResultModel waiting for dialogue presentation to close.
    """
    from pacframework.core.registries.cutscene import StepExecutionResultModel

    context.trigger_dialog(dialog_payload=step.dialog, speaker_name=step.speaker)

    # Wait until dialogue UI finishes presenting
    return StepExecutionResultModel(is_complete=False, wait_condition=lambda: not context.is_dialog_active())


def handle_camera_zoom(*, step: CutsceneStepCameraZoom, context: "CutsceneContext") -> "StepExecutionResultModel":
    """Trigger camera zoom towards target magnification and focus entity.

    Args:
        step: The camera zoom cutscene step model.
        context: Cutscene execution context.

    Returns:
        StepExecutionResultModel indicating zoom trigger completion.
    """
    from pacframework.core.registries.cutscene import StepExecutionResultModel

    camera = context.camera_resolver
    if camera:
        if step.target_entity_id:
            target_ent = context.entity_resolver.get_entity(entity_id=step.target_entity_id)
            if target_ent:
                camera.set_target(target=target_ent)
        camera.zoom_to(target_zoom=step.zoom, duration=step.duration)

    return StepExecutionResultModel(is_complete=True)


def handle_camera_reset(*, step: CutsceneStepCameraReset, context: "CutsceneContext") -> "StepExecutionResultModel":
    """Reset camera zoom back to 1.0 and restore tracking to player if available.

    Args:
        step: The camera reset cutscene step model.
        context: Cutscene execution context.

    Returns:
        StepExecutionResultModel indicating zoom reset completion.
    """
    from pacframework.core.registries.cutscene import StepExecutionResultModel

    camera = context.camera_resolver
    if camera:
        player_ent = context.entity_resolver.get_entity(entity_id="player")
        if player_ent is not None:
            camera.set_target(target=player_ent)
        camera.reset_zoom(duration=step.duration)
    return StepExecutionResultModel(is_complete=True)


def handle_parallel(*, step: CutsceneStepParallel, context: "CutsceneContext") -> "StepExecutionResultModel":
    """Execute all child steps simultaneously and wait until all report completion.

    Args:
        step: The parallel cutscene step model containing child steps.
        context: Cutscene execution context.

    Returns:
        StepExecutionResultModel waiting until all parallel branches complete.
    """
    from pacframework.core.registries.cutscene import StepExecutionResultModel, cutscene_step_registry

    if not step.steps:
        return StepExecutionResultModel(is_complete=True)

    sub_results = [cutscene_step_registry.execute_step(step=child_step, context=context) for child_step in step.steps]

    def all_children_finished() -> bool:
        return all(res.check_finished() for res in sub_results)

    if all(res.check_finished() for res in sub_results):
        return StepExecutionResultModel(is_complete=True)

    return StepExecutionResultModel(is_complete=False, wait_condition=all_children_finished)


def handle_sequential(*, step: CutsceneStepSequential, context: "CutsceneContext") -> "StepExecutionResultModel":
    """Execute all child steps sequentially in order.

    Args:
        step: The sequential cutscene step model containing child steps.
        context: Cutscene execution context.

    Returns:
        StepExecutionResultModel waiting until all sequential steps complete.
    """
    from pacframework.core.registries.cutscene import StepExecutionResultModel, cutscene_step_registry

    if not step.steps:
        return StepExecutionResultModel(is_complete=True)

    current_idx = 0
    current_res = cutscene_step_registry.execute_step(step=step.steps[0], context=context)

    def step_sequence_finished() -> bool:
        nonlocal current_idx, current_res
        while current_res.check_finished():
            current_idx += 1
            if current_idx >= len(step.steps):
                return True
            current_res = cutscene_step_registry.execute_step(step=step.steps[current_idx], context=context)
        return False

    if current_res.check_finished() and step_sequence_finished():
        return StepExecutionResultModel(is_complete=True)

    return StepExecutionResultModel(is_complete=False, wait_condition=step_sequence_finished)


def register_default_cutscene_handlers(*, registry: "CutsceneStepRegistry") -> None:
    """Register all built-in cutscene step handlers on the provided registry instance.

    Args:
        registry: The CutsceneStepRegistry to populate with default step handlers.
    """
    registry.register(action="pause_entity", handler=handle_pause_entity)
    registry.register(action="resume_entity", handler=handle_resume_entity)
    registry.register(action="face_entity", handler=handle_face_entity)
    registry.register(action="walk_to", handler=handle_walk_to)
    registry.register(action="return_to_origin", handler=handle_return_to_origin)
    registry.register(action="start_dialog", handler=handle_start_dialog)
    registry.register(action="camera_zoom", handler=handle_camera_zoom)
    registry.register(action="camera_reset", handler=handle_camera_reset)
    registry.register(action="parallel", handler=handle_parallel)
    registry.register(action="sequential", handler=handle_sequential)
