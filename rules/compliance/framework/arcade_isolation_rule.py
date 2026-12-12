"""Project-specific headless Arcade window isolation rule (P-CDE-FW-001)."""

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


def _is_arcade_window_call(*, node: ast.AST) -> bool:
    """Return True if the AST node is an arcade.Window(...) call."""
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "Window"
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "arcade"
    )


def _has_headless_safe_visible_kwarg(*, call: ast.Call, allow_variable: bool) -> bool:
    """Return True if call passes visible=False (or a non-True variable in E2E support drivers)."""
    for kw in call.keywords:
        if kw.arg == "visible":
            if isinstance(kw.value, ast.Constant):
                return kw.value.value is False
            return allow_variable
    return False


def _has_window_close_call(*, nodes: list[ast.stmt]) -> bool:
    """Return True if any statement in nodes invokes .close() or arcade.close_window()."""
    for stmt in nodes:
        for child in ast.walk(stmt):
            if isinstance(child, ast.Call) and isinstance(child.func, ast.Attribute):
                if child.func.attr == "close":
                    return True
                if (
                    child.func.attr == "close_window"
                    and isinstance(child.func.value, ast.Name)
                    and child.func.value.id == "arcade"
                ):
                    return True
    return False


def _is_pytest_fixture(*, func: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """Return True if the function is decorated with @pytest.fixture."""
    for dec in func.decorator_list:
        target = dec.func if isinstance(dec, ast.Call) else dec
        if isinstance(target, ast.Attribute) and target.attr == "fixture":
            return True
        if isinstance(target, ast.Name) and target.id == "fixture":
            return True
    return False


class ArcadeWindowIsolationRule(ASTFileRule):
    """Enforces headless visibility and deterministic teardown for arcade.Window in tests (P-CDE-FW-001)."""

    metadata = RuleMetadata(
        id="P-CDE-FW-001",
        title="Headless Arcade Window Isolation and Teardown in Tests",
        description=(
            "Tests instantiating arcade.Window directly must pass visible=False and close the window in a "
            "try/finally block (or fixture/driver teardown) to prevent cross-test OpenGL state leakage."
        ),
        category="tests",
        default_severity=Severity.ERROR,
        checks=[
            CheckItem(
                id="P-CDE-FW-001-C-01",
                description="Every arcade.Window(...) instantiation in tests/functional/ passes visible=False.",
                check_type="Static",
                reference="ArcadeWindowIsolationRule",
            ),
            CheckItem(
                id="P-CDE-FW-001-C-02",
                description=(
                    "Every test function instantiating arcade.Window(...) closes it in a try/finally block "
                    "calling .close() or arcade.close_window()."
                ),
                check_type="Static",
                reference="ArcadeWindowIsolationRule",
            ),
        ],
        rationale=(
            "An unclosed hidden arcade.Window leaks global OpenGL/Arcade window state across pytest tests "
            "and masks deferred host/config binding defects."
        ),
        bad_example="win = arcade.Window(width=640, height=360, visible=False)\nview.setup()  # leaked!",
        good_example=(
            "win = arcade.Window(width=640, height=360, visible=False)\n"
            "try:\n"
            "    view.setup()\n"
            "finally:\n"
            "    win.close()"
        ),
    )

    def applies_to(self, *, file_path: Path) -> bool:
        """Applies to Python test files under tests/functional/."""
        path_str = file_path.as_posix()
        return file_path.suffix == ".py" and "tests/functional/" in path_str

    def check_ast(self, *, context: ASTContext) -> list[Violation]:
        """Inspect arcade.Window instantiations for visible=False and try/finally cleanup."""
        violations: list[Violation] = []
        parent_map = self._build_class_method_map(tree=context.tree)

        for node in ast.walk(context.tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            window_calls = [n for n in ast.walk(node) if _is_arcade_window_call(node=n)]
            if not window_calls:
                continue

            is_support_driver = "/support/" in context.file_path.as_posix()
            for call in window_calls:
                assert isinstance(call, ast.Call)
                if not _has_headless_safe_visible_kwarg(call=call, allow_variable=is_support_driver):
                    violations.append(
                        Violation(
                            rule_id=self.metadata.id,
                            file_path=context.file_path,
                            line=call.lineno,
                            column=call.col_offset,
                            severity=Severity.ERROR,
                            message=(
                                "[P-CDE-FW-001-C-01] arcade.Window(...) in tests/functional/ must pass visible=False."
                            ),
                            suggestion="Pass visible=False to arcade.Window(...) for headless CI compatibility.",
                        )
                    )

            owner_class = parent_map.get(node)
            if owner_class is not None and self._class_has_teardown(cls_node=owner_class):
                continue

            if _is_pytest_fixture(func=node) and _has_window_close_call(nodes=node.body):
                continue

            has_finally_close = any(
                isinstance(child, ast.Try) and _has_window_close_call(nodes=child.finalbody)
                for child in ast.walk(node)
            )
            if not has_finally_close:
                first_call = window_calls[0]
                assert isinstance(first_call, ast.Call)
                violations.append(
                    Violation(
                        rule_id=self.metadata.id,
                        file_path=context.file_path,
                        line=first_call.lineno,
                        column=first_call.col_offset,
                        severity=Severity.ERROR,
                        message=(
                            f"[P-CDE-FW-001-C-02] Function '{node.name}' creates arcade.Window(...) without "
                            "try/finally .close() or arcade.close_window() cleanup."
                        ),
                        suggestion=(
                            "Wrap the window lifecycle in try/finally calling win.close() or arcade.close_window(), "
                            "or use the headless_arcade_window fixture."
                        ),
                    )
                )

        return violations

    @staticmethod
    def _build_class_method_map(*, tree: ast.AST) -> dict[ast.AST, ast.ClassDef]:
        """Map function nodes directly inside classes to their enclosing ClassDef."""
        mapping: dict[ast.AST, ast.ClassDef] = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        mapping[item] = node
        return mapping

    @staticmethod
    def _class_has_teardown(*, cls_node: ast.ClassDef) -> bool:
        """Return True if a driver/helper class defines a close, teardown, or __exit__ method."""
        method_names = {
            item.name for item in cls_node.body if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
        }
        return bool(method_names & {"close", "teardown", "__exit__"})
