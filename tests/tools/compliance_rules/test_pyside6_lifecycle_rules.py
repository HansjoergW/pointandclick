"""Isolated unit tests for PySide6 lifecycle & headless testing rules (P-CDE-QT6-012..015)."""

from __future__ import annotations

from pathlib import Path

from rules.compliance.designer.pyside6_lifecycle_rules import (
    QtHeadlessModalDialogRule,
    QtHeadlessVisibilityRule,
    QtShibokenLifecycleGuardRule,
    QtSpinnerTwoTierDispatchRule,
)

from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.registry import RuleRegistry


def test_qt_headless_modal_dialog_rule(tmp_path: Path) -> None:
    """Verify P-CDE-QT6-012 namespace contract and blocking QFileDialog/QMessageBox detection."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=QtHeadlessModalDialogRule, is_builtin=False)

    rule = QtHeadlessModalDialogRule()
    assert rule.metadata.id == "P-CDE-QT6-012"

    bad = tmp_path / "tests" / "functional" / "unit" / "test_dialog.py"
    bad.parent.mkdir(parents=True)
    bad.write_text(
        "def test_modal():\n    QFileDialog.getOpenFileName(None, 'Open')\n",
        encoding="utf-8",
        newline="\n",
    )
    bad_ctx = ASTContext.from_file(path=bad)
    assert bad_ctx is not None
    violations = rule.check_ast(context=bad_ctx)
    assert len(violations) == 1
    assert violations[0].rule_id == "P-CDE-QT6-012"

    good = tmp_path / "tests" / "functional" / "unit" / "test_dialog_good.py"
    good.write_text(
        "def test_modal(monkeypatch):\n"
        "    monkeypatch.setattr(QFileDialog, 'getOpenFileName', lambda *a, **kw: ('', ''))\n",
        encoding="utf-8",
        newline="\n",
    )
    good_ctx = ASTContext.from_file(path=good)
    assert good_ctx is not None
    assert rule.check_ast(context=good_ctx) == []


def test_qt_spinner_two_tier_dispatch_rule(tmp_path: Path) -> None:
    """Verify P-CDE-QT6-013 detects valueChanged push_command and missing _is_previewing guard."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=QtSpinnerTwoTierDispatchRule, is_builtin=False)

    rule = QtSpinnerTwoTierDispatchRule()
    assert rule.metadata.id == "P-CDE-QT6-013"

    bad = tmp_path / "src" / "pacdesigner" / "inspector" / "bad_section.py"
    bad.parent.mkdir(parents=True)
    bad.write_text(
        "class BadInspector:\n"
        "    def __init__(self):\n"
        "        self._is_previewing = False\n"
        "        self._spin.valueChanged.connect(self._on_changed)\n"
        "    def _on_changed(self):\n"
        "        self._ctx.push_command(cmd=None)\n"
        "    def refresh(self):\n"
        "        self._committed = 1\n",
        encoding="utf-8",
        newline="\n",
    )
    bad_ctx = ASTContext.from_file(path=bad)
    assert bad_ctx is not None
    violations = rule.check_ast(context=bad_ctx)
    assert len(violations) == 2
    assert all(v.rule_id == "P-CDE-QT6-013" for v in violations)

    good = tmp_path / "src" / "pacdesigner" / "inspector" / "good_section.py"
    good.write_text(
        "class GoodInspector:\n"
        "    def __init__(self):\n"
        "        self._is_previewing = False\n"
        "        self._spin.valueChanged.connect(self._on_preview)\n"
        "    def _on_preview(self):\n"
        "        self._is_previewing = True\n"
        "    def refresh(self):\n"
        "        if self._is_previewing:\n"
        "            return\n",
        encoding="utf-8",
        newline="\n",
    )
    good_ctx = ASTContext.from_file(path=good)
    assert good_ctx is not None
    assert rule.check_ast(context=good_ctx) == []


def test_qt_shiboken_lifecycle_guard_rule(tmp_path: Path) -> None:
    """Verify P-CDE-QT6-014 requires shiboken6.isValid(self) in concrete inspector refresh()."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=QtShibokenLifecycleGuardRule, is_builtin=False)

    rule = QtShibokenLifecycleGuardRule()
    assert rule.metadata.id == "P-CDE-QT6-014"

    bad = tmp_path / "src" / "pacdesigner" / "inspector" / "no_guard.py"
    bad.parent.mkdir(parents=True)
    bad.write_text(
        "class SampleInspector(QWidget):\n    def refresh(self) -> None:\n        pass\n",
        encoding="utf-8",
        newline="\n",
    )
    bad_ctx = ASTContext.from_file(path=bad)
    assert bad_ctx is not None
    violations = rule.check_ast(context=bad_ctx)
    assert len(violations) == 1
    assert violations[0].rule_id == "P-CDE-QT6-014"

    good = tmp_path / "src" / "pacdesigner" / "inspector" / "guarded.py"
    good.write_text(
        "import shiboken6\n"
        "class SampleInspector(QWidget):\n"
        "    def refresh(self) -> None:\n"
        "        if not shiboken6.isValid(self):\n"
        "            return\n",
        encoding="utf-8",
        newline="\n",
    )
    good_ctx = ASTContext.from_file(path=good)
    assert good_ctx is not None
    assert rule.check_ast(context=good_ctx) == []


def test_qt_headless_visibility_rule(tmp_path: Path) -> None:
    """Verify P-CDE-QT6-015 forbids .isVisible() in pacdesigner tests."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=QtHeadlessVisibilityRule, is_builtin=False)

    rule = QtHeadlessVisibilityRule()
    assert rule.metadata.id == "P-CDE-QT6-015"

    bad = tmp_path / "tests" / "functional" / "unit" / "pacdesigner" / "test_vis.py"
    bad.parent.mkdir(parents=True)
    bad.write_text("def test_v(w):\n    assert w.isVisible()\n", encoding="utf-8", newline="\n")
    bad_ctx = ASTContext.from_file(path=bad)
    assert bad_ctx is not None
    violations = rule.check_ast(context=bad_ctx)
    assert len(violations) == 1
    assert violations[0].rule_id == "P-CDE-QT6-015"

    good = tmp_path / "tests" / "functional" / "unit" / "pacdesigner" / "test_hidden.py"
    good.write_text("def test_v(w):\n    assert not w.isHidden()\n", encoding="utf-8", newline="\n")
    good_ctx = ASTContext.from_file(path=good)
    assert good_ctx is not None
    assert rule.check_ast(context=good_ctx) == []
