"""Unit tests for built-in rules (CDE-PYT-018 and CDE-TST-011)."""

from pathlib import Path

from tools.ase_compliance.builtin_rules.code.module_size import (
    SourceModuleSizeRule,
    TestSuiteModuleSizeRule,
)
from tools.ase_compliance.core.context import FileContext


def test_source_module_size_rule(tmp_path: Path) -> None:
    rule = SourceModuleSizeRule(config={"max_lines": 20, "advisory_lines": 10})

    # Within green zone (<= 10)
    small_file = tmp_path / "src" / "pacframework" / "core" / "small.py"
    small_file.parent.mkdir(parents=True)
    small_file.write_text("\n".join(f"line_{i} = {i}" for i in range(5)), encoding="utf-8")
    ctx_small = FileContext.from_file(path=small_file)
    assert rule.check_text(context=ctx_small) == []

    # Exceeding advisory threshold (11-20 -> WARNING)
    medium_file = tmp_path / "src" / "pacframework" / "core" / "medium.py"
    medium_file.write_text("\n".join(f"line_{i} = {i}" for i in range(15)), encoding="utf-8")
    ctx_medium = FileContext.from_file(path=medium_file)
    violations_med = rule.check_text(context=ctx_medium)
    assert len(violations_med) == 1
    assert violations_med[0].rule_id == "CDE-PYT-018"
    assert violations_med[0].severity.value == "warning"
    assert violations_med[0].line == 11

    # Exceeding hard ceiling (> 20 -> ERROR)
    large_file = tmp_path / "src" / "pacframework" / "core" / "large.py"
    large_file.write_text("\n".join(f"line_{i} = {i}" for i in range(25)), encoding="utf-8")
    ctx_large = FileContext.from_file(path=large_file)
    violations_lg = rule.check_text(context=ctx_large)
    assert len(violations_lg) == 1
    assert violations_lg[0].rule_id == "CDE-PYT-018"
    assert violations_lg[0].severity.value == "error"
    assert violations_lg[0].line == 21


def test_test_module_size_rule(tmp_path: Path) -> None:
    rule = TestSuiteModuleSizeRule(config={"max_lines": 20, "advisory_lines": 10})

    # Within green zone (<= 10)
    small_test = tmp_path / "tests" / "functional" / "test_small.py"
    small_test.parent.mkdir(parents=True)
    small_test.write_text("\n".join(f"# test line {i}" for i in range(8)), encoding="utf-8")
    ctx_small = FileContext.from_file(path=small_test)
    assert rule.check_text(context=ctx_small) == []

    # Exceeding advisory threshold (11-20 -> WARNING)
    medium_test = tmp_path / "tests" / "functional" / "test_medium.py"
    medium_test.write_text("\n".join(f"# test line {i}" for i in range(12)), encoding="utf-8")
    ctx_med = FileContext.from_file(path=medium_test)
    violations_med = rule.check_text(context=ctx_med)
    assert len(violations_med) == 1
    assert violations_med[0].rule_id == "CDE-TST-011"
    assert violations_med[0].severity.value == "warning"

    # Exceeding hard ceiling (> 20 -> ERROR)
    large_test = tmp_path / "tests" / "functional" / "test_large.py"
    large_test.write_text("\n".join(f"# test line {i}" for i in range(25)), encoding="utf-8")
    ctx_lg = FileContext.from_file(path=large_test)
    violations_lg = rule.check_text(context=ctx_lg)
    assert len(violations_lg) == 1
    assert violations_lg[0].rule_id == "CDE-TST-011"
    assert violations_lg[0].severity.value == "error"
