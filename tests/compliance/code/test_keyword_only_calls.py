"""Compliance tests for keyword-only argument invocations across the codebase."""

import ast
from pathlib import Path

from tests.compliance.support.config_loader import KeywordOnlyConfig
from tests.support.paths import REPO_ROOT as PROJECT_ROOT

SRC_DIR = PROJECT_ROOT / "src"


class PositionalCallChecker(ast.NodeVisitor):
    """AST visitor that detects positional arguments in non-whitelisted calls."""

    def __init__(self, file_path: Path, config: KeywordOnlyConfig):
        self.file_path = file_path
        self.config = config
        self.errors: list[str] = []

    def visit_Call(self, node: ast.Call) -> None:
        """Inspects Call node for positional arguments unless explicitly whitelisted."""
        if not node.args:
            self.generic_visit(node)
            return

        # Check if call is qualified by an allowed namespace (e.g. arcade.draw_*, logging.info, math.sin)
        if (
            isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id in self.config.allowed_namespaces
        ):
            self.generic_visit(node)
            return

        func_name = ""
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            func_name = node.func.attr

        # Check if constructor starts with an allowed prefix (e.g. 'Q' for PySide6 Qt classes)
        if func_name and func_name.startswith(self.config.allowed_constructor_prefixes):
            self.generic_visit(node)
            return

        # Check if method call starts with an allowed method prefix (e.g. 'set', 'add', etc.)
        if (
            func_name
            and self.config.allowed_method_prefixes
            and func_name.startswith(self.config.allowed_method_prefixes)
        ):
            self.generic_visit(node)
            return

        # Check for Qt signal emission or event handlers (e.g. signal.emit(...), closeEvent(...))
        if func_name == "emit" or func_name.endswith("Event"):
            self.generic_visit(node)
            return

        # Check if whitelisted in builtins or methods
        if func_name not in self.config.allowed_builtins and func_name not in self.config.allowed_methods:
            self.errors.append(
                f"[CDE-PYT-007] {self.file_path}:{node.lineno} in call to '{func_name}'\n"
                f"  Problem: Call uses {len(node.args)} positional arg(s). Guideline mandates keyword-only calls.\n"
                f"  Fix: Pass arguments with explicit keyword names (e.g. {func_name}(arg_name=...)).\n"
                f"       If '{func_name}' is a third-party method (e.g. Arcade, PIL, Qt) without keyword support,\n"
                f"       add '{func_name}' to pyproject.toml under [tool.compliance.keyword_only_calls]."
            )

        self.generic_visit(node)


def test_positional_call_checker_prefix_and_event_heuristics() -> None:
    """Verifies that PositionalCallChecker respects method prefixes, emit, and Event names."""
    config = KeywordOnlyConfig(
        allowed_builtins=frozenset(["len"]),
        allowed_namespaces=frozenset(["arcade"]),
        allowed_constructor_prefixes=("Q",),
        allowed_method_prefixes=("set", "add"),
        allowed_methods=frozenset(["custom_method"]),
    )

    valid_snippet = """
widget.setText("Hello")
layout.addWidget(child)
signal.emit(123)
super().closeEvent(event)
arcade.draw_text("hi")
QPoint(10, 20)
custom_method(1)
"""
    tree = ast.parse(valid_snippet)
    checker = PositionalCallChecker(file_path=Path("dummy.py"), config=config)
    checker.visit(tree)
    assert not checker.errors

    invalid_snippet = """
domain_service.execute_action(1, 2)
"""
    tree_invalid = ast.parse(invalid_snippet)
    checker_invalid = PositionalCallChecker(file_path=Path("dummy.py"), config=config)
    checker_invalid.visit(tree_invalid)
    assert len(checker_invalid.errors) == 1
    assert "execute_action" in checker_invalid.errors[0]
