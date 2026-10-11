"""Validation helpers for Ink narrative story knots referenced across scenes."""

from pathlib import Path

from bink.story import Story

from pacframework.core.json.loader import load_data_file


def _extract_knots_from_file(*, file_path: Path, referenced_knots: set[str]) -> None:
    """Extract all ink_knot action references from a scene file into referenced_knots set."""
    try:
        data = load_data_file(path=file_path)
    except Exception:
        return

    if not isinstance(data, dict):
        return

    for hotspot in data.get("hotspots", []):
        for action_val in hotspot.get("actions", {}).values():
            if isinstance(action_val, str) and action_val.startswith("ink_knot:"):
                referenced_knots.add(action_val.split(":", 1)[1])


def validate_ink_knots(*, story_json_path: Path, scenes_dir: Path) -> None:
    """Validate that all Ink knots referenced in scene definitions exist in the compiled story.

    Args:
        story_json_path: Path to compiled main_story.json.
        scenes_dir: Directory containing scene YAML/JSON definitions.

    Raises:
        FileNotFoundError: If the compiled story file or scenes directory is missing.
        AssertionError: If a referenced knot is missing from the compiled story.
    """
    if not story_json_path.is_file():
        msg = f"Compiled story JSON not found at {story_json_path}"
        raise FileNotFoundError(msg)
    if not scenes_dir.is_dir():
        msg = f"Scenes directory not found at {scenes_dir}"
        raise FileNotFoundError(msg)

    referenced_knots: set[str] = set()
    for ext in ("*.yaml", "*.yml", "*.json"):
        for scene_file in sorted(scenes_dir.glob(ext)):
            _extract_knots_from_file(file_path=scene_file, referenced_knots=referenced_knots)

    story_content = story_json_path.read_text(encoding="utf-8")
    story = Story(story_content)

    for knot in sorted(referenced_knots):
        try:
            story.choose_path_string(knot)
        except Exception as e:
            msg = f"Referenced Ink knot '{knot}' does not exist in story: {e}"
            raise AssertionError(msg) from e
