"""Compliance test ensuring pacframework and demo_game never import from pacdesigner."""

import ast
from pathlib import Path

import pytest

from tests.support.paths import REPO_ROOT


def _find_designer_import_violations(py_file: Path) -> list[str]:
    """Inspect a single Python file for illegal pacdesigner imports."""
    violations: list[str] = []
    try:
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    except Exception:
        return violations

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.startswith("pacdesigner"):
                    violations.append(f"{py_file}:{node.lineno} imports '{alias.name}'")
        elif isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("pacdesigner"):
            violations.append(f"{py_file}:{node.lineno} imports from '{node.module}'")
    return violations


@pytest.mark.compliance("DES-ARC-001-C-02")
def test_pacframework_never_imports_pacdesigner() -> None:
    """Verify that no file in src/pacframework or demo_game imports pacdesigner."""
    root = REPO_ROOT
    search_dirs = [root / "src" / "pacframework", root / "demo_game"]

    violations: list[str] = []
    for s_dir in search_dirs:
        if not s_dir.exists():
            continue
        for py_file in s_dir.rglob("*.py"):
            violations.extend(_find_designer_import_violations(py_file))

    assert not violations, "Architectural isolation violation! pacdesigner must not be imported:\n" + "\n".join(
        violations
    )
