"""Unit tests for built-in rules (CDE-PYT-018 and CDE-TST-011)."""

from pathlib import Path

from tools.ase_compliance.builtin_rules.code.module_size import (
    SourceModuleSizeRule,
    TestSuiteModuleSizeRule,
)
from tools.ase_compliance.core.context import FileContext


def test_source_module_size_rule(tmp_path: Path) -> None:
    rule = SourceModuleSizeRule(config={"max_lines": 10})

    # Within limit
    small_file = tmp_path / "src" / "pacframework" / "core" / "small.py"
    small_file.parent.mkdir(parents=True)
    small_file.write_text("\n".join(f"line_{i} = {i}" for i in range(5)), encoding="utf-8")
    ctx_small = FileContext.from_file(path=small_file)
    assert rule.check_text(context=ctx_small) == []

    # Exceeding limit
    large_file = tmp_path / "src" / "pacframework" / "core" / "large.py"
    large_file.write_text("\n".join(f"line_{i} = {i}" for i in range(15)), encoding="utf-8")
    ctx_large = FileContext.from_file(path=large_file)
    violations = rule.check_text(context=ctx_large)
    assert len(violations) == 1
    assert violations[0].rule_id == "CDE-PYT-018"
    assert violations[0].line == 11


def test_test_module_size_rule(tmp_path: Path) -> None:
    rule = TestSuiteModuleSizeRule(config={"max_lines": 10})

    test_file = tmp_path / "tests" / "functional" / "test_sample.py"
    test_file.parent.mkdir(parents=True)
    test_file.write_text("\n".join(f"# test line {i}" for i in range(12)), encoding="utf-8")

    ctx = FileContext.from_file(path=test_file)
    violations = rule.check_text(context=ctx)
    assert len(violations) == 1
    assert violations[0].rule_id == "CDE-TST-011"
