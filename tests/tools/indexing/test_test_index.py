"""Unit tests for tools.indexing.test_index."""

from __future__ import annotations

import json
from pathlib import Path

from tools.indexing.test_index import (
    determine_test_category,
    update_test_index_file,
    verify_test_index_sync,
)


def test_determine_test_category() -> None:
    """Verify category mapping for tests directory."""
    assert determine_test_category(relative_path=Path("compliance/test_rule.py")) == "compliance"
    assert determine_test_category(relative_path=Path("skills/test_skill.py")) == "skills"
    assert determine_test_category(relative_path=Path("tools/test_tool.py")) == "tools"
    assert determine_test_category(relative_path=Path("functional/unit/test_unit.py")) == "unit"
    assert determine_test_category(relative_path=Path("functional/e2e/test_e2e.py")) == "e2e"


def test_build_test_index_and_update(tmp_path: Path) -> None:
    """Verify build_test_index and update_test_index_file."""
    test_dir = tmp_path / "tests" / "compliance"
    test_dir.mkdir(parents=True)
    test_file = test_dir / "test_sample.py"
    test_file.write_text(
        '"""Test sample summary."""\n\n'
        "import pytest\n\n"
        '@pytest.mark.compliance(check="RULE-001-C-01")\n'
        "def test_check() -> None:\n"
        "    pass\n",
        encoding="utf-8",
    )

    index_path = tmp_path / "docs" / "test_index.json"
    changed = update_test_index_file(index_path=index_path, root_dir=tmp_path)
    assert changed is True
    assert index_path.exists()

    data = json.loads(index_path.read_text(encoding="utf-8"))
    assert "tests/compliance/test_sample.py" in data["test_modules"]
    mod_info = data["test_modules"]["tests/compliance/test_sample.py"]
    assert mod_info["summary"] == "Test sample summary."
    assert "test_check" in mod_info["test_cases"]
    assert "RULE-001-C-01" in mod_info["rules"]
    assert "RULE-001-C-01" in data["compliance_rules"]

    errors = verify_test_index_sync(index_path=index_path, root_dir=tmp_path)
    assert errors == []

    # Second update should return False
    assert update_test_index_file(index_path=index_path, root_dir=tmp_path) is False
