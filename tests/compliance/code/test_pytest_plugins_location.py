"""Compliance test for Pytest Plugin Location (CDE-TST-015)."""

import ast

import pytest

from tests.support.paths import REPO_ROOT

TESTS_DIR = REPO_ROOT / "tests"
ROOT_CONFTEST = TESTS_DIR / "conftest.py"


def _find_plugin_assignments(tree: ast.AST) -> list[int]:
    """Return line numbers of pytest_plugins assignments in AST."""
    line_numbers: list[int] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        targets = [t for t in node.targets if isinstance(t, ast.Name) and t.id == "pytest_plugins"]
        if targets:
            line_numbers.append(node.lineno)
    return line_numbers


@pytest.mark.compliance("CDE-TST-015-C-01")
def test_pytest_plugins_only_in_root_conftest() -> None:
    """Verify that pytest_plugins is defined strictly in root tests/conftest.py (CDE-TST-015)."""
    violations: list[str] = []

    for conftest_path in TESTS_DIR.rglob("conftest.py"):
        if conftest_path.resolve() == ROOT_CONFTEST.resolve():
            continue

        tree = ast.parse(conftest_path.read_text(encoding="utf-8"), filename=str(conftest_path))
        for lineno in _find_plugin_assignments(tree):
            violations.append(
                f"{conftest_path.relative_to(REPO_ROOT)}:{lineno} defines 'pytest_plugins'. "
                "Pytest forbids pytest_plugins in non-root conftests; move to tests/conftest.py."
            )

    assert not violations, "Forbidden pytest_plugins declarations in nested conftests:\n" + "\n".join(violations)
