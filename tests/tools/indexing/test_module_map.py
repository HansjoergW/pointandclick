"""Unit tests for scripts/update_module_map.py."""

from __future__ import annotations

from pathlib import Path

from scripts.update_module_map import (
    extract_docstring_summary,
    extract_key_symbols,
    generate_module_map_content,
    scan_subsystems,
    update_module_map_file,
    verify_module_map_sync,
)


def test_extract_docstring_summary_valid(tmp_path: Path) -> None:
    """Verify that docstring first line is correctly extracted."""
    file_path = tmp_path / "module.py"
    file_path.write_text('"""First line summary.\n\nMore details here.\n"""\n', encoding="utf-8")
    assert extract_docstring_summary(file_path=file_path) == "First line summary."


def test_extract_docstring_summary_empty_or_missing(tmp_path: Path) -> None:
    """Verify empty string return on missing file or empty docstring."""
    missing_file = tmp_path / "missing.py"
    assert extract_docstring_summary(file_path=missing_file) == ""

    empty_file = tmp_path / "empty.py"
    empty_file.write_text("# Just comments\nx = 1\n", encoding="utf-8")
    assert extract_docstring_summary(file_path=empty_file) == ""


def test_extract_key_symbols_with_all(tmp_path: Path) -> None:
    """Verify that symbols from explicit __all__ are extracted."""
    file_path = tmp_path / "all_mod.py"
    file_path.write_text('__all__ = ["AlphaClass", "BetaFunc"]\n', encoding="utf-8")
    assert extract_key_symbols(file_path=file_path) == ["AlphaClass", "BetaFunc"]


def test_extract_key_symbols_fallback_classes(tmp_path: Path) -> None:
    """Verify that public classes and functions are extracted when __all__ is absent."""
    file_path = tmp_path / "classes_mod.py"
    file_path.write_text(
        "class PublicOne:\n    pass\n\nclass _Private:\n    pass\n\ndef public_helper():\n    pass\n",
        encoding="utf-8",
    )
    assert extract_key_symbols(file_path=file_path) == ["PublicOne"]


def test_scan_subsystems_finds_project_packages() -> None:
    """Verify that scan_subsystems discovers core framework and designer packages."""
    subsystems = scan_subsystems()
    paths = [s["path"] for s in subsystems]
    assert "src/pacframework/core/scene" in paths
    assert "src/pacdesigner/app" in paths


def test_generate_module_map_content_within_bounds() -> None:
    """Verify that generated module map is non-empty, contains headers, and remains <= 130 lines."""
    content = generate_module_map_content()
    lines = content.strip().splitlines()
    assert "# Architectural Package & Module Map" in content
    assert "src/pacframework/core" in content
    assert "src/pacdesigner" in content
    assert "Testing & Verification Alignment" in content
    assert len(lines) <= 130, f"module_map.md exceeded 130 lines ({len(lines)} lines)"


def test_update_and_verify_module_map_sync(tmp_path: Path) -> None:
    """Verify sync verification reports errors on out-of-date content and passes when up-to-date."""
    map_path = tmp_path / "module_map.md"

    # Initially missing
    errs = verify_module_map_sync(map_path=map_path)
    assert len(errs) == 1
    assert "does not exist" in errs[0]

    # Generate file
    changed = update_module_map_file(map_path=map_path)
    assert changed is True
    assert map_path.exists()

    # Re-updating without changes returns False
    changed_again = update_module_map_file(map_path=map_path)
    assert changed_again is False

    # Now verify sync succeeds
    errs_synced = verify_module_map_sync(map_path=map_path)
    assert errs_synced == []

    # Corrupt content
    map_path.write_text("# Out of date", encoding="utf-8")
    errs_corrupt = verify_module_map_sync(map_path=map_path)
    assert len(errs_corrupt) == 1
    assert "out-of-date" in errs_corrupt[0]
