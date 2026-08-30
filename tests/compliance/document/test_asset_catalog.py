"""Compliance tests for asset catalog and schema validation."""

from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


@pytest.mark.compliance("DOC-AST-002-C-01")
def test_runtime_resources_are_inside_assets() -> None:
    """Verifies that no runtime resources exist outside of the assets/ directory."""

    violations: list[str] = []

    # 1. Check for items.json in root data folder
    items_path = PROJECT_ROOT / "data" / "items.json"
    if items_path.exists():
        violations.append(f"Runtime item database found outside assets: {items_path.relative_to(PROJECT_ROOT)}")

    # 2. Check for scenes in data/scenes/
    scenes_dir = PROJECT_ROOT / "data" / "scenes"
    if scenes_dir.exists() and any(scenes_dir.glob("*.json")):
        violations.append(f"Runtime scene definitions found outside assets in: {scenes_dir.relative_to(PROJECT_ROOT)}")

    # 3. Check for compiled story JSON in dialogue folder
    dialogue_dir = PROJECT_ROOT / "dialogue"
    if dialogue_dir.exists():
        for json_file in dialogue_dir.glob("*.json"):
            violations.append(f"Compiled story JSON found outside assets: {json_file.relative_to(PROJECT_ROOT)}")

    assert not violations, "Found runtime resources outside the assets/ directory:\n" + "\n".join(violations)
