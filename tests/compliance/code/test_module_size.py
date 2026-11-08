"""Compliance tests for Module Size Limits (CDE-PYT-018)."""

from __future__ import annotations

import pytest

from tests.support.paths import REPO_ROOT as PROJECT_ROOT

SRC_DIR = PROJECT_ROOT / "src"
HARD_CEILING_LINES = 800
ADVISORY_THRESHOLD_LINES = 500

# Strict whitelist of existing legacy modules exceeding the hard ceiling and their baseline line counts.
# All modules under src/ must stay <= 800 lines (whitelist is completely empty).
KNOWN_OVERSIZED_LEGACY_MODULES: dict[str, int] = {}


@pytest.mark.compliance("CDE-PYT-018-C-01")
def test_module_size_limit() -> None:
    """Verify that no module under src/ exceeds 800 lines hard ceiling (or its legacy baseline)."""
    violations: list[str] = []

    for py_file in SRC_DIR.rglob("*.py"):
        if "__pycache__" in py_file.parts:
            continue

        rel_path = py_file.relative_to(PROJECT_ROOT).as_posix()
        line_count = len(py_file.read_text(encoding="utf-8").splitlines())

        if rel_path in KNOWN_OVERSIZED_LEGACY_MODULES:
            baseline = KNOWN_OVERSIZED_LEGACY_MODULES[rel_path]
            if line_count > baseline:
                violations.append(
                    f"Legacy module '{rel_path}' grew beyond its baseline! Current: {line_count}, Allowed: {baseline}"
                )
        elif line_count > HARD_CEILING_LINES:
            violations.append(
                f"Module '{rel_path}' exceeds the {HARD_CEILING_LINES}-line hard ceiling ({line_count} lines). "
                "Refactor into smaller cohesive modules per rule CDE-PYT-018."
            )

    assert not violations, "Module size violations detected:\n" + "\n".join(f"  - {v}" for v in violations)


@pytest.mark.compliance("CDE-PYT-018-C-01")
def test_no_unnecessary_whitelist_entries() -> None:
    """Verify that whitelisted legacy modules still exist and actually exceed the hard ceiling."""
    obsolete_entries: list[str] = []

    for rel_path in KNOWN_OVERSIZED_LEGACY_MODULES:
        file_path = PROJECT_ROOT / rel_path
        if not file_path.exists():
            obsolete_entries.append(f"Whitelisted module '{rel_path}' no longer exists on disk.")
            continue

        current_lines = len(file_path.read_text(encoding="utf-8").splitlines())
        if current_lines <= HARD_CEILING_LINES:
            obsolete_entries.append(
                f"Whitelisted module '{rel_path}' now has {current_lines} lines (<= {HARD_CEILING_LINES}) "
                "and can be removed from KNOWN_OVERSIZED_LEGACY_MODULES!"
            )

    assert not obsolete_entries, "Obsolete whitelist entries detected:\n" + "\n".join(
        f"  - {e}" for e in obsolete_entries
    )
