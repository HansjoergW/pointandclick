"""Isolated unit tests for DesignerCommandWiringRule (P-DES-ARC-005)."""

from __future__ import annotations

from pathlib import Path

from rules.compliance.designer.ui_wiring_rule import DesignerCommandWiringRule

from tools.ase_compliance.core.context import ProjectContext
from tools.ase_compliance.core.registry import RuleRegistry


def test_designer_command_wiring_rule_detects_unwired_command(tmp_path: Path) -> None:
    """Verify P-DES-ARC-005 namespace contract and unwired BaseCommand detection."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=DesignerCommandWiringRule, is_builtin=False)

    rule = DesignerCommandWiringRule()
    assert rule.metadata.id == "P-DES-ARC-005"
    assert all(check.id.startswith("P-DES-ARC-005-C-") for check in rule.metadata.checks)

    cmd_file = tmp_path / "src" / "pacdesigner" / "commands" / "sample_commands.py"
    cmd_file.parent.mkdir(parents=True)
    cmd_file.write_text(
        "class WiredCommand(BaseCommand):\n    pass\nclass OrphanCommand(BaseCommand):\n    pass\n",
        encoding="utf-8",
        newline="\n",
    )

    ui_file = tmp_path / "src" / "pacdesigner" / "inspector" / "panel.py"
    ui_file.parent.mkdir(parents=True)
    ui_file.write_text(
        "from pacdesigner.commands.sample_commands import WiredCommand\n"
        "def trigger(ctx):\n"
        "    ctx.push_command(WiredCommand())\n",
        encoding="utf-8",
        newline="\n",
    )

    violations = rule.check_project(context=ProjectContext(workspace_root=tmp_path, all_files=[cmd_file, ui_file]))
    assert len(violations) == 1
    assert violations[0].rule_id == "P-DES-ARC-005"
    assert "OrphanCommand" in violations[0].message

    ui_file.write_text(
        "from pacdesigner.commands.sample_commands import OrphanCommand, WiredCommand\n",
        encoding="utf-8",
        newline="\n",
    )
    assert rule.check_project(context=ProjectContext(workspace_root=tmp_path, all_files=[cmd_file, ui_file])) == []
