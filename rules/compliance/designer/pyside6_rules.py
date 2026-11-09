"""Rules: PySide6 Desktop GUI guidelines for Scene Designer (CDE-QT6)."""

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


class PySide6DesktopGuidelinesRule(ASTFileRule):
    """Enforces PySide6 desktop rules in pacdesigner:
    - CDE-QT6-004: DocumentContext uses signals over manual callback lists.
    - CDE-QT6-005: SceneTreeModel avoids beginResetModel in fine-grained update slots.
    - CDE-QT6-007: Command classes in commands/ implement undo and redo.
    - CDE-QT6-008: Signal lambda adapters use explicit keyword arguments.
    - CDE-QT6-011: Multi-column tree views disable stretchLastSection.
    """

    metadata = RuleMetadata(
        id="CDE-QT6-001",
        title="PySide6 Desktop Application Guidelines",
        description="Enforces signals over callbacks, model notification discipline, undo/redo completeness, and signal adapter keywords.",
        category="designer",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="CDE-QT6-004-C-01",
                description="DocumentContext uses Qt signals instead of manual callback lists.",
                check_type="Static",
                reference="PySide6DesktopGuidelinesRule",
            ),
            CheckItem(
                id="CDE-QT6-005-C-01",
                description="SceneTreeModel avoids beginResetModel in fine-grained updates.",
                check_type="Static",
                reference="PySide6DesktopGuidelinesRule",
            ),
            CheckItem(
                id="CDE-QT6-007-C-01",
                description="Concrete QUndoCommand subclasses implement undo() and redo().",
                check_type="Static",
                reference="PySide6DesktopGuidelinesRule",
            ),
            CheckItem(
                id="CDE-QT6-008-C-01",
                description="Signal lambda adapters pass explicit keyword arguments.",
                check_type="Static",
                reference="PySide6DesktopGuidelinesRule",
            ),
            CheckItem(
                id="CDE-QT6-011-C-01",
                description="SceneTreeView disables stretchLastSection with fixed columns.",
                check_type="Static",
                reference="PySide6DesktopGuidelinesRule",
            ),
        ],
        rationale="Guarantees UI responsiveness, zero memory leaks, and stable PySide6 event loop integration.",
        bad_example="signal.connect(lambda val: handler(val))",
        good_example="signal.connect(lambda val: handler(value=val))",
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to pacdesigner source code."""
        path_str = file_path.as_posix()
        return file_path.suffix == ".py" and ("src/pacdesigner/" in path_str or path_str.startswith("src/pacdesigner/"))

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Inspect pacdesigner files against CDE-QT6 rules."""
        violations: list[Violation] = []
        path_str = context.file_path.as_posix()

        # 1. CDE-QT6-004: Manual callback list prohibition in DocumentContext
        if "state/document_context.py" in path_str:
            for node in ast.walk(context.tree):
                if isinstance(node, ast.Attribute) and node.attr.endswith("_callbacks"):
                    violations.append(
                        Violation(
                            rule_id="CDE-QT6-004",
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset,
                            message=f"Found manual callback list attribute '{node.attr}' in DocumentContext.",
                            severity=Severity.ERROR,
                            suggestion="Use native PySide6 Signal instances instead of callback lists.",
                        )
                    )

        # 2. CDE-QT6-005: beginResetModel in fine-grained updates
        if "hierarchy/scene_tree_model.py" in path_str:
            for node in context.tree.body:
                if isinstance(node, ast.ClassDef) and node.name == "SceneTreeModel":
                    for item in node.body:
                        if isinstance(item, ast.FunctionDef) and item.name not in ("rebuild_model", "__init__"):
                            for call in [n for n in ast.walk(item) if isinstance(n, ast.Call)]:
                                func_name = ""
                                if isinstance(call.func, ast.Attribute):
                                    func_name = call.func.attr
                                elif isinstance(call.func, ast.Name):
                                    func_name = call.func.id
                                if func_name == "beginResetModel":
                                    violations.append(
                                        Violation(
                                            rule_id="CDE-QT6-005",
                                            file_path=context.file_path,
                                            line=call.lineno,
                                            column=call.col_offset,
                                            message=f"Found beginResetModel call in fine-grained method '{item.name}'.",
                                            severity=Severity.ERROR,
                                            suggestion="Emit fine-grained dataChanged/rowsInserted signals instead.",
                                        )
                                    )

        # 3. CDE-QT6-007: QUndoCommand concrete subclasses must implement undo() and redo()
        if "commands/" in path_str:
            for node in context.tree.body:
                if isinstance(node, ast.ClassDef) and node.name.endswith("Command") and node.name != "BaseCommand":
                    method_names = {item.name for item in node.body if isinstance(item, ast.FunctionDef)}
                    if "undo" not in method_names or "redo" not in method_names:
                        violations.append(
                            Violation(
                                rule_id="CDE-QT6-007",
                                file_path=context.file_path,
                                line=node.lineno,
                                column=node.col_offset,
                                message=f"Class {node.name} must implement undo() and redo() methods.",
                                severity=Severity.ERROR,
                                suggestion="Implement both undo() and redo() on the concrete QUndoCommand subclass.",
                            )
                        )

        # 4. CDE-QT6-008: Signal lambda adapters use keyword arguments
        for node in ast.walk(context.tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "connect"
                and node.args
                and isinstance(node.args[0], ast.Lambda)
            ):
                lambda_body = node.args[0].body
                if isinstance(lambda_body, ast.Call) and lambda_body.args:
                    func_name = ""
                    if isinstance(lambda_body.func, ast.Attribute):
                        func_name = lambda_body.func.attr
                    elif isinstance(lambda_body.func, ast.Name):
                        func_name = lambda_body.func.id
                    violations.append(
                        Violation(
                            rule_id="CDE-QT6-008",
                            file_path=context.file_path,
                            line=node.lineno,
                            column=node.col_offset,
                            message=f"Lambda signal adapter invokes '{func_name}' with {len(lambda_body.args)} positional args.",
                            severity=Severity.ERROR,
                            suggestion="Invoke receiver using explicit keyword arguments: lambda val: func(arg=val).",
                        )
                    )

        # 5. CDE-QT6-011: SceneTreeView must disable stretchLastSection
        if "hierarchy/scene_tree_view.py" in path_str:
            calls = [n for n in ast.walk(context.tree) if isinstance(n, ast.Call)]
            has_disabled_stretch = any(
                isinstance(call.func, ast.Attribute)
                and call.func.attr == "setStretchLastSection"
                and any(isinstance(arg, ast.Constant) and arg.value is False for arg in call.args)
                for call in calls
            )
            if not has_disabled_stretch:
                violations.append(
                    Violation(
                        rule_id="CDE-QT6-011",
                        file_path=context.file_path,
                        line=1,
                        column=1,
                        message="SceneTreeView must explicitly call setStretchLastSection(False).",
                        severity=Severity.ERROR,
                        suggestion="Call header().setStretchLastSection(False) in __init__.",
                    )
                )

        return violations

