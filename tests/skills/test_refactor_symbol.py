"""Functional test for .agents/skills/refactor-symbol/scripts/refactor_symbol.py using synthetic temporary workspace."""

import subprocess
import sys
from pathlib import Path

from tests.support.paths import REPO_ROOT

SCRIPT_PATH = REPO_ROOT / ".agents" / "skills" / "refactor-symbol" / "scripts" / "refactor_symbol.py"


def test_refactor_symbol_script_dry_run(tmp_path: Path) -> None:
    """Test that refactor_symbol.py in dry-run mode prints a diff without modifying files."""
    test_file = tmp_path / "sample.py"
    test_file.write_text("class OldClassName:\n    pass\n\ninstance = OldClassName()\n", encoding="utf-8")

    cmd = [
        sys.executable,
        str(SCRIPT_PATH),
        "--root",
        str(tmp_path),
        "--file",
        str(test_file),
        "--symbol",
        "OldClassName",
        "--new-name",
        "NewClassName",
        "--dry-run",
    ]

    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    assert "[DRY RUN]" in result.stdout
    assert "NewClassName" in result.stdout

    # Verify file was NOT modified
    content = test_file.read_text(encoding="utf-8")
    assert "class OldClassName:" in content
    assert "NewClassName" not in content


def test_refactor_symbol_script_apply(tmp_path: Path) -> None:
    """Test that refactor_symbol.py modifies all references across files in the workspace."""
    file_a = tmp_path / "module_a.py"
    file_a.write_text("class TargetEntity:\n    pass\n", encoding="utf-8")

    file_b = tmp_path / "module_b.py"
    file_b.write_text("from module_a import TargetEntity\n\nentity = TargetEntity()\n", encoding="utf-8")

    cmd = [
        sys.executable,
        str(SCRIPT_PATH),
        "--root",
        str(tmp_path),
        "--file",
        str(file_a),
        "--symbol",
        "TargetEntity",
        "--new-name",
        "RenamedEntity",
    ]

    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    assert "[SUCCESS]" in result.stdout

    # Verify file_a was renamed
    content_a = file_a.read_text(encoding="utf-8")
    assert "class RenamedEntity:" in content_a

    # Verify file_b import and usage was renamed
    content_b = file_b.read_text(encoding="utf-8")
    assert "from module_a import RenamedEntity" in content_b
    assert "entity = RenamedEntity()" in content_b
