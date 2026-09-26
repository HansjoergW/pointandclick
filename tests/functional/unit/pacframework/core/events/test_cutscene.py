"""Unit tests for cutscene events."""

from unittest.mock import MagicMock

from pacframework.core.events import cutscene
from pacframework.core.events.cutscene import CutsceneStartRequestedEvent


def test_cutscene_events_instantiation() -> None:
    mock_step = MagicMock()
    req = CutsceneStartRequestedEvent(cutscene_id="intro", steps=[mock_step])
    assert req.cutscene_id == "intro"
    assert req.steps == [mock_step]
    assert cutscene is not None
