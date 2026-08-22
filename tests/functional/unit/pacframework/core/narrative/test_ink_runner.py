from pathlib import Path

import pytest

from pacframework.core.narrative.ink_runner import InkRunner, parse_ink_events
from pacframework.exceptions import InkEvaluationError

PROJECT_ROOT = Path(__file__).resolve().parents[6]
STORY_FILE = PROJECT_ROOT / "assets" / "story" / "main_story.json"


class TestInkRunner:
    """Tests for InkRunner and Ink event parsing."""

    def test_parse_events(self):
        output = "Du findest einen Schlüssel!\n// EVENT: ADD_ITEM(key)\n"
        events = parse_ink_events(output)
        assert len(events) == 1
        assert events[0] == ("ADD_ITEM", "key")

    def test_parse_multiple_events(self):
        output = "// EVENT: ADD_ITEM(key)\nText\n// EVENT: CHANGE_SCENE(room_inside)\n"
        events = parse_ink_events(output)
        assert len(events) == 2
        assert events[1] == ("CHANGE_SCENE", "room_inside")

    def test_parse_no_events(self):
        output = "Hier ist nichts Interessantes."
        events = parse_ink_events(output)
        assert len(events) == 0

    def test_load_story(self):
        runner = InkRunner(STORY_FILE)
        assert runner.story is not None

    def test_load_story_not_found(self):
        with pytest.raises(InkEvaluationError):
            InkRunner(PROJECT_ROOT / "assets" / "story" / "non_existent.json")

    def test_evaluate_knot(self):
        runner = InkRunner(STORY_FILE)
        text, _events = runner.evaluate_knot("npc_talk")
        assert "Alter Mann" in text
        assert runner.get_variable("knows_key_location") is True

    def test_get_and_set_variable(self):
        runner = InkRunner(STORY_FILE)
        assert runner.get_variable("has_key") is False
        runner.set_variable("has_key", True)
        assert runner.get_variable("has_key") is True

    def test_evaluate_knot_with_event(self):
        runner = InkRunner(STORY_FILE)
        runner.set_variable("knows_key_location", True)
        _text, events = runner.evaluate_knot("search_alley")
        assert len(events) == 1
        assert events[0] == ("ADD_ITEM", "key")
        assert runner.get_variable("has_key") is True
