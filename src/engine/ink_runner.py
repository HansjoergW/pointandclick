"""Ink Runner — Bridge between the Arcade engine and ink-py.

Responsibilities:
- Load and initialize Ink story from .ink/.json files
- Evaluate Ink knots/stitches (e.g. 'npc_talk', 'search_alley')
- Read/write Ink variables (game state flags)
- Parse event triggers from Ink output (e.g. '// EVENT: ADD_ITEM(key)')
"""

import re

# Regex to match event trigger comments in Ink output
EVENT_PATTERN = re.compile(r"//\s*EVENT:\s*(\w+)\(([^)]*)\)")


def parse_ink_events(ink_output: str) -> list[tuple[str, str]]:
    """Parse event trigger comments from Ink story output.

    Ink stories can embed engine events as comments::

        // EVENT: ADD_ITEM(key)
        // EVENT: CHANGE_SCENE(room_inside)

    Args:
        ink_output: The raw text output from an Ink evaluation.

    Returns:
        List of (event_name, event_arg) tuples.
    """
    return EVENT_PATTERN.findall(ink_output)


# TODO: Implement InkRunner class
# - load_story(ink_path: str) -> load and compile Ink story
# - evaluate_knot(knot_name: str) -> run a knot and return text + events
# - get_variable(name: str) -> read an Ink variable
# - set_variable(name: str, value) -> set an Ink variable
