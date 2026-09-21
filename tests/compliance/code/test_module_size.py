"""Compliance tests for Module Size Limits (CDE-PYT-018)."""

from __future__ import annotations

from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
SRC_DIR = PROJECT_ROOT / "src"
MAX_MODULE_LINES = 400

# Strict whitelist of existing legacy modules exceeding 400 lines and their baseline line counts.
# These modules may NOT grow beyond their baseline; new modules must strictly stay <= 400 lines.
KNOWN_OVERSIZED_LEGACY_MODULES: dict[str, int] = {
    "src/pacframework/core/audio/audio_manager.py": 522,
    "src/pacframework/presentation/views/gameplay_view.py": 470,
    "src/pacframework/core/navigation/pathfinding.py": 457,
    "src/pacframework/presentation/ui/save_load_dialog.py": 455,
    "src/pacframework/presentation/ui/scene_section.py": 448,
    "src/pacframework/core/navigation/geometry.py": 442,
    "src/pacframework/presentation/ui/inventory_ui.py": 410,
    "src/pacframework/core/registries/input.py": 403,
}


@pytest.mark.compliance("CDE-PYT-018-C-01")
def test_module_size_limit() -> None:
    """Verify that no module under src/ exceeds 400 lines (or its legacy baseline)."""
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
        elif line_count > MAX_MODULE_LINES:
            violations.append(
                f"Module '{rel_path}' exceeds the {MAX_MODULE_LINES}-line limit ({line_count} lines). "
                "Refactor into smaller cohesive modules per rule CDE-PYT-018."
            )

    assert not violations, "Module size violations detected:\n" + "\n".join(f"  - {v}" for v in violations)


@pytest.mark.compliance("CDE-PYT-018-C-01")
def test_no_unnecessary_whitelist_entries() -> None:
    """Verify that whitelisted legacy modules still exist and actually exceed 400 lines."""
    obsolete_entries: list[str] = []

    for rel_path in KNOWN_OVERSIZED_LEGACY_MODULES:
        file_path = PROJECT_ROOT / rel_path
        if not file_path.exists():
            obsolete_entries.append(f"Whitelisted module '{rel_path}' no longer exists on disk.")
            continue

        current_lines = len(file_path.read_text(encoding="utf-8").splitlines())
        if current_lines <= MAX_MODULE_LINES:
            obsolete_entries.append(
                f"Whitelisted module '{rel_path}' now has {current_lines} lines (<= {MAX_MODULE_LINES}) "
                "and can be removed from KNOWN_OVERSIZED_LEGACY_MODULES!"
            )

    assert not obsolete_entries, "Obsolete whitelist entries detected:\n" + "\n".join(
        f"  - {e}" for e in obsolete_entries
    )
