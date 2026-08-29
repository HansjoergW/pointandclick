"""Data models for narrative cutscene steps and sequences."""

from typing import Annotated, Literal

from pydantic import BaseModel, Field

from pacframework.core.navigation.geometry import Point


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
    position: Point | None = Field(default=None, description="Absolute target position.")
    target_entity_id: str | None = Field(default=None, description="Target entity ID for relative movement.")
    offset: Point | None = Field(default=None, description="Relative offset from target entity.")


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


class CutsceneStepCameraReset(BaseModel):
    """Cutscene step to reset camera zoom back to 1.0."""

    action: Literal["camera_reset"]
    duration: float = Field(default=0.8, ge=0, description="Reset interpolation duration in seconds.")


CutsceneStepModel = Annotated[
    CutsceneStepPauseEntity
    | CutsceneStepResumeEntity
    | CutsceneStepFaceEntity
    | CutsceneStepWalkTo
    | CutsceneStepStartDialog
    | CutsceneStepCameraZoom
    | CutsceneStepCameraReset,
    Field(discriminator="action"),
]

__all__ = [
    "CutsceneStepCameraReset",
    "CutsceneStepCameraZoom",
    "CutsceneStepFaceEntity",
    "CutsceneStepModel",
    "CutsceneStepPauseEntity",
    "CutsceneStepResumeEntity",
    "CutsceneStepStartDialog",
    "CutsceneStepWalkTo",
]
