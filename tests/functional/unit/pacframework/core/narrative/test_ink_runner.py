import pytest
from tests.support.paths import SUPPORT_RESOURCES_DIR

from pacframework.core.narrative.ink_runner import InkRunner, parse_ink_events
from pacframework.exceptions import InkEvaluationError

STORY_FILE = SUPPORT_RESOURCES_DIR / "story" / "main_story.json"


class TestInkRunner:
    """Tests for InkRunner and Ink event parsing."""

    def test_parse_events(self):
        output = "Du findest einen Schlüssel!\n// EVENT: ADD_ITEM(key)\n"
        events = parse_ink_events(ink_output=output)
        assert len(events) == 1
        assert events[0] == ("ADD_ITEM", "key")

    def test_parse_multiple_events(self):
        output = "// EVENT: ADD_ITEM(key)\nText\n// EVENT: CHANGE_SCENE(room_inside)\n"
        events = parse_ink_events(ink_output=output)
        assert len(events) == 2
        assert events[1] == ("CHANGE_SCENE", "room_inside")

    def test_parse_no_events(self):
        output = "Hier ist nichts Interessantes."
        events = parse_ink_events(ink_output=output)
        assert len(events) == 0

    @pytest.mark.feature("F-FW-NARRATIVE-CUTSCENES-001", hash="9c4dc")
    @pytest.mark.constraint("F-FW-NARRATIVE-CUTSCENES-001-C-001", hash="7acda")
    @pytest.mark.constraint("F-FW-NARRATIVE-CUTSCENES-001-C-004", hash="0e25a")
    def test_load_story(self):
        runner = InkRunner(json_file_path=STORY_FILE)
        assert runner.story is not None

    def test_load_story_not_found(self):
        with pytest.raises(InkEvaluationError):
            InkRunner(json_file_path=SUPPORT_RESOURCES_DIR / "story" / "non_existent.json")

    @pytest.mark.constraint("F-FW-NARRATIVE-CUTSCENES-001-C-002", hash="8b63f")
    def test_evaluate_knot(self):
        runner = InkRunner(json_file_path=STORY_FILE)
        text, _events = runner.evaluate_knot(knot_name="npc_talk")
        assert "Alter Mann" in text
        assert runner.get_variable(var_name="knows_key_location") is True

    @pytest.mark.feature("F-FW-NARRATIVE-CUTSCENES-002", hash="f05c6")
    @pytest.mark.constraint("F-FW-NARRATIVE-CUTSCENES-002-C-001", hash="bad92")
    def test_get_and_set_variable(self):
        runner = InkRunner(json_file_path=STORY_FILE)
        assert runner.get_variable(var_name="has_key") is False
        runner.set_variable(var_name="has_key", value=True)
        assert runner.get_variable(var_name="has_key") is True

    def test_evaluate_knot_with_event(self):
        runner = InkRunner(json_file_path=STORY_FILE)
        runner.set_variable(var_name="knows_key_location", value=True)
        _text, events = runner.evaluate_knot(knot_name="search_alley")
        assert len(events) == 1
        assert events[0] == ("ADD_ITEM", "key")
        assert runner.get_variable(var_name="has_key") is True

    def test_load_story_string(self):
        runner = InkRunner()
        assert runner.story is None
        # Load from valid JSON string read from STORY_FILE
        json_content = STORY_FILE.read_text(encoding="utf-8")
        runner.load_story_string(json_string=json_content)
        assert runner.story is not None

    def test_load_story_string_invalid(self):
        runner = InkRunner()
        with pytest.raises(InkEvaluationError, match="Failed to load story from string"):
            runner.load_story_string(json_string="not-a-valid-ink-json")

    @pytest.mark.constraint("F-FW-NARRATIVE-CUTSCENES-001-C-003", hash="7bb83")
    def test_uninitialized_runner_raises(self):
        empty_runner = InkRunner()
        with pytest.raises(InkEvaluationError, match="No story loaded"):
            empty_runner.evaluate_knot(knot_name="some_knot")

        with pytest.raises(InkEvaluationError, match="No story loaded"):
            empty_runner.get_variable(var_name="has_key")

        with pytest.raises(InkEvaluationError, match="No story loaded"):
            empty_runner.set_variable(var_name="has_key", value=True)

    def test_evaluate_invalid_knot(self):
        runner = InkRunner(json_file_path=STORY_FILE)
        with pytest.raises(InkEvaluationError):
            runner.evaluate_knot(knot_name="invalid_non_existent_knot_xyz")

    def test_invalid_variable_access(self):
        runner = InkRunner(json_file_path=STORY_FILE)
        with pytest.raises(InkEvaluationError, match="Failed to get variable"):
            runner.get_variable(var_name="non_existent_variable_xyz")

    @pytest.mark.constraint("F-FW-NARRATIVE-CUTSCENES-002-C-002", hash="6e20b")
    def test_export_and_import_state(self):
        runner = InkRunner(json_file_path=STORY_FILE)
        runner.set_variable(var_name="has_key", value=True)
        saved_state = runner.export_state()
        assert isinstance(saved_state, str)
        assert len(saved_state) > 0

        # Create fresh runner and restore state
        restored_runner = InkRunner(json_file_path=STORY_FILE)
        assert restored_runner.get_variable(var_name="has_key") is False
        restored_runner.import_state(state=saved_state)
        assert restored_runner.get_variable(var_name="has_key") is True

    def test_export_import_uninitialized_raises(self):
        empty_runner = InkRunner()
        with pytest.raises(InkEvaluationError, match="No story loaded"):
            empty_runner.export_state()
        with pytest.raises(InkEvaluationError, match="No story loaded"):
            empty_runner.import_state(state="some_state")

    def test_parse_ink_audio_tags(self):
        text = """
        Hello Guybrush!
        # play_sound: sfx/door_creak.ogg
        # play_music: music/danger.ogg
        # stop_music
        # play_jingle: jingles/victory.ogg
        // EVENT: ADD_ITEM(key)
        """
        events = parse_ink_events(ink_output=text)
        event_dict = dict(events)

        assert event_dict.get("PLAY_SOUND") == "sfx/door_creak.ogg"
        assert event_dict.get("PLAY_MUSIC") == "music/danger.ogg"
        assert "STOP_MUSIC" in event_dict
        assert event_dict.get("PLAY_JINGLE") == "jingles/victory.ogg"
        assert event_dict.get("ADD_ITEM") == "key"
