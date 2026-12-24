"""Project-specific rule enforcing InspectorSpinBox/InspectorDoubleSpinBox usage in pacdesigner (P-CDE-QT6-017)."""

from __future__ import annotations

import ast
from pathlib import Path

from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.rule import (
    ASTFileRule,
    CheckItem,
    RuleMetadata,
    Severity,
    Violation,
)

FORBIDDEN_SPINBOX_CONSTRUCTORS: frozenset[str] = frozenset({"QSpinBox", "QDoubleSpinBox"})
EXEMPT_SUFFIX = "src/pacdesigner/inspector/numeric_spinbox.py"


def _get_called_name(*, call: ast.Call) -> str | None:
    """Return the unqualified function or attribute name invoked by an AST Call node."""
    if isinstance(call.func, ast.Name):
        return call.func.id
    if isinstance(call.func, ast.Attribute):
        return call.func.attr
    return None


class InspectorSpinBoxUsageRule(ASTFileRule):
    """Prohibits raw QSpinBox/QDoubleSpinBox instantiation inside src/pacdesigner/ (P-CDE-QT6-017)."""

    metadata = RuleMetadata(
        id="P-CDE-QT6-017",
        title="Unified Inspector SpinBox Usage in Scene Designer",
        description=(
            "Modules under src/pacdesigner/ must instantiate InspectorSpinBox or InspectorDoubleSpinBox "
            "instead of raw QSpinBox or QDoubleSpinBox (except inside numeric_spinbox.py)."
        ),
        category="designer",
        rationale=(
            "Raw Qt spinboxes enable keyboardTracking by default and enforce OS-locale decimal parsing, "
            "causing mid-typing canvas overwrites and broken float editing."
        ),
        checks=[
            CheckItem(
                id="P-CDE-QT6-017-C-01",
                description=(
                    "No direct QSpinBox(...) or QDoubleSpinBox(...) instantiation under src/pacdesigner/ "
                    "outside src/pacdesigner/inspector/numeric_spinbox.py."
                ),
                check_type="Static",
                reference="InspectorSpinBoxUsageRule",
            ),
        ],
        bad_example="spin = QDoubleSpinBox(self)",
        good_example="spin = InspectorDoubleSpinBox(parent=self)",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Apply to Python files under src/pacdesigner/ excluding numeric_spinbox.py."""
        posix = file_path.as_posix()
        if not posix.endswith(".py"):
            return False
        if posix.endswith(EXEMPT_SUFFIX):
            return False
        return "src/pacdesigner/" in posix

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag any direct call to QSpinBox or QDoubleSpinBox."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if not isinstance(node, ast.Call):
                continue
            called = _get_called_name(call=node)
            if called not in FORBIDDEN_SPINBOX_CONSTRUCTORS:
                continue
            replacement = "InspectorDoubleSpinBox" if called == "QDoubleSpinBox" else "InspectorSpinBox"
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    severity=Severity.ERROR,
                    file_path=context.file_path,
                    line=node.lineno,
                    column=node.col_offset + 1,
                    message=(
                        f"[P-CDE-QT6-017-C-01] Direct '{called}(...)' instantiation in pacdesigner is forbidden; "
                        f"use '{replacement}(parent=...)' from pacdesigner.inspector.numeric_spinbox."
                    ),
                    suggestion=f"Replace {called}(...) with {replacement}(parent=...).",
                )
            )
        return violations
