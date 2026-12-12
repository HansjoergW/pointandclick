"""Project-specific PySide6 lifecycle, headless testing, and spinner dispatch rules (P-CDE-QT6-012..015)."""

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

BLOCKING_QFILEDIALOG_METHODS: frozenset[str] = frozenset(
    {"getOpenFileName", "getSaveFileName", "getExistingDirectory", "getOpenFileNames"}
)
BLOCKING_QMESSAGEBOX_METHODS: frozenset[str] = frozenset({"question", "warning", "critical", "information"})
INSPECTOR_SKIP_CLASSES: frozenset[str] = frozenset({"InspectorPanel"})


class QtHeadlessModalDialogRule(ASTFileRule):
    """Forbids direct blocking QFileDialog/QMessageBox static modal calls in tests (P-CDE-QT6-012)."""

    metadata = RuleMetadata(
        id="P-CDE-QT6-012",
        title="Headless Qt Modal and Native Dialog Isolation in Tests",
        description=(
            "PySide6 tests must never invoke blocking native QFileDialog or QMessageBox static dialogs directly; "
            "always monkeypatch dialog methods in headless CI."
        ),
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-CDE-QT6-012-C-01",
                description="No direct QFileDialog.get* or QMessageBox modal calls inside tests/functional/.",
                check_type="Static",
                reference="QtHeadlessModalDialogRule",
            ),
        ],
        rationale="Native OS modal dialogs stall headless pytest/CI runs indefinitely when triggered unmocked.",
        bad_example="QFileDialog.getOpenFileName(window, 'Open')",
        good_example="monkeypatch.setattr(QFileDialog, 'getOpenFileName', lambda *a, **kw: (str(p), ''))",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python test files under tests/functional/."""
        path_str = file_path.as_posix()
        return file_path.suffix == ".py" and "tests/functional/" in path_str

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag direct blocking QFileDialog/QMessageBox static calls in tests."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                continue
            if not isinstance(node.func.value, ast.Name):
                continue
            owner = node.func.value.id
            attr = node.func.attr
            is_file_dialog = owner == "QFileDialog" and attr in BLOCKING_QFILEDIALOG_METHODS
            is_msg_box = owner == "QMessageBox" and attr in BLOCKING_QMESSAGEBOX_METHODS
            if is_file_dialog or is_msg_box:
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset,
                        severity=Severity.ERROR,
                        message=(f"[P-CDE-QT6-012-C-01] Direct blocking call '{owner}.{attr}(...)' in headless test."),
                        suggestion=f"Patch {owner}.{attr} via monkeypatch.setattr(...) instead of invoking directly.",
                    )
                )
        return violations


class QtSpinnerTwoTierDispatchRule(ASTFileRule):
    """Enforces two-tier Qt spinner dispatch and _is_previewing reentrancy guards in inspectors (P-CDE-QT6-013)."""

    metadata = RuleMetadata(
        id="P-CDE-QT6-013",
        title="Two-Tier Qt Spinner Dispatch and Preview Reentrancy Guard",
        description=(
            "Inspector widgets must not push QUndoCommands directly from valueChanged slots, and classes using "
            "_is_previewing must guard refresh() against overwriting committed snapshots."
        ),
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-CDE-QT6-013-C-01",
                description="Slots connected to valueChanged do not invoke push_command directly.",
                check_type="Static",
                reference="QtSpinnerTwoTierDispatchRule",
            ),
            CheckItem(
                id="P-CDE-QT6-013-C-02",
                description="Inspector classes using _is_previewing check _is_previewing inside refresh().",
                check_type="Static",
                reference="QtSpinnerTwoTierDispatchRule",
            ),
        ],
        rationale=(
            "Pushing undo commands on valueChanged floods QUndoStack; omitting _is_previewing in refresh() "
            "overwrites _committed_snapshot and silently drops Tier-2 undo commits."
        ),
        bad_example="def refresh(self): self._committed = self._read()  # misses self._is_previewing guard",
        good_example="def refresh(self):\n    if not shiboken6.isValid(self) or self._is_previewing:\n        return",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to inspector modules under src/pacdesigner/inspector/."""
        path_str = file_path.as_posix()
        return file_path.suffix == ".py" and "src/pacdesigner/inspector/" in path_str

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Inspect inspector classes for valueChanged command pushes and _is_previewing refresh guards."""
        violations: list[Violation] = []
        for cls_node in context.tree.body:
            if not isinstance(cls_node, ast.ClassDef):
                continue
            methods = {item.name: item for item in cls_node.body if isinstance(item, ast.FunctionDef)}
            self._check_value_changed_slots(cls_node=cls_node, methods=methods, context=context, violations=violations)
            self._check_preview_reentrancy_guard(
                cls_node=cls_node, methods=methods, context=context, violations=violations
            )
        return violations

    def _check_value_changed_slots(
        self,
        *,
        cls_node: ast.ClassDef,
        methods: dict[str, ast.FunctionDef],
        context: ASTContext,
        violations: list[Violation],
    ) -> None:
        """Flag valueChanged.connect(...) slots that directly call push_command in two-tier classes."""
        uses_two_tier = any(isinstance(n, ast.Attribute) and n.attr == "_is_previewing" for n in ast.walk(cls_node))
        if not uses_two_tier:
            return
        reported_slots: set[str] = set()
        for node in ast.walk(cls_node):
            if not (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "connect"
                and isinstance(node.func.value, ast.Attribute)
                and node.func.value.attr == "valueChanged"
                and node.args
            ):
                continue
            slot_name = self._extract_self_slot_name(arg=node.args[0])
            if slot_name is None or slot_name not in methods or slot_name in reported_slots:
                continue
            slot_fn = methods[slot_name]
            pushes_cmd = any(
                isinstance(child, ast.Call)
                and isinstance(child.func, ast.Attribute)
                and child.func.attr == "push_command"
                for child in ast.walk(slot_fn)
            )
            if pushes_cmd:
                reported_slots.add(slot_name)
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=slot_fn.lineno,
                        column=slot_fn.col_offset,
                        severity=Severity.ERROR,
                        message=(
                            f"[P-CDE-QT6-013-C-01] Slot '{cls_node.name}.{slot_name}' connected to valueChanged "
                            "invokes push_command directly."
                        ),
                        suggestion="Use valueChanged only for live Tier-1 preview; commit commands on editingFinished.",
                    )
                )

    def _check_preview_reentrancy_guard(
        self,
        *,
        cls_node: ast.ClassDef,
        methods: dict[str, ast.FunctionDef],
        context: ASTContext,
        violations: list[Violation],
    ) -> None:
        """Require refresh() to inspect _is_previewing whenever the class uses _is_previewing."""
        uses_preview_flag = any(isinstance(n, ast.Attribute) and n.attr == "_is_previewing" for n in ast.walk(cls_node))
        if not uses_preview_flag or "refresh" not in methods:
            return
        refresh_fn = methods["refresh"]
        guards_preview = any(isinstance(n, ast.Attribute) and n.attr == "_is_previewing" for n in ast.walk(refresh_fn))
        if not guards_preview:
            violations.append(
                Violation(
                    rule_id=self.metadata.id,
                    file_path=context.file_path,
                    line=refresh_fn.lineno,
                    column=refresh_fn.col_offset,
                    severity=Severity.ERROR,
                    message=(
                        f"[P-CDE-QT6-013-C-02] '{cls_node.name}.refresh()' does not check 'self._is_previewing' "
                        "despite using Tier-1 preview state."
                    ),
                    suggestion="Exit refresh() early when self._is_previewing is True to protect _committed_snapshot.",
                )
            )

    @staticmethod
    def _extract_self_slot_name(*, arg: ast.AST) -> str | None:
        """Extract method name from self._slot or lambda ...: self._slot(...)."""
        if isinstance(arg, ast.Attribute) and isinstance(arg.value, ast.Name) and arg.value.id == "self":
            return arg.attr
        if isinstance(arg, ast.Lambda) and isinstance(arg.body, ast.Call) and isinstance(arg.body.func, ast.Attribute):
            if isinstance(arg.body.func.value, ast.Name) and arg.body.func.value.id == "self":
                return arg.body.func.attr
        return None


class QtShibokenLifecycleGuardRule(ASTFileRule):
    """Requires shiboken6.isValid(self) guard in inspector refresh() methods (P-CDE-QT6-014)."""

    metadata = RuleMetadata(
        id="P-CDE-QT6-014",
        title="PySide6 Shiboken Child Lifecycle Guarding in Inspectors",
        description=(
            "Concrete QWidget inspector classes under src/pacdesigner/inspector/ must guard refresh() with "
            "shiboken6.isValid(self) to prevent RuntimeError when C++ widgets are replaced dynamically."
        ),
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-CDE-QT6-014-C-01",
                description="Concrete inspector widget refresh() methods check shiboken6.isValid(self).",
                check_type="Static",
                reference="QtShibokenLifecycleGuardRule",
            ),
        ],
        rationale=(
            "Replacing inspector widgets inside QScrollArea deletes underlying C++ child widgets; deferred "
            "refresh() calls crash with libshiboken RuntimeError without shiboken6.isValid(self)."
        ),
        bad_example="def refresh(self) -> None:\n    self._spin.setValue(0)  # crashes if C++ widget deleted",
        good_example="def refresh(self) -> None:\n    if not shiboken6.isValid(self):\n        return",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to inspector modules under src/pacdesigner/inspector/."""
        path_str = file_path.as_posix()
        return file_path.suffix == ".py" and "src/pacdesigner/inspector/" in path_str

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Check concrete QWidget inspector classes defining refresh() for shiboken6.isValid(self)."""
        violations: list[Violation] = []
        for cls_node in context.tree.body:
            if not isinstance(cls_node, ast.ClassDef) or cls_node.name in INSPECTOR_SKIP_CLASSES:
                continue
            if self._is_protocol_class(cls_node=cls_node):
                continue
            for item in cls_node.body:
                if isinstance(item, ast.FunctionDef) and item.name == "refresh":
                    if not self._has_shiboken_is_valid_call(func=item):
                        violations.append(
                            Violation(
                                rule_id=self.metadata.id,
                                file_path=context.file_path,
                                line=item.lineno,
                                column=item.col_offset,
                                severity=Severity.ERROR,
                                message=(
                                    f"[P-CDE-QT6-014-C-01] '{cls_node.name}.refresh()' lacks a "
                                    "shiboken6.isValid(self) lifecycle guard."
                                ),
                                suggestion="Add 'if not shiboken6.isValid(self): return' at the start of refresh().",
                            )
                        )
        return violations

    @staticmethod
    def _is_protocol_class(*, cls_node: ast.ClassDef) -> bool:
        """Return True if cls_node inherits from Protocol."""
        for base in cls_node.bases:
            if isinstance(base, ast.Name) and base.id == "Protocol":
                return True
            if isinstance(base, ast.Attribute) and base.attr == "Protocol":
                return True
        return False

    @staticmethod
    def _has_shiboken_is_valid_call(*, func: ast.FunctionDef) -> bool:
        """Return True if func invokes shiboken6.isValid(...)."""
        for child in ast.walk(func):
            if (
                isinstance(child, ast.Call)
                and isinstance(child.func, ast.Attribute)
                and child.func.attr == "isValid"
                and isinstance(child.func.value, ast.Name)
                and child.func.value.id == "shiboken6"
            ):
                return True
        return False


class QtHeadlessVisibilityRule(ASTFileRule):
    """Forbids .isVisible() assertions in headless pacdesigner tests (P-CDE-QT6-015)."""

    metadata = RuleMetadata(
        id="P-CDE-QT6-015",
        title="Headless Qt Widget Visibility Discipline in Tests",
        description=(
            "Headless pacdesigner tests must assert 'not widget.isHidden()' instead of 'widget.isVisible()', "
            "because unshown parent windows cause isVisible() to return False."
        ),
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-CDE-QT6-015-C-01",
                description="No .isVisible() calls in pacdesigner test suites under tests/functional/.",
                check_type="Static",
                reference="QtHeadlessVisibilityRule",
            ),
        ],
        rationale=(
            "In headless PySide6 tests where MainWindow is not explicitly show()n, widget.isVisible() evaluates "
            "to False even after setVisible(True)."
        ),
        bad_example="assert section.isVisible() is True",
        good_example="assert not section.isHidden()",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to pacdesigner test files under tests/functional/."""
        path_str = file_path.as_posix()
        return file_path.suffix == ".py" and "tests/functional/" in path_str and "pacdesigner" in path_str

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Flag any .isVisible() call in pacdesigner functional tests."""
        violations: list[Violation] = []
        for node in ast.walk(context.tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "isVisible":
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=node.lineno,
                        column=node.col_offset,
                        severity=Severity.ERROR,
                        message="[P-CDE-QT6-015-C-01] Use 'not widget.isHidden()' instead of '.isVisible()' in headless Qt tests.",
                        suggestion="Replace widget.isVisible() with 'not widget.isHidden()'.",
                    )
                )
        return violations
