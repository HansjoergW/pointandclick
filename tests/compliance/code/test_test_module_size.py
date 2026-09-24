"""Compliance tests for Test Module Size Limits (CDE-TST-011)."""

from __future__ import annotations

from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
TESTS_DIR = PROJECT_ROOT / "tests"
MAX_TEST_MODULE_LINES = 400


@pytest.mark.compliance("CDE-TST-011-C-01")
def test_test_module_size_limit() -> None:
    """Verify that no test module under tests/ exceeds 400 lines."""
    violations: list[str] = []

    for py_file in TESTS_DIR.rglob("*.py"):
        if "__pycache__" in py_file.parts or py_file.name.startswith(".#"):
            continue

        rel_path = py_file.relative_to(PROJECT_ROOT).as_posix()
        line_count = len(py_file.read_text(encoding="utf-8").splitlines())

        if line_count > MAX_TEST_MODULE_LINES:
            violations.append(
                f"Test module '{rel_path}' exceeds the {MAX_TEST_MODULE_LINES}-line limit ({line_count} lines). "
                "Refactor into smaller cohesive, scenario-focused test modules per rule CDE-TST-011."
            )

    assert not violations, "Test module size violations detected:\n" + "\n".join(f"  - {v}" for v in violations)
