"""Unit tests for RuleRegistry duplicate rule ID guard and workspace rule uniqueness."""

from pathlib import Path

import pytest
from tests.support.paths import REPO_ROOT

from tools.ase_compliance.core.config import ComplianceConfig
from tools.ase_compliance.core.registry import DuplicateRuleIdError, RuleRegistry
from tools.ase_compliance.core.rule import BaseRule, RuleMetadata, Severity


class _RuleAlpha(BaseRule):
    metadata = RuleMetadata(
        id="DUP-TEST-001",
        title="Alpha",
        description="First rule.",
        category="docs",
        default_severity=Severity.ERROR,
    )


class _RuleBeta(BaseRule):
    metadata = RuleMetadata(
        id="DUP-TEST-001",
        title="Beta",
        description="Second colliding rule.",
        category="docs",
        default_severity=Severity.ERROR,
    )


def test_register_rule_class_raises_on_duplicate_id() -> None:
    """Registering a second rule with an already-registered ID fails fast."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=_RuleAlpha, source_file=Path("alpha.py"))

    with pytest.raises(DuplicateRuleIdError) as exc_info:
        registry.register_rule_class(rule_cls=_RuleBeta, source_file=Path("beta.py"))

    err = exc_info.value
    assert err.rule_id == "DUP-TEST-001"
    assert err.existing_class == "_RuleAlpha"
    assert err.new_class == "_RuleBeta"
    assert "DUP-TEST-001" in str(err)


def test_register_rule_class_raises_even_when_first_rule_disabled() -> None:
    """Disabled rules still claim their rule ID and reject duplicate registrations."""
    cfg = ComplianceConfig(rules={"DUP-TEST-001": {"enabled": False}})
    registry = RuleRegistry(config=cfg)
    registry.register_rule_class(rule_cls=_RuleAlpha, source_file=Path("alpha.py"))

    with pytest.raises(DuplicateRuleIdError):
        registry.register_rule_class(rule_cls=_RuleBeta, source_file=Path("beta.py"))


def test_load_from_directory_propagates_duplicate_rule_id_error(tmp_path: Path) -> None:
    """Directory discovery propagates DuplicateRuleIdError instead of swallowing it."""
    rule_src = """
from tools.ase_compliance.core.rule import BaseRule, RuleMetadata, Severity

class FirstRule(BaseRule):
    metadata = RuleMetadata(
        id="DUP-DIR-001",
        title="First",
        description="First.",
        category="docs",
        default_severity=Severity.ERROR,
    )
"""
    second_src = """
from tools.ase_compliance.core.rule import BaseRule, RuleMetadata, Severity

class SecondRule(BaseRule):
    metadata = RuleMetadata(
        id="DUP-DIR-001",
        title="Second",
        description="Second.",
        category="docs",
        default_severity=Severity.ERROR,
    )
"""
    (tmp_path / "a_first.py").write_text(rule_src, encoding="utf-8", newline="\n")
    (tmp_path / "b_second.py").write_text(second_src, encoding="utf-8", newline="\n")

    registry = RuleRegistry()
    with pytest.raises(DuplicateRuleIdError) as exc_info:
        registry.load_from_directory(directory=tmp_path)

    assert exc_info.value.rule_id == "DUP-DIR-001"


def test_workspace_builtin_and_custom_rules_have_zero_collisions() -> None:
    """Full workspace rule discovery succeeds with zero duplicate rule IDs."""
    builtin_dir = REPO_ROOT / "tools" / "ase_compliance" / "builtin_rules"
    custom_dir = REPO_ROOT / "rules" / "compliance"
    cfg = ComplianceConfig(rule_paths=[custom_dir])
    registry = RuleRegistry(config=cfg)
    registry.discover_all(builtin_dir=builtin_dir)

    expected_ids = {
        "DOC-GEN-001",
        "DOC-GEN-003",
        "DOC-TSK-001",
        "DOC-SPC-002",
        "DOC-SPC-005",
        "CDE-PYT-002",
        "CDE-PYT-004",
        "CDE-PYT-007",
        "CDE-PYT-008",
        "CDE-PYT-015",
        "CDE-PYT-016",
        "CDE-TST-001",
    }
    assert expected_ids.issubset(set(registry.rules.keys()))
