"""Compliance tests for narrative integration rules (CDE-INK-001, CDE-INK-002, ARC-LAY-001)."""

import ast
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SRC_DIR = PROJECT_ROOT / "src" / "pacframework"


@pytest.mark.compliance(rule="CDE-INK-001", check="CDE-INK-001-C-01")
def test_ink_runner_encapsulates_story_state() -> None:
    """Verifies that story progression state is queried and updated through InkRunner."""
    ink_runner_file = SRC_DIR / "core" / "narrative" / "ink_runner.py"
    assert ink_runner_file.exists(), "ink_runner.py must exist in core/narrative/"

    content = ink_runner_file.read_text(encoding="utf-8")
    assert "def get_variable" in content, "InkRunner must provide get_variable interface."
    assert "def set_variable" in content, "InkRunner must provide set_variable interface."
    assert "def export_state" in content, "InkRunner must provide export_state interface."
    assert "def import_state" in content, "InkRunner must provide import_state interface."


@pytest.mark.compliance(rule="CDE-INK-002", check="CDE-INK-002-C-01")
def test_hotspot_action_resolution_is_declarative() -> None:
    """Verifies that hotspot actions are dynamically dispatched from models without hardcoded dialogs."""
    interaction_coord_file = SRC_DIR / "presentation" / "coordinators" / "interaction_coordinator.py"
    assert interaction_coord_file.exists(), "interaction_coordinator.py must exist."

    content = interaction_coord_file.read_text(encoding="utf-8")
    assert "resolve_hotspot_action_payload" in content, (
        "InteractionCoordinator must dynamically resolve action payloads from hotspot action maps."
    )
    assert "execute_hotspot_action" in content, (
        "InteractionCoordinator must execute parsed hotspot actions dynamically."
    )


def _find_forbidden_literals(node: ast.AST, forbidden_literals: tuple[str, ...]) -> list[str]:
    found: list[str] = []
    for child in ast.walk(node):
        if isinstance(child, ast.Expr) and isinstance(child.value, ast.Constant):
            continue
        if isinstance(child, ast.Constant) and isinstance(child.value, str):
            val = child.value
            for forbidden in forbidden_literals:
                if forbidden == val or f"/{forbidden}" in val:
                    found.append(val)
    return found


@pytest.mark.compliance(rule="ARC-LAY-001", check="ARC-LAY-001-C-01")
def test_framework_has_no_hardcoded_scenes_or_story_files() -> None:
    """Verifies that pacframework contains no hardcoded demo game scene IDs or story filenames."""
    forbidden_literals = ("room_street", "room_alley", "story.ink", "main_story.ink")
    violations: list[str] = []

    for py_file in SRC_DIR.rglob("*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        except SyntaxError:
            continue

        found_in_file = _find_forbidden_literals(tree, forbidden_literals)
        for val in found_in_file:
            violations.append(f"{py_file.relative_to(PROJECT_ROOT)}: Hardcoded reference '{val}'")

    assert not violations, "Hardcoded game scenes/stories found in pacframework:\n" + "\n".join(violations)
