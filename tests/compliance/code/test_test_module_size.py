"""Compliance tests for Test Module Size Limits (CDE-TST-011)."""

from __future__ import annotations

import pytest

from tests.support.paths import REPO_ROOT as PROJECT_ROOT

TESTS_DIR = PROJECT_ROOT / "tests"
HARD_CEILING_LINES = 800
ADVISORY_THRESHOLD_LINES = 500


@pytest.mark.compliance("CDE-TST-011-C-01")
def test_test_module_size_limit() -> None:
    """Verify that no test module under tests/ exceeds the 800-line hard ceiling."""
    violations: list[str] = []

    for py_file in TESTS_DIR.rglob("*.py"):
        if "__pycache__" in py_file.parts or py_file.name.startswith(".#"):
            continue

        rel_path = py_file.relative_to(PROJECT_ROOT).as_posix()
        line_count = len(py_file.read_text(encoding="utf-8").splitlines())

        if line_count > HARD_CEILING_LINES:
            violations.append(
                f"Test module '{rel_path}' exceeds the {HARD_CEILING_LINES}-line hard ceiling ({line_count} lines). "
                "Refactor into smaller cohesive, scenario-focused test modules per rule CDE-TST-011."
            )

    assert not violations, "Test module size violations detected:\n" + "\n".join(f"  - {v}" for v in violations)
