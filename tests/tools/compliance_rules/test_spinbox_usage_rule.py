"""Unit tests for P-CDE-QT6-017 (InspectorSpinBoxUsageRule)."""

from __future__ import annotations

from pathlib import Path

from rules.compliance.designer.spinbox_usage_rule import InspectorSpinBoxUsageRule

from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.registry import RuleRegistry


def test_spinbox_usage_rule_metadata_and_namespace() -> None:
    """Verify P-CDE-QT6-017 obeys the project-specific P- namespace contract."""
    registry = RuleRegistry()
    registry.register_rule_class(rule_cls=InspectorSpinBoxUsageRule, is_builtin=False)

    rule = InspectorSpinBoxUsageRule()
    assert rule.metadata.id == "P-CDE-QT6-017"
    assert rule.metadata.category == "designer"
    assert [c.id for c in rule.metadata.checks] == ["P-CDE-QT6-017-C-01"]


def test_flags_raw_qspinbox_and_qdoublespinbox_instantiation(tmp_path: Path) -> None:
    """Flag direct QSpinBox(...) and QtWidgets.QDoubleSpinBox(...) calls in pacdesigner."""
    rule = InspectorSpinBoxUsageRule()
    bad_file = tmp_path / "src" / "pacdesigner" / "inspector" / "bad_panel.py"
    bad_file.parent.mkdir(parents=True)
    bad_file.write_text(
        "from PySide6 import QtWidgets\n"
        "from PySide6.QtWidgets import QSpinBox\n"
        "a = QSpinBox(None)\n"
        "b = QtWidgets.QDoubleSpinBox(None)\n",
        encoding="utf-8",
        newline="\n",
    )

    assert rule.applies_to(file_path=bad_file) is True
    ctx = ASTContext.from_file(path=bad_file)
    assert ctx is not None
    violations = rule.check_ast(context=ctx)
    assert len(violations) == 2
    assert {v.line for v in violations} == {3, 4}
    assert all(v.rule_id == "P-CDE-QT6-017" for v in violations)
    assert all("P-CDE-QT6-017-C-01" in v.message for v in violations)


def test_accepts_inspector_spinboxes_and_type_checks(tmp_path: Path) -> None:
    """Accept InspectorSpinBox, InspectorDoubleSpinBox, and isinstance checks against QSpinBox."""
    rule = InspectorSpinBoxUsageRule()
    good_file = tmp_path / "src" / "pacdesigner" / "inspector" / "good_panel.py"
    good_file.parent.mkdir(parents=True)
    good_file.write_text(
        "from PySide6.QtWidgets import QSpinBox\n"
        "from pacdesigner.inspector.numeric_spinbox import InspectorDoubleSpinBox, InspectorSpinBox\n"
        "a: QSpinBox = InspectorSpinBox(parent=None)\n"
        "b = InspectorDoubleSpinBox(parent=None)\n"
        "ok = isinstance(a, QSpinBox)\n",
        encoding="utf-8",
        newline="\n",
    )

    assert rule.applies_to(file_path=good_file) is True
    ctx = ASTContext.from_file(path=good_file)
    assert ctx is not None
    assert rule.check_ast(context=ctx) == []


def test_exempts_numeric_spinbox_module_and_non_designer_paths(tmp_path: Path) -> None:
    """Exempt numeric_spinbox.py itself and files outside src/pacdesigner/."""
    rule = InspectorSpinBoxUsageRule()
    exempt_file = tmp_path / "src" / "pacdesigner" / "inspector" / "numeric_spinbox.py"
    framework_file = tmp_path / "src" / "pacframework" / "core" / "other.py"

    assert rule.applies_to(file_path=exempt_file) is False
    assert rule.applies_to(file_path=framework_file) is False
