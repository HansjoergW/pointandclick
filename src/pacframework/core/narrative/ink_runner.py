"""Ink Runner — Bridge between the Arcade engine and bink Ink runtime.

Responsibilities:
- Load and initialize Ink story from compiled .json files
- Evaluate Ink knots/stitches (e.g. 'npc_talk', 'search_alley')
- Read/write Ink variables (game state flags)
- Parse event triggers from Ink output (e.g. '// EVENT: ADD_ITEM(key)')
"""

import logging
import re
from pathlib import Path
from typing import Any

from bink.story import Story, story_from_file

from pacframework.exceptions import InkEvaluationError

logger = logging.getLogger(__name__)

# Regex to match event trigger comments or tags in Ink output
EVENT_PATTERN = re.compile(r"(?://|#)?\s*EVENT:\s*(\w+)\(([^)]*)\)")
AUDIO_TAG_PATTERN = re.compile(
    r"^\s*(play_sound|play_music|stop_music|play_jingle|play_ui|play_ambience|stop_ambience)\s*:\s*(.+)$",
    re.IGNORECASE,
)
AUDIO_TAG_NOARG_PATTERN = re.compile(r"^\s*(stop_music|stop_ambience)\s*$", re.IGNORECASE)


def parse_ink_events(*, ink_output: str) -> list[tuple[str, str]]:
    """Parse event trigger comments or tags from Ink story output.

    Ink stories can embed engine events as comments or tags::

        // EVENT: ADD_ITEM(key)
        # EVENT: CHANGE_SCENE(room_inside)
        # play_sound: door_open
        # play_music: suspense.ogg
        # stop_music

    Args:
        ink_output: The raw text or tag output from an Ink evaluation.

    Returns:
        List of (event_name, event_arg) tuples.
    """
    events: list[tuple[str, str]] = EVENT_PATTERN.findall(ink_output)

    # Also parse direct narrative tags like `play_sound: click.ogg` or `stop_music`
    for line in ink_output.splitlines():
        line_clean = line.strip().lstrip("#").strip()
        m = AUDIO_TAG_PATTERN.match(line_clean)
        if m:
            cmd = m.group(1).upper()
            arg = m.group(2).strip()
            events.append((cmd, arg))
        else:
            m_noarg = AUDIO_TAG_NOARG_PATTERN.match(line_clean)
            if m_noarg:
                events.append((m_noarg.group(1).upper(), ""))

    return events


class InkRunner:
    """Manages Ink story execution, variable state, and event parsing."""

    def __init__(self, *, json_file_path: str | Path | None = None) -> None:
        self.story: Story | None = None
        if json_file_path:
            self.load_story(file_path=json_file_path)

    def load_story(self, *, file_path: str | Path) -> None:
        """Load a compiled Ink story JSON file.

        Args:
            file_path: Path to the compiled Ink story JSON file.

        Raises:
            InkEvaluationError: If the file does not exist or fails to load.
        """
        path = Path(file_path)
        if not path.exists():
            raise InkEvaluationError(knot_name=str(file_path), message=f"File not found: '{file_path}'")

        try:
            self.story = story_from_file(str(path))
            logger.info("Loaded Ink story from: %s", path)
        except Exception as e:
            raise InkEvaluationError(knot_name=str(file_path), message=f"Failed to load story: {e}") from e

    def load_story_string(self, *, json_string: str) -> None:
        """Load a compiled Ink story directly from a JSON string.

        Args:
            json_string: The raw JSON string of the compiled story.

        Raises:
            InkEvaluationError: If parsing the string fails.
        """
        try:
            self.story = Story(json_string)
            logger.info("Loaded Ink story from JSON string")
        except Exception as e:
            raise InkEvaluationError(knot_name="JSON_STRING", message=f"Failed to load story from string: {e}") from e

    def evaluate_knot(self, *, knot_name: str) -> tuple[str, list[tuple[str, str]]]:
        """Evaluate an Ink knot or stitch by name.

        Args:
            knot_name: Name of the knot (e.g. 'npc_talk').

        Returns:
            Tuple of (text_output, list_of_parsed_events).

        Raises:
            InkEvaluationError: If no story is loaded or evaluation fails.
        """
        if not self.story:
            raise InkEvaluationError(knot_name=knot_name, message="No story loaded")

        try:
            self.story.choose_path_string(knot_name)
            output_lines: list[str] = []
            events: list[tuple[str, str]] = []
            while self.story.can_continue():
                output_lines.append(self.story.cont())
                tags = self.story.get_current_tags()
                if tags:
                    for tag in tags:
                        events.extend(parse_ink_events(ink_output=tag))

            full_text = "".join(output_lines)
            events.extend(parse_ink_events(ink_output=full_text))
            logger.debug("Evaluated knot '%s': %d chars, %d events", knot_name, len(full_text), len(events))
            return full_text, events
        except Exception as e:
            raise InkEvaluationError(knot_name=knot_name, message=str(e)) from e

    def choose_choice(self, *, index: int) -> tuple[str, list[tuple[str, str]]]:
        """Select a pending Ink choice by index, drain continuation text, and parse events.

        Args:
            index: Zero-based index of the choice to select.

        Returns:
            Tuple of (text_output, list_of_parsed_events).

        Raises:
            InkEvaluationError: If no story is loaded or evaluation fails.
            IndexError: If ``index`` is out of range for the available choices.
        """
        if not self.story:
            raise InkEvaluationError(knot_name="CHOICE", message="No story loaded")

        choices = self.story.get_current_choices()
        if index < 0 or index >= len(choices):
            msg = f"Invalid choice index {index}; available choices: {len(choices)}"
            raise IndexError(msg)

        try:
            self.story.choose_choice_index(index)
            output_lines: list[str] = []
            events: list[tuple[str, str]] = []
            while self.story.can_continue():
                output_lines.append(self.story.cont())
                tags = self.story.get_current_tags()
                if tags:
                    for tag in tags:
                        events.extend(parse_ink_events(ink_output=tag))

            full_text = "".join(output_lines)
            events.extend(parse_ink_events(ink_output=full_text))
            logger.debug("Selected Ink choice %d: %d chars, %d events", index, len(full_text), len(events))
            return full_text, events
        except Exception as e:
            raise InkEvaluationError(knot_name=f"CHOICE[{index}]", message=str(e)) from e

    def get_variable(self, *, var_name: str) -> Any:
        """Get an Ink variable value.

        Args:
            var_name: Name of the variable.

        Returns:
            Variable value.

        Raises:
            InkEvaluationError: If no story is loaded or variable access fails.
        """
        if not self.story:
            raise InkEvaluationError(knot_name=var_name, message="No story loaded")

        try:
            return self.story.get_variable(var_name)
        except Exception as e:
            raise InkEvaluationError(knot_name=var_name, message=f"Failed to get variable: {e}") from e

    def set_variable(self, *, var_name: str, value: Any) -> None:
        """Set an Ink variable value.

        Args:
            var_name: Name of the variable.
            value: New value for the variable.

        Raises:
            InkEvaluationError: If no story is loaded or variable setting fails.
        """
        if not self.story:
            raise InkEvaluationError(knot_name=var_name, message="No story loaded")

        try:
            self.story.set_variable(var_name, value)
            logger.debug("Set Ink variable '%s' = %s", var_name, value)
        except Exception as e:
            raise InkEvaluationError(knot_name=var_name, message=f"Failed to set variable: {e}") from e

    def export_state(self) -> str:
        """Export current Ink runtime state as a serialized string.

        Returns:
            Serialized JSON state string of the Ink runtime.

        Raises:
            InkEvaluationError: If no story is loaded or state export fails.
        """
        if not self.story:
            raise InkEvaluationError(knot_name="STATE_EXPORT", message="No story loaded")

        try:
            state_str = self.story.save_state()
            logger.debug("Exported Ink story state (%d chars)", len(state_str))
            return state_str
        except Exception as e:
            raise InkEvaluationError(knot_name="STATE_EXPORT", message=f"Failed to export state: {e}") from e

    def import_state(self, *, state: str) -> None:
        """Import a previously exported Ink runtime state.

        Args:
            state: Serialized JSON state string of the Ink runtime.

        Raises:
            InkEvaluationError: If no story is loaded or state import fails.
        """
        if not self.story:
            raise InkEvaluationError(knot_name="STATE_IMPORT", message="No story loaded")

        try:
            self.story.load_state(state)
            logger.debug("Imported Ink story state (%d chars)", len(state))
        except Exception as e:
            raise InkEvaluationError(knot_name="STATE_IMPORT", message=f"Failed to import state: {e}") from e
