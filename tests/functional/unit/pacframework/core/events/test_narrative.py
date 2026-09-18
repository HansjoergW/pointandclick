"""Unit tests for narrative events."""

from pacframework.core.events import narrative
from pacframework.core.events.narrative import TriggerDialogRequestedEvent


def test_narrative_events_instantiation() -> None:
    evt = TriggerDialogRequestedEvent(dialog_payload="ink:intro_knot", speaker_name="guard")
    assert evt.dialog_payload == "ink:intro_knot"
    assert evt.speaker_name == "guard"
    assert narrative is not None
