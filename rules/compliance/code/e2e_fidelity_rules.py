"""Rules: E2E Fidelity & Anti-Bypass Enforcement (P-CDE-E2E-007)."""

from __future__ import annotations

import ast
from pathlib import Path

from tools.ase_compliance.core.context import ASTContext
from tools.ase_compliance.core.rule import (
    ASTFileRule,
    CheckItem,
    LifecycleStage,
    RuleMetadata,
    Severity,
    Violation,
)

PRIVATE_PRODUCTION_CALL_PREFIXES: tuple[str, ...] = (
    "_on_",
    "_create_",
    "_delete_",
    "_add_",
    "_prompt_",
)

DRIVER_SELF_ALLOWED_PREFIXES: tuple[str, ...] = (
    "_create_",
    "_delete_",
    "_add_",
)

FRAMEWORK_CHAIN_BYPASSES: dict[tuple[str, str], str] = {
    ("story", "choose_choice_index"): (
        "Drive dialog choice selection via DefaultDialogUI instead of calling story.choose_choice_index()."
    ),
    ("ink_event_registry", "dispatch"): (
        "Trigger Ink events through narrative progression instead of calling ink_event_registry.dispatch()."
    ),
    ("hotspot_action_registry", "dispatch"): (
        "Interact with hotspots via mouse clicks instead of calling hotspot_action_registry.dispatch()."
    ),
    ("inventory_ui", "select_item"): (
        "Click the inventory item slot in the UI instead of calling inventory_ui.select_item()."
    ),
}


class E2EFidelityRule(ASTFileRule):
    """Enforces genuine UI-driven E2E fidelity under tests/functional/e2e/:

    - P-CDE-E2E-007-C-001: Prohibits direct backend command/undo bypasses.
    - P-CDE-E2E-007-C-002: Prohibits private handler/state mutations on production objects.
    - P-CDE-E2E-007-C-003: Prohibits direct Framework runtime bypasses.
    """

    metadata = RuleMetadata(
        id="P-CDE-E2E-007",
        title="E2E Fidelity & Anti-Bypass Enforcement",
        description=(
            "E2E tests and shared E2E drivers under tests/functional/e2e/ must exercise live UI actions, "
            "input events, and runtime pipelines instead of invoking private handlers, backend commands, "
            "or internal registries directly."
        ),
        category="tests",
        default_severity=Severity.ERROR,
        stages=(LifecycleStage.QA,),
        checks=[
            CheckItem(
                id="P-CDE-E2E-007-C-001",
                description="No direct backend command/undo bypasses (*.push_command, *.undo_stack.undo/redo).",
                check_type="Static",
                reference="E2EFidelityRule",
            ),
            CheckItem(
                id="P-CDE-E2E-007-C-002",
                description=(
                    "No private handler/state mutations on production objects (._on_*, ._create_*, "
                    "._delete_*, ._add_*, ._prompt_*, ._manipulator.*, ._undo_filter.eventFilter, "
                    "._set_dirty, ._preview_config = ...)."
                ),
                check_type="Static",
                reference="E2EFidelityRule",
            ),
            CheckItem(
                id="P-CDE-E2E-007-C-003",
                description=(
                    "No direct Framework runtime bypasses (*.story.choose_choice_index, "
                    "*.ink_event_registry.dispatch, *.hotspot_action_registry.dispatch, "
                    "*.inventory_ui.select_item, *.trigger_dialog_or_knot)."
                ),
                check_type="Static",
                reference="E2EFidelityRule",
            ),
        ],
        rationale=(
            "Prevents E2E tests and shared drivers from silently bypassing Qt/Arcade event wiring, "
            "command forwarding, and UI interaction paths."
        ),
        bad_example=(
            "ctx.undo_stack.undo()\n"
            "ctx.push_command(cmd)\n"
            "inspector._on_add_component()\n"
            "view.context.story.choose_choice_index(0)"
        ),
        good_example=(
            "window._undo_action.trigger()\n"
            "driver.trigger_undo_shortcut_in_inspector(target_widget=spin)\n"
            "driver.click_inspector_button(text='+ Add Component')\n"
            "driver.choose_dialog_option(index=0)"
        ),
    )

    def _is_allowlisted(self, *, file_path: Path) -> bool:
        """Return True if the file path matches a configured allowlist entry."""
        raw_allowlist = self.config.get("allowlist", [])
        if not isinstance(raw_allowlist, list):
            return False
        posix_path = file_path.as_posix()
        for entry in raw_allowlist:
            if not isinstance(entry, str):
                continue
            normalized = entry.replace("\\", "/").strip("/")
            if not normalized:
                continue
            if posix_path == normalized or posix_path.endswith(f"/{normalized}"):
                return True
        return False

    def applies_to(self, *, file_path: Path) -> bool:
        """Apply to all Python modules under tests/functional/e2e/ not in the allowlist."""
        if file_path.suffix != ".py":
            return False
        posix_path = file_path.as_posix()
        in_e2e = "tests/functional/e2e/" in posix_path or posix_path.startswith("tests/functional/e2e/")
        if not in_e2e:
            return False
        return not self._is_allowlisted(file_path=file_path)

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Inspect AST for E2E fidelity bypass patterns."""
        violations: list[Violation] = []
        is_support_file = "/support/" in context.file_path.as_posix()

        for node in ast.walk(context.tree):
            if isinstance(node, ast.Call):
                self._check_call_node(
                    node=node,
                    file_path=context.file_path,
                    is_support_file=is_support_file,
                    violations=violations,
                )
            elif isinstance(node, ast.Attribute):
                self._check_attribute_node(
                    node=node,
                    file_path=context.file_path,
                    violations=violations,
                )
            elif isinstance(node, ast.Assign | ast.AnnAssign | ast.AugAssign):
                self._check_assignment_node(
                    node=node,
                    file_path=context.file_path,
                    violations=violations,
                )

        return violations

    def _check_call_node(
        self,
        *,
        node: ast.Call,
        file_path: Path,
        is_support_file: bool,
        violations: list[Violation],
    ) -> None:
        """Dispatch ast.Call inspection across C-001, C-003, and C-002 checks."""
        func = node.func
        if not isinstance(func, ast.Attribute):
            return

        if self._check_backend_call(node=node, func=func, file_path=file_path, violations=violations):
            return
        if self._check_framework_call(node=node, func=func, file_path=file_path, violations=violations):
            return
        self._check_private_handler_call(
            node=node,
            func=func,
            file_path=file_path,
            is_support_file=is_support_file,
            violations=violations,
        )

    def _check_backend_call(
        self,
        *,
        node: ast.Call,
        func: ast.Attribute,
        file_path: Path,
        violations: list[Violation],
    ) -> bool:
        """Check C-001 backend command and undo stack bypasses."""
        method_name = func.attr
        receiver = func.value

        if method_name == "push_command":
            violations.append(
                Violation(
                    rule_id="P-CDE-E2E-007",
                    file_path=file_path,
                    line=node.lineno,
                    column=node.col_offset,
                    message="[P-CDE-E2E-007-C-001] Direct push_command() call bypasses UI interaction in E2E code.",
                    severity=Severity.ERROR,
                    suggestion="Trigger the corresponding menu action, button, or canvas gesture instead.",
                )
            )
            return True

        if method_name in {"undo", "redo"} and isinstance(receiver, ast.Attribute) and receiver.attr == "undo_stack":
            violations.append(
                Violation(
                    rule_id="P-CDE-E2E-007",
                    file_path=file_path,
                    line=node.lineno,
                    column=node.col_offset,
                    message=(
                        f"[P-CDE-E2E-007-C-001] Direct undo_stack.{method_name}() call bypasses "
                        "QAction / shortcut wiring in E2E code."
                    ),
                    severity=Severity.ERROR,
                    suggestion=(
                        "Trigger MainWindow._undo_action / _redo_action or dispatch a real Ctrl+Z / Ctrl+Y QKeyEvent."
                    ),
                )
            )
            return True

        return False

    def _check_framework_call(
        self,
        *,
        node: ast.Call,
        func: ast.Attribute,
        file_path: Path,
        violations: list[Violation],
    ) -> bool:
        """Check C-003 direct Framework runtime bypasses."""
        method_name = func.attr
        receiver = func.value

        if method_name == "trigger_dialog_or_knot":
            violations.append(
                Violation(
                    rule_id="P-CDE-E2E-007",
                    file_path=file_path,
                    line=node.lineno,
                    column=node.col_offset,
                    message="[P-CDE-E2E-007-C-003] Direct trigger_dialog_or_knot() call bypasses player interaction.",
                    severity=Severity.ERROR,
                    suggestion="Trigger dialogue via hotspot click or real gameplay interaction.",
                )
            )
            return True

        if method_name == "choose_choice_index":
            violations.append(
                Violation(
                    rule_id="P-CDE-E2E-007",
                    file_path=file_path,
                    line=node.lineno,
                    column=node.col_offset,
                    message="[P-CDE-E2E-007-C-003] Direct choose_choice_index() call bypasses DefaultDialogUI.",
                    severity=Severity.ERROR,
                    suggestion=FRAMEWORK_CHAIN_BYPASSES["story", "choose_choice_index"],
                )
            )
            return True

        receiver_name = (
            receiver.attr
            if isinstance(receiver, ast.Attribute)
            else (receiver.id if isinstance(receiver, ast.Name) else None)
        )
        if receiver_name is not None and (receiver_name, method_name) in FRAMEWORK_CHAIN_BYPASSES:
            violations.append(
                Violation(
                    rule_id="P-CDE-E2E-007",
                    file_path=file_path,
                    line=node.lineno,
                    column=node.col_offset,
                    message=(
                        f"[P-CDE-E2E-007-C-003] Direct {receiver_name}.{method_name}() call bypasses "
                        "Framework UI/event dispatch."
                    ),
                    severity=Severity.ERROR,
                    suggestion=FRAMEWORK_CHAIN_BYPASSES[receiver_name, method_name],
                )
            )
            return True

        return False

    def _check_private_handler_call(
        self,
        *,
        node: ast.Call,
        func: ast.Attribute,
        file_path: Path,
        is_support_file: bool,
        violations: list[Violation],
    ) -> None:
        """Check C-002 direct private production handler and state calls."""
        method_name = func.attr
        receiver = func.value

        if method_name == "eventFilter" and isinstance(receiver, ast.Attribute) and receiver.attr == "_undo_filter":
            violations.append(
                Violation(
                    rule_id="P-CDE-E2E-007",
                    file_path=file_path,
                    line=node.lineno,
                    column=node.col_offset,
                    message="[P-CDE-E2E-007-C-002] Direct _undo_filter.eventFilter() call bypasses Qt event delivery.",
                    severity=Severity.ERROR,
                    suggestion=(
                        "Dispatch a real QKeyEvent (Ctrl+Z / Ctrl+Y) via QApplication.sendEvent() "
                        "to the focused widget."
                    ),
                )
            )
            return

        if method_name == "_set_dirty":
            violations.append(
                Violation(
                    rule_id="P-CDE-E2E-007",
                    file_path=file_path,
                    line=node.lineno,
                    column=node.col_offset,
                    message="[P-CDE-E2E-007-C-002] Direct _set_dirty() call mutates private document state.",
                    severity=Severity.ERROR,
                    suggestion="Produce dirty state through a real UI edit action.",
                )
            )
            return

        if method_name.startswith(PRIVATE_PRODUCTION_CALL_PREFIXES):
            is_bare_self = isinstance(receiver, ast.Name) and receiver.id == "self"
            if is_bare_self and is_support_file and method_name.startswith(DRIVER_SELF_ALLOWED_PREFIXES):
                return
            violations.append(
                Violation(
                    rule_id="P-CDE-E2E-007",
                    file_path=file_path,
                    line=node.lineno,
                    column=node.col_offset,
                    message=(
                        f"[P-CDE-E2E-007-C-002] Direct private handler call '.{method_name}()' bypasses "
                        "UI widget/signal wiring."
                    ),
                    severity=Severity.ERROR,
                    suggestion="Trigger the live QAction, QMenu item, QPushButton click, or input event instead.",
                )
            )

    def _check_attribute_node(
        self,
        *,
        node: ast.Attribute,
        file_path: Path,
        violations: list[Violation],
    ) -> None:
        """Check ast.Attribute nodes for ._manipulator.* access (C-002)."""
        if isinstance(node.value, ast.Attribute) and node.value.attr == "_manipulator":
            violations.append(
                Violation(
                    rule_id="P-CDE-E2E-007",
                    file_path=file_path,
                    line=node.lineno,
                    column=node.col_offset,
                    message=(
                        f"[P-CDE-E2E-007-C-002] Direct '._manipulator.{node.attr}' access bypasses "
                        "canvas mouse/key interaction."
                    ),
                    severity=Severity.ERROR,
                    suggestion="Dispatch real canvas mouse press/move/release or key events instead.",
                )
            )

    def _check_assignment_node(
        self,
        *,
        node: ast.Assign | ast.AnnAssign | ast.AugAssign,
        file_path: Path,
        violations: list[Violation],
    ) -> None:
        """Check assignments targeting ._preview_config (C-002)."""
        targets: list[ast.expr] = list(node.targets) if isinstance(node, ast.Assign) else [node.target]

        for target in targets:
            if isinstance(target, ast.Attribute) and target.attr == "_preview_config":
                violations.append(
                    Violation(
                        rule_id="P-CDE-E2E-007",
                        file_path=file_path,
                        line=node.lineno,
                        column=node.col_offset,
                        message=(
                            "[P-CDE-E2E-007-C-002] Direct '._preview_config' assignment mutates private window state."
                        ),
                        severity=Severity.ERROR,
                        suggestion="Configure preview settings through RunConfigurationDialog UI controls.",
                    )
                )
