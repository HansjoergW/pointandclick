"""Cutscene event definitions."""

from dataclasses import dataclass

from pacframework.core.narrative.cutscenes.models import CutsceneStepModel


@dataclass(frozen=True, kw_only=True)
class CutsceneStartRequestedEvent:
    """Request playing a named cutscene sequence."""

    cutscene_id: str
    steps: list[CutsceneStepModel]
