"""Unit tests for narrative cutscene step models and polymorphic validation."""

from pydantic import TypeAdapter

from pacframework.core.narrative.cutscenes.models import (
    CutsceneStepCameraReset,
    CutsceneStepCameraZoom,
    CutsceneStepFaceEntity,
    CutsceneStepModel,
    CutsceneStepParallel,
    CutsceneStepPauseEntity,
    CutsceneStepResumeEntity,
    CutsceneStepReturnToOrigin,
    CutsceneStepSequential,
    CutsceneStepStartDialog,
    CutsceneStepWalkTo,
)
from pacframework.core.navigation.pixel_geometry import PixelPoint


def test_cutscene_step_atomic_models() -> None:
    """Verifies atomic cutscene step instantiation."""
    pause_step = CutsceneStepPauseEntity(action="pause_entity", entity_id="guard")
    assert pause_step.entity_id == "guard"

    resume_step = CutsceneStepResumeEntity(action="resume_entity", entity_id="guard")
    assert resume_step.entity_id == "guard"

    face_step = CutsceneStepFaceEntity(action="face_entity", entity_id="player", direction="right")
    assert face_step.direction == "right"

    walk_step = CutsceneStepWalkTo(action="walk_to", entity_id="player", position=PixelPoint(x=100, y=50))
    assert walk_step.position == PixelPoint(x=100, y=50)

    return_step = CutsceneStepReturnToOrigin(action="return_to_origin", entity_id="player")
    assert return_step.entity_id == "player"

    dialog_step = CutsceneStepStartDialog(action="start_dialog", dialog="ink:start", speaker="Narrator")
    assert dialog_step.dialog == "ink:start"

    zoom_step = CutsceneStepCameraZoom(action="camera_zoom", zoom=2.0, duration=0.5, wait=True)
    assert zoom_step.zoom == 2.0
    assert zoom_step.should_wait is True

    reset_step = CutsceneStepCameraReset(action="camera_reset", duration=1.0, wait=False)
    assert reset_step.duration == 1.0
    assert reset_step.should_wait is False


def test_cutscene_step_polymorphic_parsing() -> None:
    """Verifies discriminated union parsing of CutsceneStepModel."""
    adapter = TypeAdapter(CutsceneStepModel)

    step = adapter.validate_python({"action": "camera_zoom", "zoom": 1.8, "duration": 0.5})
    assert isinstance(step, CutsceneStepCameraZoom)
    assert step.zoom == 1.8


def test_cutscene_composite_steps() -> None:
    """Verifies parallel and sequential step composition."""
    seq = CutsceneStepSequential(
        action="sequential",
        steps=[
            CutsceneStepPauseEntity(action="pause_entity", entity_id="npc"),
            CutsceneStepStartDialog(action="start_dialog", dialog="Hello!"),
        ],
    )
    assert len(seq.steps) == 2

    par = CutsceneStepParallel(
        action="parallel",
        steps=[seq, CutsceneStepCameraReset(action="camera_reset")],
    )
    assert len(par.steps) == 2
