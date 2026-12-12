"""Isolated unit tests for AntiScratchRepositoryHygieneRule (P-CDE-PYT-017)."""

from __future__ import annotations

from pathlib import Path

from rules.compliance.code.anti_scratch_rule import AntiScratchRepositoryHygieneRule

from tools.ase_compliance.core.context import ProjectContext
from tools.ase_compliance.core.registry import RuleRegistry


def test_anti_scratch_rule_catches_scratch_and_prefix_scripts(tmp_path: Path) -> None:
    """Verify P-CDE-PYT-017 namespace contract and scratch script detection."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=AntiScratchRepositoryHygieneRule, is_builtin=False)

    rule = AntiScratchRepositoryHygieneRule()
    assert rule.metadata.id == "P-CDE-PYT-017"
    assert all(check.id.startswith("P-CDE-PYT-017-C-") for check in rule.metadata.checks)

    scratch_script = tmp_path / "scratch" / "debug_scene.py"
    scratch_script.parent.mkdir(parents=True)
    scratch_script.write_text("x = 1\n", encoding="utf-8", newline="\n")

    prefix_script = tmp_path / "repro_bug.py"
    prefix_script.write_text("y = 2\n", encoding="utf-8", newline="\n")

    good_script = tmp_path / "src" / "pacframework" / "ok.py"
    good_script.parent.mkdir(parents=True)
    good_script.write_text("z = 3\n", encoding="utf-8", newline="\n")

    ctx = ProjectContext(workspace_root=tmp_path, all_files=[scratch_script, prefix_script, good_script])
    violations = rule.check_project(context=ctx)
    assert len(violations) == 2
    assert all(v.rule_id == "P-CDE-PYT-017" for v in violations)

    clean_ctx = ProjectContext(workspace_root=tmp_path, all_files=[good_script])
    assert rule.check_project(context=clean_ctx) == []
