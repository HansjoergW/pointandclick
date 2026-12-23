"""Sequencer tree projection, step factories, and inline validation for pacdesigner cutscenes."""

from dataclasses import dataclass, field
from typing import Literal

from pacdesigner.state.cutscene_mutator import StepPath
from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepCameraReset,
    CutsceneStepCameraZoom,
    CutsceneStepFaceEntity,
    CutsceneStepModel,
    CutsceneStepParallel,
    CutsceneStepPauseEntity,
    CutsceneStepPlayAnimation,
    CutsceneStepResumeEntity,
    CutsceneStepReturnToOrigin,
    CutsceneStepSequential,
    CutsceneStepStartDialog,
    CutsceneStepWait,
    CutsceneStepWalkTo,
)
from pacframework.core.navigation.pixel_geometry import PixelPoint
from pacframework.core.scene.models import SceneModel

STEP_CATEGORIES: dict[str, list[tuple[str, str]]] = {
    "Entity Choreography": [
        ("walk_to", "Walk To"),
        ("face_entity", "Face Entity"),
        ("play_animation", "Play Animation"),
        ("return_to_origin", "Return To Origin"),
        ("pause_entity", "Pause Entity"),
        ("resume_entity", "Resume Entity"),
    ],
    "Camera": [
        ("camera_zoom", "Camera Zoom"),
        ("camera_reset", "Camera Reset"),
    ],
    "Narrative": [
        ("start_dialog", "Start Dialog"),
    ],
    "Timing": [
        ("wait", "Wait"),
    ],
    "Composite": [
        ("parallel", "Parallel Block"),
        ("sequential", "Sequential Block"),
    ],
}


@dataclass(frozen=True)
class StepValidationIssue:
    """Inline validation diagnostic attached to a specific cutscene step path."""

    path: StepPath
    severity: Literal["warning", "error"]
    message: str


@dataclass
class SequencerNode:
    """Projected tree item representing a cutscene step in the sequencer outline."""

    path: StepPath
    action: str
    label: str
    is_composite: bool
    issues: list[StepValidationIssue] = field(default_factory=list)
    children: list["SequencerNode"] = field(default_factory=list)


def create_default_step(*, action: str) -> CutsceneStepModel:
    """Create a valid default CutsceneStepModel instance for the requested action key.

    Args:
        action: Canonical cutscene step action identifier.

    Returns:
        Newly instantiated CutsceneStepModel with sensible defaults.
    """
    defaults: dict[str, CutsceneStepModel] = {
        "walk_to": CutsceneStepWalkTo(action="walk_to", entity_id="player", position=PixelPoint(x=100, y=100)),
        "face_entity": CutsceneStepFaceEntity(action="face_entity", entity_id="player", direction="down"),
        "play_animation": CutsceneStepPlayAnimation(
            action="play_animation", entity_id="player", animation="idle", loop=False, wait=True
        ),
        "return_to_origin": CutsceneStepReturnToOrigin(action="return_to_origin", entity_id="player"),
        "pause_entity": CutsceneStepPauseEntity(action="pause_entity", entity_id="player"),
        "resume_entity": CutsceneStepResumeEntity(action="resume_entity", entity_id="player"),
        "camera_zoom": CutsceneStepCameraZoom(action="camera_zoom", zoom=1.5, duration=0.8, wait=False),
        "camera_reset": CutsceneStepCameraReset(action="camera_reset", duration=0.8, wait=False),
        "start_dialog": CutsceneStepStartDialog(action="start_dialog", dialog="Hello!"),
        "wait": CutsceneStepWait(action="wait", duration=1.0),
        "parallel": CutsceneStepParallel(action="parallel", steps=[]),
        "sequential": CutsceneStepSequential(action="sequential", steps=[]),
    }
    if action not in defaults:
        raise ValueError(f"Unsupported cutscene step action: '{action}'")
    return defaults[action].model_copy(deep=True)


def _point_in_polygon(*, x: int, y: int, vertices: list[PixelPoint]) -> bool:
    """Evaluate ray-casting containment of an integer point inside a polygon."""
    n = len(vertices)
    if n < 3:
        return True
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = vertices[i].x, vertices[i].y
        xj, yj = vertices[j].x, vertices[j].y
        intersects = ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi)
        if intersects:
            inside = not inside
        j = i
    return inside


def _collect_valid_entity_ids(*, scene: SceneModel) -> set[str]:
    """Collect canonical valid entity identifiers in a scene (player + named drawings)."""
    ids: set[str] = {"player"}
    for drawing in scene.scenery.drawings or []:
        if drawing.id:
            ids.add(drawing.id)
    return ids


def validate_cutscene_steps(
    *,
    scene: SceneModel,
    steps: list[CutsceneStepModel],
) -> dict[StepPath, list[StepValidationIssue]]:
    """Validate all steps in a cutscene tree against scene entities and Walkbox bounds.

    Args:
        scene: Active SceneModel providing entities and Walkbox geometry.
        steps: Root list of cutscene steps to inspect.

    Returns:
        Mapping from StepPath to list of validation issues for steps with warnings/errors.
    """
    valid_entities = _collect_valid_entity_ids(scene=scene)
    walkbox_polygons = [list(wb.polygon.vertices) for wb in scene.player.walkboxes if len(wb.polygon.vertices) >= 3]
    issues_by_path: dict[StepPath, list[StepValidationIssue]] = {}

    def _visit(*, step_list: list[CutsceneStepModel], prefix: StepPath) -> None:
        for idx, step in enumerate(step_list):
            path = (*prefix, idx)
            step_issues = _validate_single_step(
                step=step,
                path=path,
                valid_entities=valid_entities,
                walkbox_polygons=walkbox_polygons,
            )
            if step_issues:
                issues_by_path[path] = step_issues
            if isinstance(step, (CutsceneStepParallel, CutsceneStepSequential)):
                _visit(step_list=step.steps, prefix=path)

    _visit(step_list=steps, prefix=())
    return issues_by_path


def _validate_single_step(
    *,
    step: CutsceneStepModel,
    path: StepPath,
    valid_entities: set[str],
    walkbox_polygons: list[list[PixelPoint]],
) -> list[StepValidationIssue]:
    """Validate an individual cutscene step for broken references or spatial issues."""
    issues: list[StepValidationIssue] = []
    if (
        isinstance(
            step,
            (
                CutsceneStepWalkTo,
                CutsceneStepFaceEntity,
                CutsceneStepPlayAnimation,
                CutsceneStepReturnToOrigin,
                CutsceneStepPauseEntity,
                CutsceneStepResumeEntity,
            ),
        )
        and step.entity_id not in valid_entities
    ):
        issues.append(StepValidationIssue(path=path, severity="error", message=f"Entity '{step.entity_id}' not found."))

    if isinstance(step, CutsceneStepWalkTo):
        if step.target == "relative_entity" and step.target_entity_id and step.target_entity_id not in valid_entities:
            issues.append(
                StepValidationIssue(
                    path=path,
                    severity="error",
                    message=f"Target entity '{step.target_entity_id}' not found.",
                )
            )
        if (
            step.target == "absolute"
            and step.position is not None
            and walkbox_polygons
            and not any(
                _point_in_polygon(x=step.position.x, y=step.position.y, vertices=verts) for verts in walkbox_polygons
            )
        ):
            issues.append(
                StepValidationIssue(
                    path=path,
                    severity="warning",
                    message=f"walk_to target ({step.position.x}, {step.position.y}) is outside Walkbox.",
                )
            )

    if (
        isinstance(step, CutsceneStepCameraZoom)
        and step.target_entity_id
        and step.target_entity_id not in valid_entities
    ):
        issues.append(
            StepValidationIssue(
                path=path,
                severity="error",
                message=f"Camera target entity '{step.target_entity_id}' not found.",
            )
        )

    if isinstance(step, CutsceneStepPlayAnimation) and step.loop and step.should_wait:
        issues.append(
            StepValidationIssue(
                path=path,
                severity="error",
                message="play_animation cannot set both loop=True and wait=True.",
            )
        )
    return issues


class CutsceneSequencerModel:
    """Projects a cutscene step tree and validation diagnostics into SequencerNodes."""

    @staticmethod
    def format_step_label(*, step: CutsceneStepModel) -> str:
        """Build a concise human-readable label summarizing a cutscene step.

        Args:
            step: Cutscene step model to describe.

        Returns:
            Summary label string for tree display.
        """
        if isinstance(step, CutsceneStepWalkTo):
            if step.target == "relative_entity":
                return f"walk_to: {step.entity_id} -> {step.target_entity_id}"
            pos = step.position or PixelPoint(x=0, y=0)
            return f"walk_to: {step.entity_id} -> ({pos.x}, {pos.y})"
        if isinstance(step, CutsceneStepFaceEntity):
            return f"face_entity: {step.entity_id} ({step.direction})"
        if isinstance(step, CutsceneStepPlayAnimation):
            return f"play_animation: {step.entity_id} [{step.animation}]"
        if isinstance(step, CutsceneStepWait):
            return f"wait: {step.duration:.2f}s"
        if isinstance(step, CutsceneStepStartDialog):
            return f"start_dialog: {step.dialog}"
        if isinstance(step, CutsceneStepCameraZoom):
            return f"camera_zoom: {step.zoom:.2f}x ({step.duration:.2f}s)"
        if isinstance(step, CutsceneStepCameraReset):
            return f"camera_reset ({step.duration:.2f}s)"
        if isinstance(step, (CutsceneStepParallel, CutsceneStepSequential)):
            return f"{step.action} ({len(step.steps)} steps)"
        return f"{step.action}: {step.entity_id}"

    @classmethod
    def build_nodes(
        cls,
        *,
        scene: SceneModel,
        steps: list[CutsceneStepModel],
    ) -> list[SequencerNode]:
        """Project cutscene steps into nested SequencerNode items with validation badges.

        Args:
            scene: Active SceneModel for entity/walkbox validation.
            steps: Root list of cutscene steps.

        Returns:
            List of root SequencerNode instances.
        """
        issues_map = validate_cutscene_steps(scene=scene, steps=steps)

        def _convert(*, step_list: list[CutsceneStepModel], prefix: StepPath) -> list[SequencerNode]:
            nodes: list[SequencerNode] = []
            for idx, step in enumerate(step_list):
                path = (*prefix, idx)
                is_comp = isinstance(step, (CutsceneStepParallel, CutsceneStepSequential))
                children = (
                    _convert(step_list=step.steps, prefix=path)
                    if isinstance(step, (CutsceneStepParallel, CutsceneStepSequential))
                    else []
                )
                nodes.append(
                    SequencerNode(
                        path=path,
                        action=step.action,
                        label=cls.format_step_label(step=step),
                        is_composite=is_comp,
                        issues=issues_map.get(path, []),
                        children=children,
                    )
                )
            return nodes

        return _convert(step_list=steps, prefix=())
