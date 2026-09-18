"""Narrative and dialogue event definitions."""

from dataclasses import dataclass


@dataclass(frozen=True, kw_only=True)
class TriggerDialogRequestedEvent:
    """Request triggering a dialog message or Ink knot evaluation."""

    dialog_payload: str
    speaker_name: str | None = None
