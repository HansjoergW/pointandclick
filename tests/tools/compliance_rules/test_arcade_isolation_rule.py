"""Isolated unit tests for ArcadeWindowIsolationRule (P-CDE-FW-001)."""

from __future__ import annotations

from pathlib import Path

from rules.compliance.framework.arcade_isolation_rule import ArcadeWindowIsolationRule

from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.registry import RuleRegistry


def test_arcade_isolation_rule_catches_missing_visible_and_cleanup(tmp_path: Path) -> None:
    """Verify P-CDE-FW-001 namespace contract and violation detection for unclosed/visible windows."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=ArcadeWindowIsolationRule, is_builtin=False)

    rule = ArcadeWindowIsolationRule()
    assert rule.metadata.id == "P-CDE-FW-001"
    assert all(check.id.startswith("P-CDE-FW-001-C-") for check in rule.metadata.checks)

    bad_test = tmp_path / "tests" / "functional" / "unit" / "test_leak.py"
    bad_test.parent.mkdir(parents=True)
    bad_test.write_text(
        "import arcade\n"
        "def test_leaks_window():\n"
        "    win = arcade.Window(width=640, height=360)\n"
        "    assert win is not None\n",
        encoding="utf-8",
        newline="\n",
    )
    assert rule.applies_to(file_path=bad_test)
    bad_ctx = ASTContext.from_file(path=bad_test)
    assert bad_ctx is not None
    violations = rule.check_ast(context=bad_ctx)
    assert len(violations) == 2
    assert all(v.rule_id == "P-CDE-FW-001" for v in violations)


def test_arcade_isolation_rule_allows_try_finally_and_driver_teardown(tmp_path: Path) -> None:
    """Verify compliant try/finally close and driver class with close() produce zero violations."""
    rule = ArcadeWindowIsolationRule()

    good_test = tmp_path / "tests" / "functional" / "unit" / "test_clean.py"
    good_test.parent.mkdir(parents=True)
    good_test.write_text(
        "import arcade\n"
        "def test_clean_window():\n"
        "    win = arcade.Window(width=640, height=360, visible=False)\n"
        "    try:\n"
        "        assert win is not None\n"
        "    finally:\n"
        "        win.close()\n"
        "\n"
        "class Driver:\n"
        "    def start(self):\n"
        "        self._win = arcade.Window(width=640, height=360, visible=False)\n"
        "    def close(self):\n"
        "        self._win.close()\n",
        encoding="utf-8",
        newline="\n",
    )
    good_ctx = ASTContext.from_file(path=good_test)
    assert good_ctx is not None
    assert rule.check_ast(context=good_ctx) == []
