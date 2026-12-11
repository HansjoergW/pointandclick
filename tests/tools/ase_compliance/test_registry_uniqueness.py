"""Unit tests for RuleRegistry duplicate rule ID guard and workspace rule uniqueness."""

from pathlib import Path

import pytest
from tests.support.paths import REPO_ROOT

from tools.ase_compliance.core.config import ComplianceConfig
from tools.ase_compliance.core.registry import (
    DuplicateRuleIdError,
    InvalidRuleIdNamespaceError,
    RuleRegistry,
)
from tools.ase_compliance.core.rule import BaseRule, CheckItem, RuleMetadata, Severity


class _RuleAlpha(BaseRule):
    metadata = RuleMetadata(
        id="P-DUP-TEST-001",
        title="Alpha",
        description="First rule.",
        category="docs",
        default_severity=Severity.ERROR,
    )


class _RuleBeta(BaseRule):
    metadata = RuleMetadata(
        id="P-DUP-TEST-001",
        title="Beta",
        description="Second colliding rule.",
        category="docs",
        default_severity=Severity.ERROR,
    )


class _ProjectRuleMissingPrefix(BaseRule):
    metadata = RuleMetadata(
        id="CDE-BAD-001",
        title="Missing Prefix",
        description="Project rule missing P- prefix.",
        category="code",
        default_severity=Severity.ERROR,
    )


class _ProjectRuleBadCheckPrefix(BaseRule):
    metadata = RuleMetadata(
        id="P-CDE-BAD-002",
        title="Bad Check Prefix",
        description="Project rule with unprefixed check ID.",
        category="code",
        default_severity=Severity.ERROR,
        checks=[CheckItem(id="CDE-BAD-002-C-01", description="Unprefixed check")],
    )


class _BuiltinRuleWithProjectPrefix(BaseRule):
    metadata = RuleMetadata(
        id="P-CDE-BUILTIN-001",
        title="Illegal Builtin Prefix",
        description="Built-in rule illegally using P- prefix.",
        category="code",
        default_severity=Severity.ERROR,
    )


class _BuiltinRuleBadCheckPrefix(BaseRule):
    metadata = RuleMetadata(
        id="CDE-BUILTIN-002",
        title="Illegal Builtin Check Prefix",
        description="Built-in rule with P- check ID.",
        category="code",
        default_severity=Severity.ERROR,
        checks=[CheckItem(id="P-CDE-BUILTIN-002-C-01", description="Prefixed check")],
    )


def test_register_rule_class_raises_on_duplicate_id() -> None:
    """Registering a second rule with an already-registered ID fails fast."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=_RuleAlpha, source_file=Path("alpha.py"))

    with pytest.raises(DuplicateRuleIdError) as exc_info:
        registry.register_rule_class(rule_cls=_RuleBeta, source_file=Path("beta.py"))

    err = exc_info.value
    assert err.rule_id == "P-DUP-TEST-001"
    assert err.existing_class == "_RuleAlpha"
    assert err.new_class == "_RuleBeta"
    assert "P-DUP-TEST-001" in str(err)


def test_register_rule_class_raises_even_when_first_rule_disabled() -> None:
    """Disabled rules still claim their rule ID and reject duplicate registrations."""
    cfg = ComplianceConfig(rules={"P-DUP-TEST-001": {"enabled": False}})
    registry = RuleRegistry(config=cfg)
    registry.register_rule_class(rule_cls=_RuleAlpha, source_file=Path("alpha.py"))

    with pytest.raises(DuplicateRuleIdError):
        registry.register_rule_class(rule_cls=_RuleBeta, source_file=Path("beta.py"))


def test_register_rule_class_enforces_p_prefix_for_project_and_builtin_rules() -> None:
    """Project rules must start with P- (ID and checks); built-in rules must not."""
    registry = RuleRegistry()

    with pytest.raises(InvalidRuleIdNamespaceError) as exc_proj:
        registry.register_rule_class(rule_cls=_ProjectRuleMissingPrefix, is_builtin=False)
    assert exc_proj.value.rule_id == "CDE-BAD-001"
    assert exc_proj.value.is_builtin is False

    with pytest.raises(InvalidRuleIdNamespaceError) as exc_proj_chk:
        registry.register_rule_class(rule_cls=_ProjectRuleBadCheckPrefix, is_builtin=False)
    assert exc_proj_chk.value.check_id == "CDE-BAD-002-C-01"

    with pytest.raises(InvalidRuleIdNamespaceError) as exc_builtin:
        registry.register_rule_class(rule_cls=_BuiltinRuleWithProjectPrefix, is_builtin=True)
    assert exc_builtin.value.rule_id == "P-CDE-BUILTIN-001"
    assert exc_builtin.value.is_builtin is True

    with pytest.raises(InvalidRuleIdNamespaceError) as exc_builtin_chk:
        registry.register_rule_class(rule_cls=_BuiltinRuleBadCheckPrefix, is_builtin=True)
    assert exc_builtin_chk.value.check_id == "P-CDE-BUILTIN-002-C-01"


def test_load_from_directory_propagates_invalid_namespace_error(tmp_path: Path) -> None:
    """Directory discovery propagates InvalidRuleIdNamespaceError instead of swallowing it."""
    bad_src = """
from tools.ase_compliance.core.rule import BaseRule, RuleMetadata, Severity

class BadProjectRule(BaseRule):
    metadata = RuleMetadata(
        id="UNPREFIXED-001",
        title="Bad",
        description="Missing P- prefix.",
        category="docs",
        default_severity=Severity.ERROR,
    )
"""
    (tmp_path / "bad_rule.py").write_text(bad_src, encoding="utf-8", newline="\n")

    registry = RuleRegistry()
    with pytest.raises(InvalidRuleIdNamespaceError) as exc_info:
        registry.load_from_directory(directory=tmp_path, is_builtin=False)
    assert exc_info.value.rule_id == "UNPREFIXED-001"


def test_load_from_directory_propagates_duplicate_rule_id_error(tmp_path: Path) -> None:
    """Directory discovery propagates DuplicateRuleIdError instead of swallowing it."""
    rule_src = """
from tools.ase_compliance.core.rule import BaseRule, RuleMetadata, Severity

class FirstRule(BaseRule):
    metadata = RuleMetadata(
        id="P-DUP-DIR-001",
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
        id="P-DUP-DIR-001",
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

    assert exc_info.value.rule_id == "P-DUP-DIR-001"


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
        "P-CDE-PYT-002",
        "CDE-PYT-004",
        "P-CDE-PYT-007",
        "CDE-PYT-008",
        "CDE-PYT-015",
        "CDE-PYT-016",
        "CDE-TST-001",
    }
    assert expected_ids.issubset(set(registry.rules.keys()))
