"""Compliance test enforcing central test path constants (CDE-TST-014).

Test modules must import ``REPO_ROOT`` / ``SUPPORT_RESOURCES_DIR`` from ``tests/support/paths.py`` instead of
computing directory ancestry from ``__file__`` (``parents[N]`` or chained ``.parent.parent``).
"""

import ast

import pytest

from tests.support.paths import REPO_ROOT

TESTS_DIR = REPO_ROOT / "tests"
CANONICAL_PATHS_MODULE = TESTS_DIR / "support" / "paths.py"


def find_ancestry_violations(*, source: str) -> list[int]:
    """Finds line numbers using ``__file__``-rooted ancestry arithmetic.

    Flags ``<expr>.parents[N]`` and chained ``<expr>.parent.parent`` where the expression contains ``__file__``.

    Args:
        source: Python source code to inspect.

    Returns:
        Sorted list of 1-based line numbers containing a violation.
    """
    lines: set[int] = set()
    for node in ast.walk(ast.parse(source)):
        is_parents_index = (
            isinstance(node, ast.Subscript) and isinstance(node.value, ast.Attribute) and node.value.attr == "parents"
        )
        is_chained_parent = (
            isinstance(node, ast.Attribute)
            and node.attr == "parent"
            and isinstance(node.value, ast.Attribute)
            and node.value.attr == "parent"
        )
        if not (is_parents_index or is_chained_parent):
            continue
        if any(isinstance(child, ast.Name) and child.id == "__file__" for child in ast.walk(node)):
            lines.add(node.lineno)
    return sorted(lines)


@pytest.mark.compliance("CDE-TST-014-C-01")
def test_no_file_ancestry_arithmetic_in_tests() -> None:
    """Verifies that no test module computes directory ancestry from ``__file__``."""
    violations: list[str] = []
    for test_file in sorted(TESTS_DIR.rglob("*.py")):
        if test_file == CANONICAL_PATHS_MODULE or "__pycache__" in test_file.parts:
            continue
        for line_no in find_ancestry_violations(source=test_file.read_text(encoding="utf-8")):
            violations.append(f"{test_file.relative_to(REPO_ROOT).as_posix()}:{line_no}")

    assert not violations, (
        "File-ancestry arithmetic (parents[N] / chained .parent) found in test modules:\n"
        + "\n".join(violations)
        + "\nImport REPO_ROOT or SUPPORT_RESOURCES_DIR from 'tests/support/paths.py' instead (CDE-TST-014)."
    )


@pytest.mark.compliance("CDE-TST-014-C-01")
def test_ancestry_detector_flags_only_file_rooted_arithmetic() -> None:
    """Verifies the detector flags ``__file__`` ancestry but not unrelated parent access."""
    assert find_ancestry_violations(source="R = Path(__file__).resolve().parents[4] / 'x'\n") == [1]
    assert find_ancestry_violations(source="R = Path(__file__).resolve().parent.parent\n") == [1]
    assert find_ancestry_violations(source="R = Path(__file__).parent / 'data'\n") == []
    assert find_ancestry_violations(source="R = tmp_path.parent.parent\n") == []
