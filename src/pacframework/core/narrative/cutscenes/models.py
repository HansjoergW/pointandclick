"""Data models for narrative cutscene steps and sequences."""

from typing import Annotated, Literal, Self

from pydantic import BaseModel, Field, model_validator

from pacframework.core.navigation.pixel_geometry import PixelPoint


class CutsceneStepPauseEntity(BaseModel):
    """Cutscene step to pause a moving/patrolling entity."""

    action: Literal["pause_entity"]
    entity_id: str = Field(description="ID of the entity to pause.")


class CutsceneStepResumeEntity(BaseModel):
    """Cutscene step to resume a moving/patrolling entity."""

    action: Literal["resume_entity"]
    entity_id: str = Field(description="ID of the entity to resume.")


class CutsceneStepFaceEntity(BaseModel):
    """Cutscene step to turn an entity towards a direction."""

    action: Literal["face_entity"]
    entity_id: str = Field(description="ID of the entity to turn.")
    direction: Literal["left", "right", "up", "down"] = Field(description="Target direction string.")


class CutsceneStepWalkTo(BaseModel):
    """Cutscene step to order an entity to walk to a coordinate or relative entity offset."""

    action: Literal["walk_to"]
    entity_id: str = Field(default="player", description="ID of the entity to move.")
    target: Literal["absolute", "relative_entity"] = Field(
        default="absolute", description="Whether position is absolute or relative to target_entity_id."
    )
    position: PixelPoint | None = Field(default=None, description="Absolute target position in virtual pixels.")
    target_entity_id: str | None = Field(default=None, description="Target entity ID for relative movement.")
    offset: PixelPoint | None = Field(default=None, description="Relative offset from target entity in virtual pixels.")
    is_origin_stored: bool = Field(
        default=False, alias="store_origin", description="Whether to record current position as pre-cutscene origin."
    )
    model_config = {"populate_by_name": True}


class CutsceneStepReturnToOrigin(BaseModel):
    """Cutscene step to move an entity back to its stored pre-cutscene origin."""

    action: Literal["return_to_origin"]
    entity_id: str = Field(description="ID of the entity to return to origin.")


class CutsceneStepStartDialog(BaseModel):
    """Cutscene step to trigger a dialogue line or Ink knot."""

    action: Literal["start_dialog"]
    dialog: str = Field(description="Dialogue text or 'ink:knot_name'.")
    speaker: str | None = Field(default=None, description="Optional speaker name for the dialogue.")


class CutsceneStepCameraZoom(BaseModel):
    """Cutscene step to smoothly zoom the camera onto an entity or factor."""

    action: Literal["camera_zoom"]
    zoom: float = Field(default=1.5, gt=0, description="Target camera zoom level.")
    duration: float = Field(default=1.0, ge=0, description="Zoom interpolation duration in seconds.")
    target_entity_id: str | None = Field(default=None, description="Optional entity ID to focus the camera on.")
    should_wait: bool = Field(default=False, alias="wait", description="Whether execution waits until zoom completes.")
    model_config = {"populate_by_name": True}


class CutsceneStepCameraReset(BaseModel):
    """Cutscene step to reset camera zoom back to 1.0."""

    action: Literal["camera_reset"]
    duration: float = Field(default=0.8, ge=0, description="Reset interpolation duration in seconds.")
    should_wait: bool = Field(default=False, alias="wait", description="Whether execution waits until reset completes.")
    model_config = {"populate_by_name": True}


class CutsceneStepPlayAnimation(BaseModel):
    """Cutscene step to play a named animation sequence on an entity."""

    action: Literal["play_animation"]
    entity_id: str = Field(description="ID of the entity to animate.")
    animation: str = Field(description="Named animation sequence key from the entity's Sprite-Sheet Manifest.")
    loop: bool = Field(default=False, description="Whether the animation loops indefinitely.")
    should_wait: bool = Field(
        default=True,
        alias="wait",
        description="Whether cutscene execution waits until the animation completes.",
    )
    model_config = {"populate_by_name": True}

    @model_validator(mode="after")
    def _validate_loop_and_wait(self) -> Self:
        """Reject infinite-wait configurations where loop=True and wait=True."""
        if self.loop and self.should_wait:
            raise ValueError("play_animation cannot set both loop=True and wait=True")
        return self


class CutsceneStepWait(BaseModel):
    """Cutscene step to pause progression for a fixed duration in seconds."""

    action: Literal["wait"]
    duration: float = Field(ge=0.0, description="Duration to wait in seconds (>= 0).")


class CutsceneStepParallel(BaseModel):
    """Cutscene step executing multiple child steps simultaneously."""

    action: Literal["parallel"]
    steps: list["CutsceneStepModel"] = Field(default_factory=list, description="Child steps to run concurrently.")


class CutsceneStepSequential(BaseModel):
    """Cutscene step executing multiple child steps in sequential order."""

    action: Literal["sequential"]
    steps: list["CutsceneStepModel"] = Field(default_factory=list, description="Child steps to run sequentially.")


CutsceneStepModel = Annotated[
    CutsceneStepPauseEntity
    | CutsceneStepResumeEntity
    | CutsceneStepFaceEntity
    | CutsceneStepWalkTo
    | CutsceneStepReturnToOrigin
    | CutsceneStepStartDialog
    | CutsceneStepCameraZoom
    | CutsceneStepCameraReset
    | CutsceneStepPlayAnimation
    | CutsceneStepWait
    | CutsceneStepParallel
    | CutsceneStepSequential,
    Field(discriminator="action"),
]

# Update forward references for recursive composite models
CutsceneStepParallel.model_rebuild()
CutsceneStepSequential.model_rebuild()

__all__ = [
    "CutsceneStepCameraReset",
    "CutsceneStepCameraZoom",
    "CutsceneStepFaceEntity",
    "CutsceneStepModel",
    "CutsceneStepParallel",
    "CutsceneStepPauseEntity",
    "CutsceneStepPlayAnimation",
    "CutsceneStepResumeEntity",
    "CutsceneStepReturnToOrigin",
    "CutsceneStepSequential",
    "CutsceneStepStartDialog",
    "CutsceneStepWait",
    "CutsceneStepWalkTo",
]
